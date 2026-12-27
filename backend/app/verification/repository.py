"""Extract a bounded structural inventory from a ZIP without extracting files to disk."""

import ast
import stat
from hashlib import sha256
from io import BytesIO
from pathlib import PurePosixPath
from zipfile import BadZipFile, ZipFile

from app.verification.parsing import parse_source

MAX_ARCHIVE_BYTES = 1_048_576
MAX_ENTRIES = 128
MAX_EXPANDED_BYTES = 2_097_152
MAX_PYTHON_FILE_BYTES = 16_384
MAX_RELATIONSHIPS_PER_FILE = 40
SKIP_DIRECTORIES = {".git", ".venv", "venv", "node_modules", "__pycache__"}


class ArchiveRejected(ValueError):
    pass


def safe_archive_path(name: str) -> PurePosixPath:
    parts = name.rstrip("/").split("/")
    if (
        len(name) > 192 or "\\" in name or ":" in name or any(ord(character) < 32 for character in name)
        or any(part in ("", ".", "..") for part in parts)
    ):
        raise ArchiveRejected("Archive contains an invalid path.")
    return PurePosixPath(*parts)


def analyze_file(path: PurePosixPath, source: str) -> dict:
    result: dict = {
        "path": str(path), "source": source,
        "sha256": sha256(source.encode("utf-8")).hexdigest(), "status": "parsed", "symbols": [], "imports": [],
    }
    try:
        tree = parse_source(source)
    except (SyntaxError, RecursionError, ValueError):
        result["status"] = "unparsed"
        return result
    for node in tree.body:
        if len(result["symbols"]) + len(result["imports"]) >= MAX_RELATIONSHIPS_PER_FILE:
            result["status"] = "partial"
            break
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            result["symbols"].append({"name": node.name, "line": node.lineno, "kind": type(node).__name__})
        if isinstance(node, ast.ImportFrom):
            result["imports"].append({"name": "." * node.level + (node.module or ""), "line": node.lineno})
        if isinstance(node, ast.Import):
            for alias in node.names:
                if len(result["symbols"]) + len(result["imports"]) >= MAX_RELATIONSHIPS_PER_FILE:
                    result["status"] = "partial"
                    break
                result["imports"].append({"name": alias.name, "line": node.lineno})
    return result


def inspect_zip(data: bytes) -> dict:
    if not data or len(data) > MAX_ARCHIVE_BYTES:
        raise ArchiveRejected("Upload a ZIP file no larger than 1 MiB.")
    files = []
    skipped = []
    try:
        with ZipFile(BytesIO(data)) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ENTRIES or sum(item.file_size for item in entries) > MAX_EXPANDED_BYTES:
                raise ArchiveRejected("Archive exceeds entry or expanded-size limits.")
            seen: set[PurePosixPath] = set()
            for entry in entries:
                path = safe_archive_path(entry.filename)
                if path in seen:
                    raise ArchiveRejected("Archive contains a duplicate path.")
                seen.add(path)
                file_type = stat.S_IFMT(entry.external_attr >> 16)
                if file_type not in (0, stat.S_IFREG, stat.S_IFDIR) or entry.flag_bits & 1:
                    raise ArchiveRejected("Archive contains a special or encrypted entry.")
                if entry.is_dir() or path.suffix != ".py" or SKIP_DIRECTORIES.intersection(path.parts):
                    continue
                if entry.file_size > MAX_PYTHON_FILE_BYTES:
                    skipped.append({"path": str(path), "reason": "Source file exceeds 16 KiB."})
                    continue
                try:
                    with archive.open(entry) as stream:
                        raw = stream.read(MAX_PYTHON_FILE_BYTES + 1)
                    if len(raw) > MAX_PYTHON_FILE_BYTES:
                        raise ArchiveRejected("Expanded file exceeds the source limit.")
                    files.append(analyze_file(path, raw.decode("utf-8")))
                except UnicodeDecodeError:
                    skipped.append({"path": str(path), "reason": "Source is not UTF-8."})
    except (BadZipFile, NotImplementedError, RuntimeError, OSError, EOFError) as error:
        raise ArchiveRejected("ZIP is invalid or uses unsupported compression.") from error
    return {"files": files, "skipped": skipped, "archive_sha256": sha256(data).hexdigest()}
