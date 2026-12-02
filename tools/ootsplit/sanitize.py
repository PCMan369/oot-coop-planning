"""Deterministic sanitizer for real-derived fixtures (TASK-004 checkpoint 2). Pure; no I/O.

Real save files stay LOCAL. Only the output of `sanitize()` may ever be committed, and only after
the owner has reviewed the first such fixture (D-036). The sanitizer keeps structure, key names,
array lengths and every `base.data` field the tests need (the flag words), and replaces what can
identify a session or a person:

  * `base.data.playerName` -> fixed "TEST" in OoT file-name encoding
  * `sohStats` -> every number 0, every string "", except the four build-version fields that the
    pinned startup scan reads, and `fileCreatedAt` (fixed positive Unix ms so metadata paths run)
  * every other non-`base` section (trackers, notes, ...) -> numbers 0, strings "", floats 0
  * booleans and nulls are kept; unknown top-level keys are kept

`leaks(original, sanitized)` lists any distinctive original value that survived.
"""
import copy
import json
import re

PLAYER_NAME_TEST = [29, 14, 28, 29, 62, 62, 62, 62]       # "TEST" + spaces (0-9, A-Z = 10-35, space = 62)
FILE_CREATED_AT = 1700000000000                           # fixed, positive Unix ms (A3)
KEEP_STATS = ("buildVersionMajor", "buildVersionMinor", "buildVersionPatch", "buildVersion")


def _zero(x):
    """Keep shape, bool and None; numbers -> 0, strings -> ''."""
    if isinstance(x, bool) or x is None:
        return x
    if isinstance(x, (int, float)):
        return 0
    if isinstance(x, str):
        return ""
    if isinstance(x, list):
        return [_zero(v) for v in x]
    if isinstance(x, dict):
        return {k: _zero(v) for k, v in x.items()}
    raise TypeError("unsupported JSON value %r" % (type(x),))


def sanitize(container):
    c = copy.deepcopy(container)
    secs = c.get("sections", {})
    for name, sec in secs.items():
        data = sec.get("data") if isinstance(sec, dict) else None
        if name == "base":
            if isinstance(data, dict) and "playerName" in data:
                data["playerName"] = list(PLAYER_NAME_TEST)
        elif name == "sohStats" and isinstance(data, dict):
            keep = {k: data[k] for k in KEEP_STATS if k in data}
            new = _zero(data)
            new.update(keep)
            if "fileCreatedAt" in data:
                new["fileCreatedAt"] = FILE_CREATED_AT
            sec["data"] = new
        elif isinstance(sec, dict) and "data" in sec:
            sec["data"] = _zero(data)
    return c


def _leaves(x, out):
    if isinstance(x, bool) or x is None:
        return
    if isinstance(x, (int, float, str)):
        out.append(x)
    elif isinstance(x, list):
        for v in x:
            _leaves(v, out)
    elif isinstance(x, dict):
        for v in x.values():
            _leaves(v, out)


def distinctive_values(container):
    """Values from the ORIGINAL that must not survive: name bytes, large numbers/timestamps in
    non-base sections, non-empty strings in non-base sections (build version excepted)."""
    out = {"name": None, "numbers": set(), "strings": set()}
    secs = container.get("sections", {})
    base = secs.get("base", {}).get("data", {}) if isinstance(secs.get("base"), dict) else {}
    if isinstance(base, dict) and isinstance(base.get("playerName"), list):
        out["name"] = list(base["playerName"])
    for name, sec in secs.items():
        if name == "base" or not isinstance(sec, dict):
            continue
        vals = []
        d = sec.get("data")
        if name == "sohStats" and isinstance(d, dict):
            d = {k: v for k, v in d.items() if k not in KEEP_STATS}
        _leaves(d, vals)
        for v in vals:
            if isinstance(v, str) and v:
                out["strings"].add(v)
            elif isinstance(v, (int, float)) and not isinstance(v, bool) and abs(v) >= 100000 and (int(v) + 1) & int(v):
                out["numbers"].add(v)      # 2**n-1 bitmasks (e.g. 0xFFFFFFFF) are generic, not identifying
    return out


def leaks(original, sanitized):
    """Problems (empty list = clean). Checks the canonical text of `sanitized`."""
    text = json.dumps(sanitized, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    dv = distinctive_values(original)
    problems = []
    if dv["name"] is not None and dv["name"] != PLAYER_NAME_TEST:
        pat = ",".join(str(v) for v in dv["name"])
        if re.search(r"(?<![0-9,])" + re.escape(pat) + r"(?![0-9])", text):
            problems.append("player name bytes present")
    for n in sorted(dv["numbers"], key=str):
        if n == FILE_CREATED_AT:
            continue
        if re.search(r"(?<![0-9.\-])" + re.escape(json.dumps(n)) + r"(?![0-9.])", text):
            problems.append("number %s present" % n)
    for s in sorted(dv["strings"]):
        if json.dumps(s, ensure_ascii=False) in text:
            problems.append("string %r present" % s)
    return problems
