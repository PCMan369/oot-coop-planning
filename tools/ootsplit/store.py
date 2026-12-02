"""Offline model of the RFC-001 s5 write/recovery protocol (for P8 and P10).

This is a *model* used on scratch directories only. It is not SaveManager code.
It never touches anything but the directory it is given. Re-parse + rename is
NOT proof of power-loss durability (RFC s5.9); the model fsyncs the file and the
directory where the OS allows, but a simulated crash cannot prove durability.
"""
import json
import os
import shutil

from . import splitlib as S


class SimulatedCrash(Exception):
    pass


class VerifyError(S.SaveToolError):
    pass


def to_bytes(container):
    return json.dumps(container, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _fsync_dir(d):
    try:
        fd = os.open(d, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except OSError:
        pass


def paths(directory, name):
    p = os.path.join(directory, name)
    return p, p + ".temp", p + ".prev", os.path.splitext(p)[0] + ".pre-split.bak"


def write_safely(directory, name, data, crash=None):
    """tmp write -> fsync -> rotate .prev -> rename. crash=(step, arg) simulates power loss.

    steps: tmp_partial(arg=bytes written), after_tmp, prev_partial(arg=bytes), after_prev, after_rename
    """
    path, tmp, prev, _ = paths(directory, name)
    step, arg = crash if crash else (None, None)
    with open(tmp, "wb") as f:
        if step == "tmp_partial":
            f.write(data[:arg])
            f.flush()
            raise SimulatedCrash(step)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    if step == "after_tmp":
        raise SimulatedCrash(step)
    if os.path.exists(path):
        if step == "prev_partial":
            with open(path, "rb") as src, open(prev, "wb") as dst:
                dst.write(src.read()[:arg])
            raise SimulatedCrash(step)
        shutil.copyfile(path, prev)
        with open(prev, "rb") as f:
            os.fsync(f.fileno())
    if step == "after_prev":
        raise SimulatedCrash(step)
    os.replace(tmp, path)
    _fsync_dir(directory)
    if step == "after_rename":
        raise SimulatedCrash(step)


def commit(directory, name, container, mt, expected_legacy=None, crash=None):
    """Verify-before-rename (RFC s5.2): serialize, re-parse, identity-check, then write."""
    data = to_bytes(container)
    if expected_legacy is not None:
        try:
            again = json.loads(data.decode("utf-8"))
            if S.canon(S.Recombine(again, mt)) != S.canon(expected_legacy):
                raise VerifyError("recombined image differs from the live image")
        except VerifyError:
            raise
        except Exception as ex:
            raise VerifyError("re-parse/identity check failed: %s" % ex)
    write_safely(directory, name, data, crash=crash)


class LoadResult:
    def __init__(self, status, container=None, source=None, detail=""):
        self.status, self.container, self.source, self.detail = status, container, source, detail

    def __repr__(self):
        return "LoadResult(%s, source=%s, %s)" % (self.status, self.source, self.detail)


def _inspect(raw, mt):
    """-> ('ok', container) | ('corrupt', why) | ('version', why). Pure."""
    try:
        c = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as ex:
        return "corrupt", "JSON parse failure/truncation: %s" % ex
    try:
        st = S.split_state(c)
    except S.SaveToolError as ex:
        return "corrupt", str(ex)
    if st == "inconsistent":
        return "version", "base beside world/player (RFC-001 s4, A5): refused, not corruption"
    if st == "legacy":
        return "ok", c
    if st != "split":
        return "corrupt", "state %s" % st
    try:
        S.check_versions(c, mt)
    except S.VersionError as ex:
        return "version", str(ex)
    except S.SaveToolError as ex:
        return "corrupt", str(ex)
    try:
        S.Recombine(c, mt)           # in-file checks
    except S.VersionError as ex:
        return "version", str(ex)
    except S.SaveToolError as ex:
        return "corrupt", "in-file check failed: %s" % ex
    return "ok", c


def load(directory, name, mt):
    """current -> .prev -> .pre-split.bak, ONLY while the file is corrupt/truncated.

    An unsupported version is refused: nothing is written, no fallback (RFC s5.4).
    This function performs no writes at all.
    """
    path, _, prev, bak = paths(directory, name)
    notes = []
    for label, p in (("current", path), ("prev", prev), ("pre-split.bak", bak)):
        if not os.path.exists(p):
            notes.append("%s missing" % label)
            continue
        with open(p, "rb") as f:
            raw = f.read()
        kind, val = _inspect(raw, mt)
        if kind == "ok":
            return LoadResult("ok", val, label, "; ".join(notes))
        if kind == "version":
            return LoadResult("refused", None, label, val)
        notes.append("%s: %s" % (label, val))
    return LoadResult("unrecoverable", None, None, "; ".join(notes))
