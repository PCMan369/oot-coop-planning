"""Pure Split / Recombine / ReplaceWorld over the JSON save container (RFC-001 s2, s4).

No file IO, no randomness, no clock, no game dependencies. Inputs are never
mutated and outputs never alias inputs (everything is deep-copied).

Section payloads are TREES THAT MIRROR base.data ADDRESSES (validator-internal
representation; the RFC s2 grouping into clock/flags/scenes/claims/progress is a
presentation mapping left to the integration task):

  sections.world.data.data           W tree   (shared)
  sections.player.data.data          P tree   (personal)
  sections.player.data.local.transient   T tree
  sections.player.data.local.unresolved  U tree (verbatim remainder, skeleton incl.)

Every bit/field not classified W/P/T lands in the U tree unchanged.
"""
import copy
import itertools
import json

from .masks import _isint

SCHEMA_VERSION = 1


class SaveToolError(Exception):
    pass


class SplitError(SaveToolError):
    pass


class QuestMismatchError(SplitError):
    """ReplaceWorld refused because the incoming world's quest differs (RFC s2.2)."""


class UnsupportedFileTypeError(SplitError):
    """The save's top-level fileType is not a supported vanilla save (rando, speedrun, ...)."""


class VersionError(SaveToolError):
    pass


class InconsistentError(VersionError):
    """RFC-001 s4 (A5): `base` present beside `world`/`player`. Refuse; leave the file untouched."""


class OwnershipError(SaveToolError):
    pass


class DamagedError(SaveToolError):
    pass


class JoinRequired(SaveToolError):
    pass


def canon(x):
    """Canonical JSON text: key order ignored, 1 / True / 1.0 distinguished."""
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def exact(x):
    """JSON text preserving key order (for 'byte-for-byte' section checks)."""
    return json.dumps(x, separators=(",", ":"), ensure_ascii=False)


# ---------------------------------------------------------------- trees
def _step(node, key, new):
    if _isint(key):
        if type(node) is not list:
            raise SplitError("tree shape conflict at index %r" % (key,))
        while len(node) <= key:
            node.append(None)
        if node[key] is None:
            node[key] = new
        return node[key]
    if type(node) is not dict:
        raise SplitError("tree shape conflict at key %r" % (key,))
    return node.setdefault(key, new)


def _container_for(next_key):
    return [] if _isint(next_key) else {}


def _put(root, addr, value):
    node = root
    for i, key in enumerate(addr[:-1]):
        node = _step(node, key, _container_for(addr[i + 1]))
    last = addr[-1]
    if _isint(last):
        while len(node) <= last:
            node.append(None)
        node[last] = value
    else:
        node[last] = value


def _ensure(root, addr, empty):
    if not addr:
        return
    node = root
    for i, key in enumerate(addr):
        new = empty if i == len(addr) - 1 else _container_for(addr[i + 1])
        node = _step(node, key, new)


def _merge(a, b, strict_len=False):
    """Combine two contribution trees. None = no contribution."""
    if a is None:
        return copy.deepcopy(b)
    if b is None:
        return copy.deepcopy(a)
    if type(a) is dict and type(b) is dict:
        out = {}
        for k in list(a) + [k for k in b if k not in a]:
            out[k] = _merge(a.get(k), b.get(k), strict_len)
        return out
    if type(a) is list and type(b) is list:
        if strict_len and len(b) > len(a):
            raise OwnershipError("component list longer than the verbatim skeleton")
        n = max(len(a), len(b))
        return [_merge(a[i] if i < len(a) else None, b[i] if i < len(b) else None, strict_len) for i in range(n)]
    if _isint(a) and _isint(b):
        if a & b:
            raise OwnershipError("components claim the same bits (%#x)" % (a & b))
        return a | b
    raise OwnershipError("components conflict on a non-word value")


# ---------------------------------------------------------------- split core
def split_data(data, mt):
    """base.data -> (W, P, T, U) trees."""
    if type(data) is not dict:
        raise SplitError("base.data must be a JSON object")
    W, P, T, U = {}, {}, {}, {}

    def walk(node, addr):
        loc = mt.locate(addr)
        if loc is not None and _isint(node) and node >= 0:
            w, p, t = mt.class_masks(loc)
            if w:
                _put(W, addr, node & w)
            if p:
                _put(P, addr, node & p)
            if t:
                _put(T, addr, node & t)
            _put(U, addr, node & ~(w | p | t))
            return
        wc = mt.whole_class(addr) if addr else None
        if wc is not None:
            _put(W if wc == "W" else P, addr, copy.deepcopy(node))
            return
        if type(node) is dict:
            _ensure(U, addr, {})
            for k, v in node.items():
                walk(v, addr + (k,))
        elif type(node) is list:
            _ensure(U, addr, [])
            for i, v in enumerate(node):
                walk(v, addr + (i,))
        else:
            _put(U, addr, copy.deepcopy(node))

    walk(data, ())
    return W, P, T, U


def recombine_data(W, P, T, U, mt, strict=True):
    """Merge the four trees; the verbatim U skeleton goes first (fixes list lengths)."""
    acc = copy.deepcopy(U) if U is not None else {}
    for tree in (W, P, T):
        acc = _merge(acc, tree, strict_len=strict)
    return acc


def validate_component(tree, cls, mt):
    """Ownership enforcement. cls in W/P/T/U. Raises OwnershipError."""
    bad = []

    def chk(node, addr, in_list):
        if node is None and in_list:
            return
        loc = mt.locate(addr)
        if loc is not None:
            w, p, t = mt.class_masks(loc)
            if cls == "U":
                if _isint(node) and node >= 0 and node & (w | p | t):
                    bad.append("U tree carries classified bits at %s" % (addr,))
            elif not (_isint(node) and node >= 0):
                bad.append("%s tree has non-word value at %s" % (cls, addr))
            elif node & ~{"W": w, "P": p, "T": t}[cls]:
                bad.append("%s tree has bits outside its mask at %s (%#x)" % (cls, addr, node & ~{"W": w, "P": p, "T": t}[cls]))
            return
        wc = mt.whole_class(addr) if addr else None
        if wc is not None:
            if wc != cls:
                bad.append("%s tree holds class-%s field %s" % (cls, wc, ".".join(map(str, addr))))
            return
        if type(node) is dict:
            for k, v in node.items():
                chk(v, addr + (k,), False)
        elif type(node) is list:
            for i, v in enumerate(node):
                chk(v, addr + (i,), True)
        elif cls != "U":
            bad.append("%s tree holds unclassified data at %s" % (cls, addr))

    if tree is not None and type(tree) is not dict:
        bad.append("component payload is not an object")
    else:
        chk(tree or {}, (), False)
    if bad:
        raise OwnershipError("; ".join(bad[:8]) + (" ..." if len(bad) > 8 else ""))


# ---------------------------------------------------------------- container
def _sections(container):
    if type(container) is not dict or type(container.get("sections")) is not dict:
        raise SplitError("not a save container (needs a 'sections' object)")
    return container["sections"]


# Pinned source (Shipwright ad4168a, soh/soh/util.h `FileType`): the top-level "fileType" is an integer;
# SaveManager.cpp writes it from IS_RANDO / IS_SPEEDRUN, and LoadFile treats a missing key as vanilla.
FILE_TYPE_NAMES = {0: "vanilla", 1: "rando", 2: "preset", 3: "spoiler", 4: "speedrun"}


def unsupported_reason(container):
    """None if the legacy container is a splittable vanilla save, else a human-readable reason.

    Only fileType == 0 (or a missing key, which the pinned loader treats as vanilla) is supported.
    Speedrun (4), rando (1) and every other value are refused. isMasterQuest alone is never used to
    classify a file: speedrun-master saves also write isMasterQuest=true.
    """
    secs = container.get("sections") if type(container) is dict else None
    if "fileType" in container:
        ft = container["fileType"]
        if not _isint(ft):
            return "fileType %r is not an integer (pinned loader expects the FileType enum)" % (ft,)
        if ft != 0:
            return "fileType %d (%s) is not split; only vanilla (0) is supported" % (ft, FILE_TYPE_NAMES.get(ft, "unknown"))
        return None
    if type(secs) is dict and "randomizer" in secs:
        # Pinned startup scan infers rando-ness from the section when fileType is absent: ambiguous, so refuse.
        return "fileType absent and a randomizer section is present (ambiguous legacy file)"
    return None


def derive_quest(container):
    """Campaign quest for a SUPPORTED vanilla container: 'mq' iff base.data.isMasterQuest is exactly True.

    Refuses unsupported file types first, so isMasterQuest is never read from a speedrun/rando file.
    """
    reason = unsupported_reason(container)
    if reason:
        raise UnsupportedFileTypeError(reason)
    data = container.get("sections", {}).get("base", {}).get("data")
    return "mq" if type(data) is dict and data.get("isMasterQuest") is True else "vanilla"


def check_versions(container, mt):
    """Version gate shared by Recombine/ReplaceWorld/load. Raises VersionError."""
    secs = _sections(container)
    for name in ("world", "player"):
        sec = secs[name]
        if type(sec) is not dict or type(sec.get("data")) is not dict:
            raise DamagedError("section %s malformed" % name)
        if sec.get("version") != mt.schema_version:
            raise VersionError("section %s version %r unsupported (build knows %r)" % (name, sec.get("version"), mt.schema_version))
        d = sec["data"]
        if not _isint(d.get("schemaVersion")) or d.get("schemaVersion") != mt.schema_version:
            raise VersionError("%s.schemaVersion %r unsupported" % (name, d.get("schemaVersion")))
        if not _isint(d.get("maskVersion")) or d.get("maskVersion") != mt.version:
            raise VersionError("%s.maskVersion %r unsupported (build knows %r)" % (name, d.get("maskVersion"), mt.version))
    if secs["world"]["data"]["maskVersion"] != secs["player"]["data"]["maskVersion"]:
        raise VersionError("world/player maskVersion mismatch")


# RFC-001 s2.3 (A1): the base loaders the build registers (SaveManager.cpp L177-187). Only v4-shaped
# data is ever split (migration happens at a full save, which writes base v4).
BASE_LOADER_VERSIONS = (1, 2, 3, 4)
SPLIT_BASE_VERSION = 4


def split_state(container):
    """legacy | split | damaged | inconsistent | unknown (RFC-001 s4, A5)."""
    secs = _sections(container)
    hw, hp, hb = "world" in secs, "player" in secs, "base" in secs
    if hb and (hw or hp):
        return "inconsistent"     # A5: refuse, never silently ignore `base`
    if hw and hp:
        return "split"
    if hw != hp:
        return "damaged"
    return "legacy" if hb else "unknown"


def Split(container, mt, *, campaign_id, created_at, player_id, updated_at,
          source_player_id=None, skulltula_mode="individual", quest=None,
          last_campaign_id=None):
    """Legacy container (sections.base) -> split container (world + player). Pure."""
    state = split_state(container)
    if state == "inconsistent":
        raise InconsistentError("base present beside world/player (RFC-001 s4, A5): refused, file untouched")
    if state != "legacy":
        raise SplitError("cannot split a container in state %r" % state)
    reason = unsupported_reason(container)
    if reason:
        raise UnsupportedFileTypeError("not split: " + reason + " (D-021)")
    if skulltula_mode not in ("individual", "shared"):
        raise SplitError("skulltula_mode must be 'individual' or 'shared'")
    src = copy.deepcopy(container)
    secs = src["sections"]
    base = secs["base"]
    if type(base) is not dict or "data" not in base:
        raise SplitError("sections.base has no data")
    W, P, T, U = split_data(base["data"], mt)
    if quest is None:      # real saves carry isMasterQuest (stays U); derive the campaign quest from it
        quest = derive_quest(container)
    gs_consumed = []
    if skulltula_mode == "shared":          # D-029: seed from the founding save
        gs = base["data"].get("gsFlags")
        if type(gs) is list and all(_isint(x) for x in gs):
            gs_consumed = list(gs)
    world = {
        "schemaVersion": mt.schema_version, "maskVersion": mt.version,
        "campaign": {"id": campaign_id, "createdAt": created_at, "quest": quest,
                     "skulltulaMode": skulltula_mode, "skulltulaModeLockedAtRevision": None},
        "revision": 0,
        "sourcePlayerId": source_player_id if source_player_id is not None else player_id,
        "updatedAt": updated_at,
        "gsConsumed": gs_consumed,
        "completion": {},
        "data": W,
    }
    if not _isint(base.get("version")):
        raise SplitError("sections.base.version missing or not an integer")
    if base["version"] != SPLIT_BASE_VERSION:
        raise VersionError("sections.base.version %r: only v%d is split (migrate at a full save first)"
                           % (base["version"], SPLIT_BASE_VERSION))
    names = sorted(secs)                    # canonical order (A1): sections are always written sorted
    index = names.index("base")
    player = {
        "schemaVersion": mt.schema_version, "maskVersion": mt.version,
        "playerId": player_id, "lastCampaignId": last_campaign_id,
        "baseSection": {"index": index, "meta": {k: v for k, v in base.items() if k != "data"}},
        "data": P,
        "local": {"transient": T, "unresolved": U},
    }
    new_secs = {}
    for name in sorted((set(names) - {"base"}) | {"world", "player"}):    # canonical sorted order
        if name == "world":
            new_secs[name] = {"version": mt.schema_version, "data": world}
        elif name == "player":
            new_secs[name] = {"version": mt.schema_version, "data": player}
        else:
            new_secs[name] = secs[name]
    out = {k: v for k, v in src.items() if k != "sections"}
    out["sections"] = new_secs
    out = {k: out[k] for k in container if k in out}
    return out


def _check_state_for_recombine(container):
    st = split_state(container)
    if st == "inconsistent":
        raise InconsistentError("base present beside world/player (RFC-001 s4, A5): refused, file untouched")
    if st == "damaged":
        raise DamagedError("exactly one of world/player present (damaged; recover per RFC s5)")
    if st != "split":
        raise SplitError("container is not split (state %r)" % st)


def Recombine(container, mt):
    """Split container -> legacy container with a rebuilt sections.base. Pure."""
    _check_state_for_recombine(container)
    c = copy.deepcopy(container)
    check_versions(c, mt)
    secs = c["sections"]
    world, player = secs["world"]["data"], secs["player"]["data"]
    local = player.get("local")
    if type(local) is not dict:
        raise DamagedError("player.local missing")
    W, P = world.get("data"), player.get("data")
    T, U = local.get("transient"), local.get("unresolved")
    for cls, tree in (("W", W), ("P", P), ("T", T), ("U", U)):
        validate_component(tree, cls, mt)
    data = recombine_data(W, P, T, U, mt)
    bs = player.get("baseSection")
    if type(bs) is not dict or type(bs.get("meta")) is not dict or not _isint(bs.get("index")):
        raise DamagedError("player.baseSection malformed")
    meta = bs["meta"]
    if "data" in meta:
        raise DamagedError("player.baseSection.meta must not contain 'data'")
    if not _isint(meta.get("version")):
        raise DamagedError("player.baseSection.meta.version missing or not an integer")
    if meta["version"] not in BASE_LOADER_VERSIONS:
        raise VersionError("base section version %r has no registered loader" % (meta["version"],))
    names = sorted(n for n in secs if n not in ("world", "player"))
    if bs["index"] != sum(1 for n in names if n < "base"):
        raise DamagedError("player.baseSection.index %r does not match canonical sorted order (expected %d)"
                           % (bs["index"], sum(1 for n in names if n < "base")))
    base = dict(meta)
    base["data"] = data
    sections = {}
    for n in sorted(names + ["base"]):          # canonical sorted order (A1)
        sections[n] = base if n == "base" else secs[n]
    out = {k: v for k, v in c.items() if k != "sections"}
    out["sections"] = sections
    return {k: out[k] for k in container if k in out}


def ReplaceWorld(container, new_world_section, mt, *, join=False):
    """Replace ONLY sections.world (D-002, D-023). player/local are untouched.

    new_world_section: a world section ({"version","data"}) or a split container.
    Same campaign + revision <= current is a no-op (idempotent, RFC s5.5).
    A different campaign id needs join=True (join flow, D-023).
    """
    _check_state_for_recombine(container)
    check_versions(container, mt)
    if "sections" in new_world_section and "world" in new_world_section.get("sections", {}):
        _check_state_for_recombine(new_world_section)
        check_versions(new_world_section, mt)      # refuse a source file with ANY version problem
        new_world_section = new_world_section["sections"]["world"]
    nw = copy.deepcopy(new_world_section)
    tmp = {"sections": {"world": nw, "player": container["sections"]["player"]}}
    check_versions(tmp, mt)            # new world must carry the same versions
    wd, cur = nw["data"], container["sections"]["world"]["data"]
    validate_component(wd.get("data"), "W", mt)   # nothing but W bits may enter
    for k in ("campaign", "revision", "gsConsumed"):
        if k not in wd:
            raise DamagedError("incoming world lacks %s" % k)
    if wd["campaign"].get("quest") != cur["campaign"].get("quest"):
        raise QuestMismatchError("quest mismatch: cannot apply a %r world to a %r save" % (wd["campaign"].get("quest"), cur["campaign"].get("quest")))
    same = wd["campaign"].get("id") == cur["campaign"].get("id")
    if not same and not join:
        raise JoinRequired("different campaign id: use the join flow")
    if same and wd["revision"] <= cur["revision"]:
        return copy.deepcopy(container)
    out = copy.deepcopy(container)
    out["sections"]["world"] = nw
    return out


# ---------------------------------------------------------------- helpers
def effective_gs_flags(container, mt):
    """Runtime view (RFC s2.3): personal gsFlags, OR world.gsConsumed in shared mode."""
    secs = container["sections"]
    personal = secs["player"]["data"]["data"].get("gsFlags") or []
    world = secs["world"]["data"]
    if world["campaign"]["skulltulaMode"] != "shared":
        return list(personal)
    cons = world.get("gsConsumed") or []
    n = max(len(personal), len(cons))
    return [(personal[i] if i < len(personal) else 0) | (cons[i] if i < len(cons) else 0) for i in range(n)]


def params_of(container):
    """Recover Split() arguments from a split container (for P3)."""
    w = container["sections"]["world"]["data"]
    p = container["sections"]["player"]["data"]
    return dict(campaign_id=w["campaign"]["id"], created_at=w["campaign"]["createdAt"],
                player_id=p["playerId"], updated_at=w["updatedAt"],
                source_player_id=w["sourcePlayerId"],
                skulltula_mode=w["campaign"]["skulltulaMode"], quest=w["campaign"]["quest"],
                last_campaign_id=p["lastCampaignId"])


# ---- exact startup metadata (TASK-004 checkpoint 2) -----------------------------------------
# Read set of the pinned StartupCheckAndInitMeta (Shipwright ad4168a, SaveManager.cpp L615-770),
# vanilla (fileType 0) path only. Sizes: SaveManager.h playerName[8], inventoryItems[24].
META_REQUIRED = ("deaths", "playerName", "healthCapacity", "health", "rupees",
                 "isMagicAcquired", "isDoubleMagicAcquired")
META_INV_REQUIRED = ("questItems", "items", "equipment", "upgrades", "gsTokens", "defenseHearts")
PLAYER_NAME_LEN = 8
INVENTORY_ITEMS_LEN = 24
# Names of every field the metadata contains (the read set; P9 compares each one).
META_KEYS = ("deaths", "playerName", "healthCapacity", "health", "questItems", "inventoryItems",
             "equipment", "upgrades", "isMagicAcquired", "isDoubleMagicAcquired", "rupees", "gsTokens",
             "isDoubleDefenseAcquired", "filenameLanguage", "defense", "requiresOriginal",
             "requiresMasterQuest", "quest", "fileType", "buildVersionMajor", "buildVersionMinor",
             "buildVersionPatch", "buildVersion")
QUEST_NORMAL, QUEST_MASTER, QUEST_SPEEDRUN, QUEST_SPEEDRUN_MASTER = 0, 1, 4, 5


class MetaError(SaveToolError):
    """The pinned scan would throw here (a required key is missing/malformed): slot invalid."""


def _req(d, key, what="base"):
    if type(d) is not dict or key not in d:
        raise MetaError("%s.%s missing" % (what, key))
    return d[key]


def _int_arr(v, n, what):
    if type(v) is not list or len(v) < n:
        raise MetaError("%s is not an array of at least %d" % (what, n))
    return list(v[:n])


def meta_from_blocks(base_data, stats_data, file_type):
    """THE pure metadata function: (base.data, sohStats.data, fileType) -> fileMetaInfo fields.

    Mirrors the pinned scan for fileType 0 (missing fileType = 0). The split path calls this with the
    in-memory recombined base block, so it is identical to the legacy path by construction.
    """
    if file_type is None:
        file_type = 0
    if file_type != 0:
        raise UnsupportedFileTypeError("metadata for fileType %r is not modelled (only vanilla is split)" % (file_type,))
    b = base_data
    if type(b) is not dict:
        raise MetaError("base.data is not an object")
    m = {k: _req(b, k) for k in ("deaths", "healthCapacity", "health", "rupees",
                                 "isMagicAcquired", "isDoubleMagicAcquired")}
    m["playerName"] = _int_arr(_req(b, "playerName"), PLAYER_NAME_LEN, "base.playerName")
    inv = _req(b, "inventory")
    m["questItems"] = _req(inv, "questItems", "base.inventory")
    m["inventoryItems"] = _int_arr(_req(inv, "items", "base.inventory"), INVENTORY_ITEMS_LEN, "base.inventory.items")
    m["equipment"] = _req(inv, "equipment", "base.inventory")
    m["upgrades"] = _req(inv, "upgrades", "base.inventory")
    m["gsTokens"] = _req(inv, "gsTokens", "base.inventory")
    m["defense"] = _req(inv, "defenseHearts", "base.inventory")
    m["isDoubleDefenseAcquired"] = b.get("isDoubleDefenseAcquired", b.get("doubleDefense", 0))
    m["filenameLanguage"] = b.get("filenameLanguage", 0)
    mq = b.get("isMasterQuest", False)
    m["requiresOriginal"] = not mq
    m["requiresMasterQuest"] = bool(mq)
    m["quest"] = QUEST_MASTER if mq else QUEST_NORMAL
    m["fileType"] = file_type
    st = stats_data if type(stats_data) is dict else {}
    for k in ("buildVersionMajor", "buildVersionMinor", "buildVersionPatch"):
        m[k] = st.get(k, 0)
    m["buildVersion"] = st.get("buildVersion", "")
    return m


def _sections_stats(container):
    st = container.get("sections", {}).get("sohStats")
    d = st.get("data") if type(st) is dict else None
    return d if type(d) is dict else {}


def meta_from_base(container):
    """Metadata from a LEGACY container (reads sections.base.data, sohStats, top-level fileType)."""
    return meta_from_blocks(container["sections"]["base"]["data"], _sections_stats(container),
                            container.get("fileType"))


def _lookup(trees, path):
    """Value at `path` across the W/P/T/U trees: integers are OR-ed (bits partition across trees)."""
    found = []
    for tr in trees:
        node = tr
        for k in path:
            node = node.get(k) if type(node) is dict else None
        if node is not None:
            found.append(node)
    if not found:
        return None
    if len(found) == 1:
        return found[0]
    if all(type(v) is int for v in found):
        out = 0
        for v in found:
            out |= v
        return out
    raise MetaError("field %s present in several trees with non-integer values" % ".".join(path))


def meta_from_sections(container):
    """Metadata read straight from the split sections WITHOUT Recombine (an independent path for P9)."""
    p = container["sections"]["player"]["data"]
    W = container["sections"]["world"]["data"]["data"]
    P, loc = p["data"], p["local"]
    trees = (P, W, loc["transient"], loc["unresolved"])
    base = {}
    for path in (("deaths",), ("playerName",), ("healthCapacity",), ("health",), ("rupees",),
                 ("isMagicAcquired",), ("isDoubleMagicAcquired",), ("isDoubleDefenseAcquired",),
                 ("doubleDefense",), ("filenameLanguage",), ("isMasterQuest",),
                 ("inventory", "questItems"), ("inventory", "items"), ("inventory", "equipment"),
                 ("inventory", "upgrades"), ("inventory", "gsTokens"), ("inventory", "defenseHearts")):
        v = _lookup(trees, path)
        if v is not None:
            node = base
            for k in path[:-1]:
                node = node.setdefault(k, {})
            node[path[-1]] = v
    return meta_from_blocks(base, _sections_stats(container), container.get("fileType"))
