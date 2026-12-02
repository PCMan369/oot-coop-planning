"""RFC-001 s2 physical layout mapper (TASK-004 checkpoint 2). Pure; no I/O.

`splitlib` keeps validator-internal trees that mirror `base.data` addresses
(world.data = the W tree, player.data = the P tree). RFC-001 s2.2/s2.3 define the
physical schema (`clock`, `flags`, `scenes`, `progress`, `claims`, `local`). This
module maps between the two **losslessly and fail-closed**: an unknown key is an
error, never silently dropped or defaulted. Groups and arrays with no W/P bit in the
source tree are omitted (not defaulted), so the mapping is a bijection on valid input.

    to_rfc(split)    validator-form split container  -> RFC-layout container
    from_rfc(rfc)    RFC-layout container            -> validator-form container
    split_rfc(...)   Split() then to_rfc()           (legacy -> on-disk split form)
    recombine_rfc(rfc, mt)  from_rfc() then Recombine()   (on-disk split -> legacy)

Section order is canonical (sorted keys). `canonical_bytes` is the one JSON
encoding the C++ codec must reproduce byte-for-byte (see tools/golden/README).
"""
import copy
import json
import re

from . import splitlib as S

ID128 = re.compile(r"[0-9a-f]{32}")              # A4: 128-bit id as 32 lowercase hex

# World tree key -> RFC group (None = top level of the world data). RFC-001 s2.2.
WORLD_CLOCK = ("dayTime", "nightFlag", "totalDays", "linkAge")
WORLD_FLAGS = ("eventChkInf", "itemGetInf", "infTable")
WORLD_SCENES = "sceneFlags"          # RFC name: `scenes`
WORLD_MAP = "worldMapAreaData"
WORLD_HEADER = ("schemaVersion", "maskVersion", "campaign", "revision", "sourcePlayerId",
                "updatedAt", "gsConsumed", "completion")
# Player tree key -> RFC `claims` (everything else goes to `progress`). RFC-001 s2.3.
PLAYER_CLAIM_FLAGS = ("eventChkInf", "itemGetInf", "infTable")
PLAYER_CLAIM_SCENES = "sceneFlags"
PLAYER_CLAIM_GS = "gsFlags"
PLAYER_HEADER = ("schemaVersion", "maskVersion", "playerId", "lastCampaignId", "baseSection")


class MapperError(S.SaveToolError):
    """The container is not mappable (unknown or misplaced key). Never silently repaired."""


def canonical_bytes(container):
    """The canonical on-disk JSON: sorted keys, compact separators, UTF-8, no trailing newline."""
    return json.dumps(container, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def contains_float(x):
    if isinstance(x, float):
        return True
    if isinstance(x, dict):
        return any(contains_float(v) for v in x.values())
    if isinstance(x, list):
        return any(contains_float(v) for v in x)
    return False


def _need(d, keys, what):
    if type(d) is not dict:
        raise MapperError("%s is not an object" % what)
    missing = [k for k in keys if k not in d]
    if missing:
        raise MapperError("%s lacks %s" % (what, ", ".join(missing)))


def _only(d, allowed, what):
    if type(d) is not dict:
        raise MapperError("%s is not an object" % what)
    extra = sorted(set(d) - set(allowed))
    if extra:
        raise MapperError("%s has unknown key(s): %s" % (what, ", ".join(extra)))


# ---------------------------------------------------------------- world
def _world_to_rfc(w):
    _need(w, WORLD_HEADER + ("data",), "world")
    _only(w, WORLD_HEADER + ("data",), "world")
    tree = w["data"]
    if type(tree) is not dict:
        raise MapperError("world.data is not an object")
    known = set(WORLD_CLOCK) | set(WORLD_FLAGS) | {WORLD_SCENES, WORLD_MAP}
    _only(tree, known, "world W tree")
    out = {k: copy.deepcopy(w[k]) for k in WORLD_HEADER}
    out["clock"] = {k: copy.deepcopy(tree[k]) for k in WORLD_CLOCK if k in tree}
    out["flags"] = {k: copy.deepcopy(tree[k]) for k in WORLD_FLAGS if k in tree}
    if WORLD_SCENES in tree:
        out["scenes"] = copy.deepcopy(tree[WORLD_SCENES])
    if WORLD_MAP in tree:
        out["worldMapAreaData"] = copy.deepcopy(tree[WORLD_MAP])
    return out


def _world_from_rfc(w):
    _need(w, WORLD_HEADER + ("clock", "flags"), "RFC world")
    _only(w, WORLD_HEADER + ("clock", "flags", "scenes", "worldMapAreaData"), "RFC world")
    _only(w["clock"], WORLD_CLOCK, "world.clock")
    _only(w["flags"], WORLD_FLAGS, "world.flags")
    tree = {}
    tree.update(copy.deepcopy(w["clock"]))
    tree.update(copy.deepcopy(w["flags"]))
    if "scenes" in w:
        tree[WORLD_SCENES] = copy.deepcopy(w["scenes"])
    if "worldMapAreaData" in w:
        tree[WORLD_MAP] = copy.deepcopy(w["worldMapAreaData"])
    out = {k: copy.deepcopy(w[k]) for k in WORLD_HEADER}
    out["data"] = tree
    return out


# ---------------------------------------------------------------- player
def _player_to_rfc(p):
    _need(p, PLAYER_HEADER + ("data", "local"), "player")
    _only(p, PLAYER_HEADER + ("data", "local"), "player")
    tree = p["data"]
    if type(tree) is not dict:
        raise MapperError("player.data is not an object")
    claim_keys = set(PLAYER_CLAIM_FLAGS) | {PLAYER_CLAIM_SCENES, PLAYER_CLAIM_GS}
    out = {k: copy.deepcopy(p[k]) for k in PLAYER_HEADER}
    out["progress"] = {k: copy.deepcopy(v) for k, v in tree.items() if k not in claim_keys}
    claims = {"flags": {k: copy.deepcopy(tree[k]) for k in PLAYER_CLAIM_FLAGS if k in tree}}
    if PLAYER_CLAIM_SCENES in tree:
        claims["scenes"] = copy.deepcopy(tree[PLAYER_CLAIM_SCENES])
    if PLAYER_CLAIM_GS in tree:
        claims["gsFlags"] = copy.deepcopy(tree[PLAYER_CLAIM_GS])
    out["claims"] = claims
    loc = p["local"]
    _need(loc, ("transient", "unresolved"), "player.local")
    _only(loc, ("transient", "unresolved"), "player.local")
    out["local"] = {"unresolved": copy.deepcopy(loc["unresolved"]), "transient": copy.deepcopy(loc["transient"])}
    return out


def _player_from_rfc(p):
    _need(p, PLAYER_HEADER + ("progress", "claims", "local"), "RFC player")
    _only(p, PLAYER_HEADER + ("progress", "claims", "local"), "RFC player")
    claims = p["claims"]
    _need(claims, ("flags",), "player.claims")
    _only(claims, ("flags", "scenes", "gsFlags"), "player.claims")
    _only(claims["flags"], PLAYER_CLAIM_FLAGS, "player.claims.flags")
    if type(p["progress"]) is not dict:
        raise MapperError("player.progress is not an object")
    claim_keys = set(PLAYER_CLAIM_FLAGS) | {PLAYER_CLAIM_SCENES, PLAYER_CLAIM_GS}
    clash = sorted(set(p["progress"]) & claim_keys)
    if clash:
        raise MapperError("player.progress holds claim key(s): %s" % ", ".join(clash))
    tree = copy.deepcopy(p["progress"])
    tree.update(copy.deepcopy(claims["flags"]))
    if "scenes" in claims:
        tree[PLAYER_CLAIM_SCENES] = copy.deepcopy(claims["scenes"])
    if "gsFlags" in claims:
        tree[PLAYER_CLAIM_GS] = copy.deepcopy(claims["gsFlags"])
    loc = p["local"]
    _need(loc, ("transient", "unresolved"), "player.local")
    _only(loc, ("transient", "unresolved"), "player.local")
    out = {k: copy.deepcopy(p[k]) for k in PLAYER_HEADER}
    out["data"] = tree
    out["local"] = {"transient": copy.deepcopy(loc["transient"]), "unresolved": copy.deepcopy(loc["unresolved"])}
    return out


# ---------------------------------------------------------------- container
def _sec(container, name):
    secs = container.get("sections") if type(container) is dict else None
    if type(secs) is not dict or name not in secs:
        raise MapperError("container lacks sections.%s" % name)
    sec = secs[name]
    if type(sec) is not dict or set(sec) != {"version", "data"}:
        raise MapperError("sections.%s must be exactly {version, data}" % name)
    return sec


def _canonical_sections(container, world, player):
    secs = dict(container["sections"])
    secs["world"], secs["player"] = world, player
    out = {k: v for k, v in container.items() if k != "sections"}
    out["sections"] = {k: secs[k] for k in sorted(secs)}
    return out


def _need_split(container, what):
    st = S.split_state(container)
    if st == "inconsistent":
        raise S.InconsistentError("base present beside world/player (RFC-001 s4, A5): refused, file untouched")
    if st == "damaged":
        raise S.DamagedError("exactly one of world/player present (damaged; recover per RFC s5)")
    if st != "split":
        raise MapperError("%s needs a split container (state %r)" % (what, st))


def to_rfc(container):
    """Validator-form split container -> RFC-layout split container (sections sorted)."""
    _need_split(container, "to_rfc")
    w, p = _sec(container, "world"), _sec(container, "player")
    world = {"version": w["version"], "data": _world_to_rfc(w["data"])}
    player = {"version": p["version"], "data": _player_to_rfc(p["data"])}
    return _canonical_sections(copy.deepcopy(container), world, player)


def from_rfc(container):
    """RFC-layout split container -> validator-form split container."""
    _need_split(container, "from_rfc")
    w, p = _sec(container, "world"), _sec(container, "player")
    world = {"version": w["version"], "data": _world_from_rfc(w["data"])}
    player = {"version": p["version"], "data": _player_from_rfc(p["data"])}
    return _canonical_sections(copy.deepcopy(container), world, player)


class InvalidIdError(MapperError):
    """A campaign/player id or a timestamp violates RFC-001 s2 (A3/A4). Refused, never repaired."""


def _is_id(v):
    return isinstance(v, str) and ID128.fullmatch(v) is not None


def _is_ms(v):
    return type(v) is int and v >= 0


def check_ids(rfc):
    """A3/A4: ids are 32 lowercase hex; createdAt/updatedAt are non-negative integers (Unix ms).

    Checked on an RFC-layout split container. Malformed structure raises MapperError; a bad value
    raises InvalidIdError (a MapperError). Called by split_rfc (output) and recombine_rfc (input).
    """
    secs = rfc.get("sections") if type(rfc) is dict else None
    w = secs.get("world", {}).get("data") if type(secs) is dict and type(secs.get("world")) is dict else None
    p = secs.get("player", {}).get("data") if type(secs) is dict and type(secs.get("player")) is dict else None
    if type(w) is not dict or type(p) is not dict:
        raise MapperError("check_ids needs world and player sections")
    camp = w.get("campaign")
    if type(camp) is not dict:
        raise MapperError("world.campaign is not an object")
    problems = []
    if not _is_id(camp.get("id")):
        problems.append("campaign.id is not 128-bit lowercase hex")
    if not _is_id(p.get("playerId")):
        problems.append("playerId is not 128-bit lowercase hex")
    # RFC-001 s2 declares these as strings only: a type check, deliberately no 128-bit format requirement
    if type(w.get("sourcePlayerId")) is not str:
        problems.append("sourcePlayerId is not a string")
    lc = p.get("lastCampaignId", 0)
    if lc is not None and type(lc) is not str:
        problems.append("lastCampaignId is neither a string nor null")
    if not _is_ms(camp.get("createdAt")):
        problems.append("campaign.createdAt is not a non-negative integer (Unix ms)")
    if not _is_ms(w.get("updatedAt")):
        problems.append("updatedAt is not a non-negative integer (Unix ms)")
    if problems:
        raise InvalidIdError("; ".join(problems))


def derive_created_at(container, now_ms):
    """A3: `sohStats.fileCreatedAt` if it is a positive integer (Unix ms), else migration time (ms)."""
    stats = container.get("sections", {}).get("sohStats", {}) if type(container) is dict else {}
    data = stats.get("data") if type(stats) is dict else None
    v = data.get("fileCreatedAt") if type(data) is dict else None
    if type(v) is int and v > 0:
        return v
    if type(now_ms) is not int or now_ms < 0:
        raise MapperError("now_ms must be a non-negative integer (Unix ms)")
    return now_ms


def split_rfc(container, mt, **params):
    """Legacy container -> on-disk RFC-layout split container."""
    rfc = to_rfc(S.Split(container, mt, **params))
    check_ids(rfc)
    return rfc


def recombine_rfc(rfc, mt):
    """On-disk RFC-layout split container -> legacy container. Ids and timestamps are checked first."""
    _need_split(rfc, "recombine_rfc")
    check_ids(rfc)
    return S.Recombine(from_rfc(rfc), mt)
