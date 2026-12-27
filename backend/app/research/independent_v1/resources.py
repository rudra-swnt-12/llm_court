"""Monotonic durable resource ledger for the isolated CLI."""

import fcntl
import json
import os
import resource
import signal
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from time import process_time_ns

CPU_MAX_NS = 7_200_000_000_000
RSS_MAX = 2 * 1024**3
BYTES_MAX = 500_000_000
COMMAND_CPU_SECONDS = 300
MAX_FILE_BYTES = 16_000_000
MAX_EVENTS = 128


def forbid_external_access(workspace: Path, *, prediction: bool) -> None:
    reference_dir = workspace.resolve() / "labels"
    def guard(event: str, args: tuple) -> None:
        if event == "open" and isinstance(args[0], (str, bytes)):
            path = Path(os.fsdecode(args[0]))
            if path.name == ".env" or path.name.startswith(".env."):
                raise PermissionError("Environment files are forbidden in research.")
            if prediction and path.resolve().is_relative_to(reference_dir):
                raise PermissionError("Prediction cannot read or write the reference label directory.")
        if event in {"socket.connect", "socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr",
                     "socket.getnameinfo", "socket.bind", "socket.sendto", "subprocess.Popen", "os.system",
                     "os.fork", "os.forkpty", "os.posix_spawn", "os.exec", "os.startfile"}:
            raise PermissionError("External I/O and child processes are forbidden in this research session.")

    sys.addaudithook(guard)


def peak_rss() -> int:
    multiplier = 1 if sys.platform == "darwin" else 1024
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * multiplier


def byte_count(root: Path) -> int:
    total = 0
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError("Research workspace must contain no symlinks.")
        if path.is_file():
            total += path.stat().st_size
    return total


@dataclass
class Session:
    root: Path
    started: int
    ceiling_ns: int
    command: str

    def checkpoint(self) -> None:
        if process_time_ns() - self.started >= self.ceiling_ns:
            raise RuntimeError("CPU reservation exhausted.")
        if peak_rss() >= RSS_MAX:
            raise RuntimeError("Research RSS cap exceeded.")

    def write(self, relative: str, data: bytes) -> None:
        self.checkpoint()
        if len(data) > MAX_FILE_BYTES or byte_count(self.root) + len(data) >= BYTES_MAX - 8192:
            raise RuntimeError("Research artifact budget exceeded.")
        path = self.root / relative
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())

    def read(self, relative: str) -> bytes:
        self.checkpoint()
        path = self.root / relative
        if path.is_symlink() or path.stat().st_size > MAX_FILE_BYTES:
            raise ValueError("Research artifact is a symlink or exceeds the input bound.")
        return path.read_bytes()


@contextmanager
def session(root: Path, command: str) -> Iterator[Session]:
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    if root.is_symlink() or root.stat().st_mode & 0o077:
        raise ValueError("Use a private research workspace owned by the current user (mode 0700).")
    if root.stat().st_uid != os.getuid() or byte_count(root) >= BYTES_MAX - 8192:
        raise ValueError("Research workspace ownership or artifact budget is invalid.")
    ledger = root / "budget.jsonl"
    with ledger.open("a+", encoding="utf-8") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        handle.seek(0)
        records = [json.loads(row) for row in handle]
        if len(records) >= MAX_EVENTS:
            raise RuntimeError("Research ledger event limit reached.")
        charged = sum(item["charged_cpu_ns"] for item in records)
        if records and records[-1]["state"] != "completed":
            raise RuntimeError("Research stopped on an interrupted or failed command. Preserve and review the ledger.")
        remaining_seconds = min(COMMAND_CPU_SECONDS, (CPU_MAX_NS - charged - 1_000_000_000) // 1_000_000_000)
        if remaining_seconds < 1:
            raise RuntimeError("Cumulative research CPU budget exhausted.")
        started = 0  # Charge the whole process including Python startup and preflight.
        charge = int(remaining_seconds * 1_000_000_000)
        active = Session(root, started, charge, command)

        def append(state: str, cpu_ns: int) -> None:
            handle.seek(0, os.SEEK_END)
            handle.write(json.dumps({
                "command": command, "state": state, "charged_cpu_ns": cpu_ns, "peak_rss_bytes": peak_rss(),
                "artifact_bytes": byte_count(root), "provider_requests": 0, "provider_tokens": 0, "usd": 0,
            }, sort_keys=True) + "\n")
            handle.flush()
            os.fsync(handle.fileno())

        def check(signum: int, frame: object) -> None:
            active.checkpoint()

        if not ledger.stat().st_size:
            os.chmod(ledger, 0o600)
        append("reserved", charge)
        state = "failed"
        previous_handler = signal.signal(signal.SIGALRM, check)
        previous_timeout = resource.getrlimit(resource.RLIMIT_CPU)
        # Use a kernel CPU ceiling as well as the accounting/watchdog check.
        soft = (started + charge) // 1_000_000_000 + 1
        hard = previous_timeout[1]
        resource.setrlimit(resource.RLIMIT_CPU, (soft if hard < 0 else min(soft, hard), hard))
        previous_as = resource.getrlimit(resource.RLIMIT_AS)
        if sys.platform.startswith("linux"):
            hard_as = previous_as[1]
            resource.setrlimit(resource.RLIMIT_AS, (RSS_MAX if hard_as < 0 else min(RSS_MAX, hard_as), hard_as))
        signal.setitimer(signal.ITIMER_REAL, 0.05, 0.05)
        try:
            yield active
            active.checkpoint()
            state = "completed"
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, previous_handler)
            resource.setrlimit(resource.RLIMIT_CPU, previous_timeout)
            if sys.platform.startswith("linux"):
                resource.setrlimit(resource.RLIMIT_AS, previous_as)
            delta = process_time_ns() - started
            if state == "completed":
                # Release the reservation only after measuring actual CPU usage.
                append(state, delta - charge)
            else:
                append(state, 0)
