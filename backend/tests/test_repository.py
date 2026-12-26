from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from app.verification.repository import ArchiveRejected, inspect_zip


def zip_bytes(entries: dict[str, str]) -> bytes:
    data = BytesIO()
    with ZipFile(data, "w", ZIP_DEFLATED) as archive:
        for path, source in entries.items():
            archive.writestr(path, source)
    return data.getvalue()


def test_inventory_reports_source_locations_and_imports_without_extracting():
    result = inspect_zip(zip_bytes({
        "src/main.py": "from .policy import valid\n\ndef eligible(age):\n    return age <= 18\n",
        "src/policy.py": "def valid():\n    return True\n",
        ".git/hooks/pre-commit": "outside analysis scope",
    }))
    first, second = result["files"]
    assert first["path"] == "src/main.py"
    assert first["imports"] == [{"name": ".policy", "line": 1}]
    assert first["symbols"] == [{"name": "eligible", "line": 3, "kind": "FunctionDef"}]
    assert second["path"] == "src/policy.py"


def test_paths_outside_repository_are_rejected():
    with pytest.raises(ArchiveRejected, match="invalid path"):
        inspect_zip(zip_bytes({"../outside.py": "pass"}))
