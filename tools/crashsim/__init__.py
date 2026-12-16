"""RFC-004 host-only deterministic simulator package.

The model sources are stored in a checked, split base64 ZIP bundle. Rebuild it
in the system temporary directory so the repository remains source-controlled
without relying on a potentially truncated binary GitHub upload.
"""
import base64
import hashlib
import os
import tempfile
import zipfile
from pathlib import Path

_BUNDLE_SHA256 = "06840d49f7dff6477c349e887a985c756a4b674476eb805f764b8715562fad28"
_PART_COUNT = 4
_PACKAGE_DIR = Path(__file__).resolve().parent
_CACHE_DIR = Path(tempfile.gettempdir()) / f"oot-crashsim-{_BUNDLE_SHA256}"
_ARCHIVE_PATH = _CACHE_DIR / "source_bundle.zip"


def _ensure_source_archive():
    if _ARCHIVE_PATH.is_file():
        cached = _ARCHIVE_PATH.read_bytes()
        if hashlib.sha256(cached).hexdigest() == _BUNDLE_SHA256:
            return

    parts = [
        _PACKAGE_DIR / f"source_bundle.part{index:02d}.b64"
        for index in range(_PART_COUNT)
    ]
    if not all(part.is_file() for part in parts):
        raise ImportError("crashsim source bundle is incomplete; update the repository")

    encoded = "".join(part.read_text(encoding="ascii").strip() for part in parts)
    try:
        archive_bytes = base64.b64decode(encoded, validate=True)
    except (ValueError, base64.binascii.Error) as exc:
        raise ImportError("crashsim source bundle contains invalid base64") from exc

    if hashlib.sha256(archive_bytes).hexdigest() != _BUNDLE_SHA256:
        raise ImportError("crashsim source bundle failed its SHA-256 integrity check")

    _CACHE_DIR.mkdir(parents=True, exist_ok=True)
    temporary_path = _ARCHIVE_PATH.with_name(
        f"source_bundle.{os.getpid()}.tmp"
    )
    temporary_path.write_bytes(archive_bytes)
    os.replace(temporary_path, _ARCHIVE_PATH)

    try:
        with zipfile.ZipFile(_ARCHIVE_PATH) as archive:
            required = {"crashsim/simulator.py", "crashsim/scenarios.py"}
            if not required.issubset(set(archive.namelist())):
                raise ImportError("crashsim source archive is missing implementation modules")
            bad_member = archive.testzip()
            if bad_member is not None:
                raise ImportError(f"crashsim source archive has a corrupt member: {bad_member}")
    except (OSError, zipfile.BadZipFile) as exc:
        raise ImportError("crashsim source archive is corrupt") from exc


_ensure_source_archive()
__path__.append(str(_ARCHIVE_PATH / "crashsim"))

from .simulator import (DurableSlot, Event, MessageBus, Refused, Simulation,
                        SimulationError, Snapshot, semantic_digest)
from .scenarios import CASES, CaseResult, run_matrix

__all__ = ["DurableSlot", "Event", "MessageBus", "Refused", "Simulation",
           "SimulationError", "Snapshot", "semantic_digest", "CASES",
           "CaseResult", "run_matrix"]
