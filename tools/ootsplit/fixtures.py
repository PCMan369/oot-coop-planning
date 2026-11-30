"""SYNTHETIC save fixtures. Built from the RFC-001 field list, NOT from real saves.

They exercise the logic for P1-P7, P9, P10 and the P8 model. Per RFC-001 s6 they
do NOT count as real-save P2/P8 evidence. Key names follow RFC-001/Audit; the real
JSON key names are unverified, which is why the real-save run is still required.
"""
import copy
import random

SYNTHETIC = True


def _word(rng, width, density):
    v = 0
    for b in range(width):
        if rng.random() < density:
            v |= 1 << b
    return v


def _other_sections(rng):
    # Deliberately odd content: key order, unicode, nested nulls, big ints.
    return {
        "sohStats": {"version": 1, "data": {"z": 1, "a": [1, 2, {"k": None}], "fileCreatedAt": 1700000000,
                                            "entrances": {"version": 1, "data": {"b": 2, "a": 1}},
                                            "scenes": {"version": 1, "data": [rng.randrange(1 << 32) for _ in range(4)]}}},
        "trackerData": {"version": 1, "data": {"name": "café ☃", "flags": [True, False, None]}},
        "itemTrackerData": {"version": 1, "data": {"n": 12345678901234567890}},
        "hintTrackerData": {"version": 1, "data": {}},
        "speedrun": {"version": 1, "data": {"splits": [0.5, 1.25]}},
    }


def make_base_data(seed, density, profile="normal"):
    rng = random.Random(seed)
    d = {}
    d["dayTime"] = rng.randrange(0x10000)
    d["nightFlag"] = rng.randrange(2)
    d["totalDays"] = rng.randrange(0, 400)
    d["linkAge"] = rng.randrange(2)
    d["worldMapAreaData"] = _word(rng, 8, density)
    d["healthCapacity"] = 16 * rng.randrange(3, 21)
    d["health"] = 16 * rng.randrange(3, 21)
    d["healthAccumulator"] = 0
    d["magicLevel"] = rng.randrange(3)
    d["magic"] = rng.randrange(97)
    d["isMagicAcquired"] = rng.randrange(2)
    d["isDoubleMagicAcquired"] = rng.randrange(2)
    d["isDoubleDefenseAcquired"] = rng.randrange(2)
    d["rupees"] = rng.randrange(1000)
    d["swordHealth"] = rng.randrange(9)
    d["bgsFlag"] = rng.randrange(2)
    d["playerName"] = [rng.randrange(64) for _ in range(8)]
    d["deaths"] = rng.randrange(50)
    d["equips"] = {"buttonItems": [rng.randrange(255) for _ in range(4)], "equipment": _word(rng, 16, density)}
    d["childEquips"] = {"buttonItems": [rng.randrange(255) for _ in range(4)]}
    d["adultEquips"] = {"buttonItems": [rng.randrange(255) for _ in range(4)]}
    d["horseData"] = {"scene": rng.randrange(100), "pos": [1, 2, 3]}
    d["highScores"] = [rng.randrange(1 << 16) for _ in range(7)]
    d["gsFlags"] = [_word(rng, 32, density) for _ in range(6)]
    d["eventChkInf"] = [_word(rng, 16, density) for _ in range(14)]
    d["itemGetInf"] = [_word(rng, 16, density) for _ in range(4)]
    d["infTable"] = [_word(rng, 16, density) for _ in range(30)]
    d["inventory"] = {
        "items": [rng.randrange(256) for _ in range(24)],
        "ammo": [rng.randrange(50) for _ in range(16)],
        "equipment": _word(rng, 16, density),
        "upgrades": _word(rng, 32, density),
        "questItems": _word(rng, 32, density),
        "dungeonItems": [rng.randrange(8) for _ in range(20)],
        "dungeonKeys": [rng.randrange(9) for _ in range(19)],
        "defenseHearts": rng.randrange(20),
        "gsTokens": rng.randrange(101),
    }
    d["sceneFlags"] = [{k: _word(rng, 32, density) for k in ("chest", "swch", "clear", "collect", "unk", "rooms", "floors")}
                       for _ in range(124)]
    # Unresolved / unknown data that must survive verbatim:
    d["randomizerInf"] = [rng.randrange(256) for _ in range(12)]
    d["cutsceneIndex"] = rng.randrange(0xFFF0, 0xFFFF)
    d["ship"] = {"quest": {"id": 0}, "future": [1, {"x": None}]}
    d["unknownFutureField"] = {"nested": [1, 2, {"deep": [None, True, "s"]}], "f": 1.5}
    if profile == "new":
        for k in ("eventChkInf", "itemGetInf", "infTable"):
            d[k] = [0] * len(d[k])
        d["gsFlags"] = [0] * 6
        for sc in d["sceneFlags"]:
            for k in sc:
                sc[k] = 0
        d["sceneFlags"][5]["swch"] = 0x40000000   # a new file starts at 0x1E (RFC s1.3)
        d["inventory"]["questItems"] = 0
    elif profile == "allones":
        d["eventChkInf"] = [0xFFFF] * 14
        d["itemGetInf"] = [0xFFFF] * 4
        d["infTable"] = [0xFFFF] * 30
        d["gsFlags"] = [0xFFFFFFFF] * 6
        d["inventory"]["questItems"] = 0xFFFFFFFF
        for sc in d["sceneFlags"]:
            for k in sc:
                sc[k] = 0xFFFFFFFF
    elif profile == "adversarial":
        # Things a mask table must not corrupt: wrong types, extra words/scenes, bits above width.
        d["eventChkInf"] = d["eventChkInf"] + [0x1FFFF, True]
        d["itemGetInf"][1] = -5
        d["infTable"][2] = "oops"
        d["infTable"][3] = None
        d["infTable"][4] = 1.0
        d["sceneFlags"] = d["sceneFlags"] + [{"chest": 1, "weird": [1]}, 7, {}]
        d["sceneFlags"][2]["swch"] = 2 ** 40 + 0x70000000
        d["sceneFlags"][3].pop("floors")
        d["sceneFlags"][4]["rooms"] = False
        d["inventory"]["questItems"] = 2 ** 33 + 0xF0000000
        d["inventory"]["extra"] = {"keep": [1, 2]}
        d["gsFlags"] = "not-a-list"
        d["dayTime"] = None
        d["unknownWord"] = 0xFFFFFFFF
    return d


def make_container(seed=1, density=0.5, profile="normal", base_version=4, quest="vanilla"):
    rng = random.Random(seed * 7919)
    base = {"version": base_version, "data": make_base_data(seed, density, profile)}
    secs = {"base": base}
    others = _other_sections(rng)
    # base is not the first section on purpose
    items = list(others.items())
    secs = dict([items[0], ("base", base)] + items[1:])
    return {"version": 1, "fileType": "vanilla", "sections": secs, "_synthetic": True}


FIXTURES = [
    ("synthetic:new-file", dict(seed=1, density=0.0, profile="new")),
    ("synthetic:early", dict(seed=2, density=0.1)),
    ("synthetic:mid", dict(seed=3, density=0.5)),
    ("synthetic:late", dict(seed=4, density=0.9)),
    ("synthetic:all-ones", dict(seed=5, density=1.0, profile="allones")),
    ("synthetic:adversarial", dict(seed=6, density=0.5, profile="adversarial")),
    ("synthetic:minimal", None),
]


def build(name_kwargs):
    name, kw = name_kwargs
    if kw is None:
        return {"version": 1, "fileType": "vanilla", "sections": {"base": {"version": 4, "data": {}}}}
    return make_container(**kw)


def all_fixtures():
    return [(n, build((n, kw))) for n, kw in FIXTURES]


def default_params(tag="A", mode="individual"):
    return dict(campaign_id="camp-" + tag, created_at=1700000000, player_id="player-" + tag,
                updated_at=1700000100, skulltula_mode=mode, quest="vanilla")  # explicit; real runs derive it


def real_params(tag="A", mode="individual"):
    """Split() arguments for real-save runs: NO explicit quest, so Split() must derive it."""
    p = default_params(tag, mode)
    del p["quest"]
    return p


def pair_for_replace():
    """Two different synthetic saves for the P5 world-replacement test."""
    return build(("a", dict(seed=11, density=0.5))), build(("b", dict(seed=12, density=0.5)))


def clone(x):
    return copy.deepcopy(x)
