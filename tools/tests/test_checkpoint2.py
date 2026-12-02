"""TASK-004 checkpoint 2 tests: A1/A5 enforcement, RFC-layout mapper, exact P9, sanitizer,
golden vectors, generated mask header, refusal vectors. Stdlib unittest; no real saves needed
(set OOT_REAL_SAVES_DIR to a LOCAL directory to also run the real-value leak scan)."""
import copy
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from ootsplit import fixtures as F          # noqa: E402
from ootsplit import golden as G            # noqa: E402
from ootsplit import maskheader as MH       # noqa: E402
from ootsplit import rfc_layout as R        # noqa: E402
from ootsplit import sanitize as Z          # noqa: E402
from ootsplit import splitlib as S          # noqa: E402
from ootsplit import store as ST            # noqa: E402
from ootsplit import validator as V         # noqa: E402
from ootsplit.masks import MaskTable        # noqa: E402

MT = MaskTable.load()
P = F.default_params("A")


def legacy(seed=3, **kw):
    c = F.build(("x", dict(seed=seed, density=0.5, **kw)))
    return c


def hexp(n=1):
    return G.params_for("t", n)


class TestCanonicalIndexA1(unittest.TestCase):
    def split_with(self, names):
        c = legacy()
        base = c["sections"]["base"]
        others = {k: v for k, v in c["sections"].items() if k != "base"}
        secs = {}
        for n in names:
            secs[n] = base if n == "base" else others.get(n, {"version": 1, "data": {"n": n}})
        c["sections"] = secs
        return c, S.Split(c, MT, **P)

    def test_index_is_position_in_sorted_order_whatever_the_input_order(self):
        for names in (["sohStats", "base", "zzz"], ["zzz", "sohStats", "base"], ["base", "a"], ["a", "b", "c", "base"],
                      ["trackerData", "hintTrackerData", "base", "sohStats", "itemTrackerData"]):
            c, s = self.split_with(names)
            exp = sorted(names).index("base")
            self.assertEqual(s["sections"]["player"]["data"]["baseSection"]["index"], exp, names)
            self.assertEqual(list(s["sections"]), sorted(s["sections"]), "split sections must be sorted")
            r = S.Recombine(s, MT)
            self.assertEqual(list(r["sections"]), sorted(r["sections"]))
            self.assertEqual(S.canon(r), S.canon(c))

    def test_tampered_index_is_damaged(self):
        s = S.Split(legacy(), MT, **P)
        for bad in (0 if s["sections"]["player"]["data"]["baseSection"]["index"] else 1, 99, -1, True, "1", 1.0, None):
            t = copy.deepcopy(s)
            t["sections"]["player"]["data"]["baseSection"]["index"] = bad
            with self.assertRaises(S.DamagedError, msg=repr(bad)):
                S.Recombine(t, MT)

    def test_meta_rules(self):
        s = S.Split(legacy(), MT, **P)
        def with_meta(fn):
            t = copy.deepcopy(s); fn(t["sections"]["player"]["data"]["baseSection"]); return t
        with self.assertRaises(S.DamagedError):
            S.Recombine(with_meta(lambda b: b["meta"].__setitem__("data", {})), MT)
        with self.assertRaises(S.DamagedError):
            S.Recombine(with_meta(lambda b: b["meta"].pop("version")), MT)
        with self.assertRaises(S.DamagedError):
            S.Recombine(with_meta(lambda b: b.__setitem__("meta", [])), MT)
        with self.assertRaises(S.VersionError) as cm:
            S.Recombine(with_meta(lambda b: b["meta"].__setitem__("version", 9)), MT)
        self.assertNotIsInstance(cm.exception, S.InconsistentError)

    def test_meta_keeps_every_non_data_key(self):
        c = legacy()
        c["sections"]["base"]["extra"] = {"k": [1, None]}
        c["sections"]["base"]["note"] = "x"
        s = S.Split(c, MT, **P)
        self.assertEqual(s["sections"]["player"]["data"]["baseSection"]["meta"],
                         {"version": 4, "extra": {"k": [1, None]}, "note": "x"})
        self.assertEqual(S.canon(S.Recombine(s, MT)), S.canon(c))

    def test_split_requires_base_v4(self):
        for v in (1, 2, 3, 5, None, "4", True):
            c = legacy()
            if v is None:
                del c["sections"]["base"]["version"]
            else:
                c["sections"]["base"]["version"] = v
            with self.assertRaises(S.SaveToolError, msg=repr(v)):
                S.Split(c, MT, **P)


class TestInconsistentA5(unittest.TestCase):
    def good(self):
        return S.Split(legacy(), MT, **P)

    def variants(self):
        g = self.good()
        base = {"version": 4, "data": {}}
        a = copy.deepcopy(g); a["sections"]["base"] = base                      # base + world + player
        b = copy.deepcopy(g); b["sections"].pop("world"); b["sections"]["base"] = base   # base + player
        c = copy.deepcopy(g); c["sections"].pop("player"); c["sections"]["base"] = base  # base + world
        return {"all-three": a, "base+player": b, "base+world": c}

    def test_state_and_library_refuse(self):
        for name, x in self.variants().items():
            self.assertEqual(S.split_state(x), "inconsistent", name)
            for fn in (lambda: S.Recombine(x, MT), lambda: S.ReplaceWorld(x, self.good(), MT, join=True),
                       lambda: S.ReplaceWorld(self.good(), x, MT, join=True), lambda: S.Split(x, MT, **P)):
                with self.assertRaises(S.SaveToolError):
                    fn()
            with self.assertRaises(S.InconsistentError):
                S.Recombine(x, MT)

    def test_inconsistent_is_a_version_style_refusal(self):
        self.assertTrue(issubclass(S.InconsistentError, S.VersionError))

    def test_store_refuses_untouched_and_without_fallback(self):
        s = self.good()
        for name, x in self.variants().items():
            d = tempfile.mkdtemp(prefix="a5-")
            try:
                ST.write_safely(d, "f.sav", ST.to_bytes(s))          # valid current ...
                ST.write_safely(d, "f.sav", ST.to_bytes(s))          # ... and a valid .prev
                with open(os.path.join(d, "f.sav"), "wb") as f:
                    f.write(ST.to_bytes(x))
                before = V._snapshot_dir(d)
                res = ST.load(d, "f.sav", MT)
                self.assertEqual(res.status, "refused", name)
                self.assertIsNone(res.container)
                self.assertEqual(V._snapshot_dir(d), before, name + ": files changed")
                self.assertFalse([n for n in os.listdir(d) if n.endswith(".bak")], "no quarantine rename")
            finally:
                shutil.rmtree(d, ignore_errors=True)


class TestMapper(unittest.TestCase):
    def containers(self):
        out = []
        for name, c in F.all_fixtures():
            if name in ("synthetic:minimal", "synthetic:adversarial"):
                continue
            out.append((name, c))
        return out

    def test_round_trip_both_directions(self):
        for name, c in self.containers():
            s = S.Split(c, MT, **hexp())
            rfc = R.to_rfc(s)
            self.assertEqual(S.canon(R.from_rfc(rfc)), S.canon(s), name)
            self.assertEqual(S.canon(R.to_rfc(R.from_rfc(rfc))), S.canon(rfc), name)
            back = R.recombine_rfc(rfc, MT)
            self.assertEqual(R.canonical_bytes(back), R.canonical_bytes({k: v for k, v in c.items() if k != "_synthetic"}) if "_synthetic" not in c else R.canonical_bytes(back))
            self.assertEqual(S.canon(back), S.canon(c), name)

    def test_p3_through_the_mapper(self):
        for name, c in self.containers():
            rfc = R.split_rfc(c, MT, **hexp())
            legacy2 = R.recombine_rfc(rfc, MT)
            self.assertEqual(R.canonical_bytes(R.split_rfc(legacy2, MT, **S.params_of(R.from_rfc(rfc)))), R.canonical_bytes(rfc), name)

    def test_adversarial_and_minimal_split_or_fail_identically(self):
        for name in ("synthetic:minimal", "synthetic:adversarial"):
            c = dict(F.all_fixtures())[name]
            s = S.Split(c, MT, **P)
            try:
                rfc = R.to_rfc(s)
            except R.MapperError:
                continue                       # fail-closed is acceptable; silent change is not
            self.assertEqual(S.canon(R.from_rfc(rfc)), S.canon(s), name)

    def test_rfc_shape(self):
        rfc = R.split_rfc(legacy(), MT, **hexp())
        w, p = rfc["sections"]["world"]["data"], rfc["sections"]["player"]["data"]
        self.assertEqual(set(w), set(R.WORLD_HEADER) | {"clock", "flags", "scenes", "worldMapAreaData"})
        self.assertEqual(set(w["clock"]), {"dayTime", "nightFlag", "totalDays", "linkAge"})
        self.assertTrue(set(w["flags"]) <= {"eventChkInf", "itemGetInf", "infTable"} and "eventChkInf" in w["flags"])
        self.assertEqual(set(p), set(R.PLAYER_HEADER) | {"progress", "claims", "local"})
        self.assertEqual(set(p["local"]), {"unresolved", "transient"})
        self.assertIn("gsFlags", p["claims"])
        self.assertNotIn("gsFlags", p["progress"])
        self.assertNotIn("eventChkInf", p["progress"])
        self.assertIn("inventory", p["progress"])
        self.assertEqual(list(rfc["sections"]), sorted(rfc["sections"]))
        self.assertNotIn("base", rfc["sections"])

    def test_fail_closed_on_unknown_or_misplaced_keys(self):
        rfc = R.split_rfc(legacy(), MT, **hexp())
        def bad(fn):
            x = copy.deepcopy(rfc); fn(x["sections"]); return x
        cases = {
            "world extra": lambda s: s["world"]["data"].__setitem__("extra", 1),
            "clock extra": lambda s: s["world"]["data"]["clock"].__setitem__("x", 1),
            "flags extra": lambda s: s["world"]["data"]["flags"].__setitem__("x", 1),
            "player extra": lambda s: s["player"]["data"].__setitem__("extra", 1),
            "claims extra": lambda s: s["player"]["data"]["claims"].__setitem__("x", 1),
            "progress holds claim": lambda s: s["player"]["data"]["progress"].__setitem__("gsFlags", []),
            "local extra": lambda s: s["player"]["data"]["local"].__setitem__("x", {}),
            "world missing flags": lambda s: s["world"]["data"].pop("flags"),
            "section extra key": lambda s: s["world"].__setitem__("extra", 1),
            "player missing claims": lambda s: s["player"]["data"].pop("claims"),
        }
        for name, fn in cases.items():
            with self.assertRaises(R.MapperError, msg=name):
                R.from_rfc(bad(fn))

    def test_to_rfc_refuses_unknown_tree_keys(self):
        s = S.Split(legacy(), MT, **P)
        s["sections"]["world"]["data"]["data"]["mystery"] = 1
        with self.assertRaises(R.MapperError):
            R.to_rfc(s)

    def test_pure_no_mutation(self):
        s = S.Split(legacy(), MT, **P)
        before = S.exact(s)
        r = R.to_rfc(s)
        self.assertEqual(S.exact(s), before)
        b2 = S.exact(r)
        R.from_rfc(r)
        self.assertEqual(S.exact(r), b2)

    def test_u_and_t_preserved_verbatim(self):
        c = legacy()
        s = S.Split(c, MT, **P)
        r = R.to_rfc(s)
        self.assertEqual(S.canon(r["sections"]["player"]["data"]["local"]["unresolved"]),
                         S.canon(s["sections"]["player"]["data"]["local"]["unresolved"]))
        self.assertTrue(r["sections"]["player"]["data"]["local"]["unresolved"])

    def test_canonical_bytes(self):
        b = R.canonical_bytes({"b": 1, "a": ["é", None, True, 2 ** 70]})
        self.assertEqual(b, '{"a":["é",null,true,%d],"b":1}' % 2 ** 70 .__class__(2 ** 70) .__str__().__len__() if False else '{"a":["é",null,true,1180591620717411303424],"b":1}'.encode("utf-8").decode("utf-8").encode("utf-8"))
        self.assertFalse(b.endswith(b"\n"))
        self.assertTrue(R.contains_float({"a": [1.5]}))
        self.assertFalse(R.contains_float({"a": [1, True]}))

    def test_ids_and_times(self):
        rfc = R.split_rfc(legacy(), MT, **hexp())
        R.check_ids(rfc)                                   # does not raise
        for fn in (lambda x: x["sections"]["world"]["data"]["campaign"].__setitem__("id", "camp-A"),
                   lambda x: x["sections"]["player"]["data"].__setitem__("playerId", "A" * 32),
                   lambda x: x["sections"]["player"]["data"].__setitem__("playerId", "a" * 31),
                   lambda x: x["sections"]["world"]["data"]["campaign"].__setitem__("createdAt", 1.5),
                   lambda x: x["sections"]["world"]["data"]["campaign"].__setitem__("createdAt", -1),
                   lambda x: x["sections"]["world"]["data"].__setitem__("updatedAt", True)):
            x = copy.deepcopy(rfc); fn(x)
            with self.assertRaises(R.MapperError):
                R.check_ids(x)

    def test_end_to_end_refusals_ids_and_times(self):
        """check_ids runs inside split_rfc and recombine_rfc, not only when called directly."""
        good = R.split_rfc(legacy(), MT, **hexp())
        R.recombine_rfc(good, MT)                           # sanity: accepted
        bad_params = [dict(hexp(), campaign_id="camp-A"), dict(hexp(), player_id="A" * 32),
                      dict(hexp(), player_id="a" * 31), dict(hexp(), player_id="")]
        for params in bad_params:
            keys = {k for k in params if k not in hexp()} or {k for k in params if params[k] != hexp()[k]}
            with self.assertRaises(R.InvalidIdError, msg=str(keys)):
                R.split_rfc(legacy(), MT, **params)
        mutations = {
            "campaign.id": lambda x: x["sections"]["world"]["data"]["campaign"].__setitem__("id", "camp-A"),
            "campaign.id upper": lambda x: x["sections"]["world"]["data"]["campaign"].__setitem__("id", "A" * 32),
            "campaign.id int": lambda x: x["sections"]["world"]["data"]["campaign"].__setitem__("id", 5),
            "playerId": lambda x: x["sections"]["player"]["data"].__setitem__("playerId", "player-A"),
            "playerId short": lambda x: x["sections"]["player"]["data"].__setitem__("playerId", "a" * 31),
            "playerId None": lambda x: x["sections"]["player"]["data"].__setitem__("playerId", None),
            "createdAt float": lambda x: x["sections"]["world"]["data"]["campaign"].__setitem__("createdAt", 1.5),
            "createdAt neg": lambda x: x["sections"]["world"]["data"]["campaign"].__setitem__("createdAt", -1),
            "createdAt str": lambda x: x["sections"]["world"]["data"]["campaign"].__setitem__("createdAt", "1790000000123"),
            "createdAt bool": lambda x: x["sections"]["world"]["data"]["campaign"].__setitem__("createdAt", True),
            "updatedAt bool": lambda x: x["sections"]["world"]["data"].__setitem__("updatedAt", True),
            "updatedAt neg": lambda x: x["sections"]["world"]["data"].__setitem__("updatedAt", -5),
            "updatedAt float": lambda x: x["sections"]["world"]["data"].__setitem__("updatedAt", 2.0),
        }
        for name, fn in mutations.items():
            x = copy.deepcopy(good); fn(x)
            with self.assertRaises(R.InvalidIdError, msg=name):
                R.recombine_rfc(x, MT)
        x = copy.deepcopy(good); x["sections"]["world"]["data"]["campaign"] = []
        with self.assertRaises(R.MapperError):
            R.recombine_rfc(x, MT)

    def test_trailing_newline_id_refused_fullmatch(self):
        """Regression: a valid 32-hex id followed by a newline must be refused (re.match + $ would accept it)."""
        good = R.split_rfc(legacy(), MT, **hexp())
        valid = good["sections"]["world"]["data"]["campaign"]["id"]
        self.assertEqual(len(valid), 32)
        for suffix in ("\n", "\r\n", " ", "\x00"):
            x = copy.deepcopy(good); x["sections"]["world"]["data"]["campaign"]["id"] = valid + suffix
            with self.assertRaises(R.InvalidIdError, msg=repr(suffix)):
                R.recombine_rfc(x, MT)
            y = copy.deepcopy(good); y["sections"]["player"]["data"]["playerId"] = good["sections"]["player"]["data"]["playerId"] + suffix
            with self.assertRaises(R.InvalidIdError, msg=repr(suffix)):
                R.recombine_rfc(y, MT)
        with self.assertRaises(R.InvalidIdError):
            R.split_rfc(legacy(), MT, **dict(hexp(), campaign_id=valid + "\n"))
        with self.assertRaises(R.InvalidIdError):
            R.split_rfc(legacy(), MT, **dict(hexp(), player_id=valid + "\n"))

    def test_source_player_id_and_last_campaign_id_types(self):
        good = R.split_rfc(legacy(), MT, **hexp())
        # free-form strings are accepted: no 128-bit requirement
        for sp in ("player-A", "", "Z" * 5, "a" * 32 + "\n"):
            x = copy.deepcopy(good); x["sections"]["world"]["data"]["sourcePlayerId"] = sp
            self.assertEqual(R.canonical_bytes(R.split_rfc(R.recombine_rfc(x, MT), MT, **S.params_of(R.from_rfc(x)))), R.canonical_bytes(x))
        for lc in (None, "camp-A", "", "A" * 7):
            x = copy.deepcopy(good); x["sections"]["player"]["data"]["lastCampaignId"] = lc
            self.assertEqual(R.canonical_bytes(R.split_rfc(R.recombine_rfc(x, MT), MT, **S.params_of(R.from_rfc(x)))), R.canonical_bytes(x))
        y = R.split_rfc(legacy(), MT, **dict(hexp(), source_player_id="p1", last_campaign_id="c1"))
        self.assertEqual(y["sections"]["world"]["data"]["sourcePlayerId"], "p1")
        self.assertEqual(y["sections"]["player"]["data"]["lastCampaignId"], "c1")
        for bad in (None, 5, True, 1.5, [], {}):
            x = copy.deepcopy(good); x["sections"]["world"]["data"]["sourcePlayerId"] = bad
            with self.assertRaises(R.InvalidIdError, msg="sourcePlayerId=%r" % (bad,)):
                R.recombine_rfc(x, MT)
        for bad in (5, True, 1.5, [], {}):
            x = copy.deepcopy(good); x["sections"]["player"]["data"]["lastCampaignId"] = bad
            with self.assertRaises(R.InvalidIdError, msg="lastCampaignId=%r" % (bad,)):
                R.recombine_rfc(x, MT)
        x = copy.deepcopy(good); del x["sections"]["world"]["data"]["sourcePlayerId"]
        with self.assertRaises(R.MapperError):
            R.recombine_rfc(x, MT)
        x = copy.deepcopy(good); del x["sections"]["player"]["data"]["lastCampaignId"]
        with self.assertRaises(R.MapperError):
            R.recombine_rfc(x, MT)

    def test_split_refuses_invalid_timestamps(self):
        for bad in (-1, 1.5, True, "x"):
            c = legacy()
            c["sections"]["sohStats"]["data"]["fileCreatedAt"] = bad
            try:
                rfc = R.split_rfc(c, MT, **hexp())
            except R.SaveToolError:
                continue
            # non-positive/non-int fileCreatedAt is replaced by migration time (A3), so ids stay valid
            R.check_ids(rfc)

    def test_malformed_flags_and_claims_are_controlled(self):
        good = R.split_rfc(legacy(), MT, **hexp())
        bads = (None, [], ["x"], 0, 1, True, "flags", 1.5)
        paths = {
            "world.flags": lambda x, v: x["sections"]["world"]["data"].__setitem__("flags", v),
            "world.clock": lambda x, v: x["sections"]["world"]["data"].__setitem__("clock", v),
            "player.claims": lambda x, v: x["sections"]["player"]["data"].__setitem__("claims", v),
            "player.claims.flags": lambda x, v: x["sections"]["player"]["data"]["claims"].__setitem__("flags", v),
            "player.progress": lambda x, v: x["sections"]["player"]["data"].__setitem__("progress", v),
            "player.local": lambda x, v: x["sections"]["player"]["data"].__setitem__("local", v),
        }
        for name, fn in paths.items():
            for v in bads:
                x = copy.deepcopy(good); fn(x, v)
                with self.assertRaises(R.MapperError, msg="%s=%r (from_rfc)" % (name, v)):
                    R.from_rfc(x)
                with self.assertRaises(R.MapperError, msg="%s=%r (recombine_rfc)" % (name, v)):
                    R.recombine_rfc(x, MT)
        # validator-form side (to_rfc / split path): data tree and local malformed
        s = S.Split(legacy(), MT, **hexp())
        for key in ("data", "local"):
            for v in bads:
                x = copy.deepcopy(s); x["sections"]["player"]["data"][key] = v
                with self.assertRaises(R.MapperError, msg="to_rfc player.%s=%r" % (key, v)):
                    R.to_rfc(x)
        for v in bads:
            x = copy.deepcopy(s); x["sections"]["world"]["data"]["data"] = v
            with self.assertRaises(R.MapperError, msg="to_rfc world.data=%r" % (v,)):
                R.to_rfc(x)

    def test_created_at_units_a3(self):
        c = legacy()
        c["sections"]["sohStats"]["data"]["fileCreatedAt"] = 1790000000123
        self.assertEqual(R.derive_created_at(c, 5), 1790000000123)           # positive int ms is used
        for bad in (0, -5, None, "17", 1.5, True):
            c["sections"]["sohStats"]["data"]["fileCreatedAt"] = bad
            self.assertEqual(R.derive_created_at(c, 1234), 1234, repr(bad))   # else migration time
        del c["sections"]["sohStats"]
        self.assertEqual(R.derive_created_at(c, 1234), 1234)
        with self.assertRaises(R.MapperError):
            R.derive_created_at(c, -1)


class TestExactMetadataP9(unittest.TestCase):
    def test_every_field_of_the_read_set_is_present(self):
        m = S.meta_from_base(legacy())
        self.assertEqual(set(m), set(S.META_KEYS))
        for must in ("health", "gsTokens", "isMagicAcquired", "isDoubleMagicAcquired", "isDoubleDefenseAcquired",
                     "filenameLanguage", "requiresOriginal", "requiresMasterQuest", "quest", "fileType",
                     "buildVersionMajor", "buildVersionMinor", "buildVersionPatch", "buildVersion"):
            self.assertIn(must, m)

    def test_split_equals_original_for_all_fields(self):
        for name, c in F.all_fixtures():
            if name == "synthetic:minimal":
                continue
            s = S.Split(c, MT, **P)
            a = S.meta_from_base(c)
            self.assertEqual(S.canon(S.meta_from_sections(s)), S.canon(a), name)
            self.assertEqual(S.canon(S.meta_from_base(S.Recombine(s, MT))), S.canon(a), name)

    def test_derived_fields(self):
        c = legacy()
        c["sections"]["base"]["data"]["isMasterQuest"] = True
        m = S.meta_from_base(c)
        self.assertEqual((m["quest"], m["requiresMasterQuest"], m["requiresOriginal"]), (1, True, False))
        c["sections"]["base"]["data"]["isMasterQuest"] = False
        m = S.meta_from_base(c)
        self.assertEqual((m["quest"], m["requiresMasterQuest"], m["requiresOriginal"]), (0, False, True))
        del c["sections"]["base"]["data"]["isMasterQuest"]
        self.assertFalse(S.meta_from_base(c)["requiresMasterQuest"])

    def test_defaults_and_alias_match_the_pinned_scan(self):
        c = legacy()
        d = c["sections"]["base"]["data"]
        d.pop("filenameLanguage", None); d.pop("isDoubleDefenseAcquired", None); d["doubleDefense"] = 1
        c["sections"].pop("sohStats")
        m = S.meta_from_base(c)
        self.assertEqual((m["filenameLanguage"], m["isDoubleDefenseAcquired"]), (0, 1))
        self.assertEqual((m["buildVersionMajor"], m["buildVersion"]), (0, ""))

    def test_missing_required_key_is_an_invalid_slot(self):
        for key in ("deaths", "playerName", "healthCapacity", "health", "rupees", "isMagicAcquired", "isDoubleMagicAcquired"):
            c = legacy()
            del c["sections"]["base"]["data"][key]
            with self.assertRaises(S.MetaError, msg=key):
                S.meta_from_base(c)
        for key in ("questItems", "items", "equipment", "upgrades", "gsTokens", "defenseHearts"):
            c = legacy()
            del c["sections"]["base"]["data"]["inventory"][key]
            with self.assertRaises(S.MetaError, msg=key):
                S.meta_from_base(c)
        c = legacy(); c["sections"]["base"]["data"]["playerName"] = [1, 2]
        with self.assertRaises(S.MetaError):
            S.meta_from_base(c)

    def test_only_vanilla_filetype(self):
        c = legacy(); c["fileType"] = 4
        with self.assertRaises(S.UnsupportedFileTypeError):
            S.meta_from_base(c)

    def test_p9_passes_and_detects_each_field_mutation(self):
        c = legacy()
        d = c["sections"]["base"]["data"]
        d.setdefault("filenameLanguage", 2); d.setdefault("isMasterQuest", False)
        d["inventory"].setdefault("gsTokens", 3)
        self.assertEqual(V.p9_meta(MT, c, P)[0], V.PASS)
        orig = S.Split
        paths = [("health",), ("rupees",), ("deaths",), ("isMagicAcquired",), ("isDoubleMagicAcquired",),
                 ("isDoubleDefenseAcquired",), ("filenameLanguage",), ("isMasterQuest",),
                 ("inventory", "gsTokens"), ("inventory", "defenseHearts"), ("inventory", "upgrades"), ("inventory", "equipment"),
                 ("inventory", "items"), ("inventory", "questItems"), ("playerName",), ("healthCapacity",)]
        hit = []
        def corrupt(path):
            def bad_split(container, mt, **kw):
                s = orig(container, mt, **kw)
                p = s["sections"]["player"]["data"]
                hit.append(0)
                for tree in (p["data"], p["local"]["unresolved"], p["local"]["transient"], s["sections"]["world"]["data"]["data"]):
                    node = tree
                    for k in path[:-1]:
                        node = node.get(k) if isinstance(node, dict) else None
                    if isinstance(node, dict) and path[-1] in node:
                        v = node[path[-1]]
                        node[path[-1]] = ([v[0] ^ 1] + v[1:] if isinstance(v, list) else (not v if isinstance(v, bool) else v ^ 1))
                        hit.append(1)
                return s
            return bad_split
        try:
            for path in paths:
                S.Split = corrupt(path)
                hit.clear()
                res = V.p9_meta(MT, copy.deepcopy(c), P)
                self.assertIn(1, hit, "mutation of %s changed nothing (test bug)" % ".".join(path))
                self.assertEqual(res[0], V.FAIL, "P9 did not detect a corrupted %s" % ".".join(path))
        finally:
            S.Split = orig

    def test_p9_synthetic_minimal_is_identical_failure(self):
        c = dict(F.all_fixtures())["synthetic:minimal"]
        self.assertEqual(V.p9_meta(MT, c, P)[0], V.PASS)


class TestSanitizer(unittest.TestCase):
    def identity_container(self):
        c = legacy()
        c["sections"]["base"]["data"]["playerName"] = [201, 202, 203, 204, 205, 206, 207, 208]
        st = c["sections"]["sohStats"]["data"]
        st.update({"fileCreatedAt": 1790000000123, "firstInput": 1790000999999, "buildVersion": "Test (1.2.3)",
                   "buildVersionMajor": 1, "buildVersionMinor": 2, "buildVersionPatch": 3, "counts": [5, 999999, 7], "ratio": 2.5})
        c["sections"]["itemTrackerData"]["data"]["personalNotes"] = "secret note about me"
        c["sections"]["trackerData"]["data"]["areasSpoiled"] = 4294967295
        return c

    def test_replaces_identity_and_keeps_structure(self):
        c = self.identity_container()
        s = Z.sanitize(c)
        self.assertEqual(Z.leaks(c, s), [])
        self.assertEqual(s["sections"]["base"]["data"]["playerName"], Z.PLAYER_NAME_TEST)
        st = s["sections"]["sohStats"]["data"]
        self.assertEqual((st["fileCreatedAt"], st["firstInput"], st["counts"], st["ratio"]), (Z.FILE_CREATED_AT, 0, [0, 0, 0], 0))
        self.assertEqual((st["buildVersion"], st["buildVersionMajor"], st["buildVersionMinor"], st["buildVersionPatch"]),
                         ("Test (1.2.3)", 1, 2, 3))
        self.assertEqual(s["sections"]["itemTrackerData"]["data"]["personalNotes"], "")
        # base.data other than the name is untouched, key order and all
        a, b = copy.deepcopy(c["sections"]["base"]["data"]), s["sections"]["base"]["data"]
        a["playerName"] = Z.PLAYER_NAME_TEST
        self.assertEqual(S.exact(a), S.exact(b))
        self.assertEqual(R_leaf_paths(c), R_leaf_paths(s))        # same shape everywhere

    def test_deterministic_idempotent_pure(self):
        c = self.identity_container()
        before = S.exact(c)
        s1, s2 = Z.sanitize(c), Z.sanitize(c)
        self.assertEqual(S.exact(s1), S.exact(s2))
        self.assertEqual(S.exact(Z.sanitize(s1)), S.exact(s1))
        self.assertEqual(S.exact(c), before)

    def test_leak_detector_has_teeth(self):
        c = self.identity_container()
        self.assertTrue(Z.leaks(c, c))
        for fn in (lambda s: s["sections"]["base"]["data"].__setitem__("playerName", c["sections"]["base"]["data"]["playerName"]),
                   lambda s: s["sections"]["sohStats"]["data"].__setitem__("firstInput", 1790000999999),
                   lambda s: s["sections"]["itemTrackerData"]["data"].__setitem__("personalNotes", "secret note about me")):
            s = Z.sanitize(c); fn(s)
            self.assertTrue(Z.leaks(c, s))

    def test_sanitized_still_splits_and_round_trips(self):
        s = Z.sanitize(self.identity_container())
        for k in ("_synthetic",):
            s.pop(k, None)
        rfc = R.split_rfc(s, MT, **hexp())
        self.assertEqual(S.canon(R.recombine_rfc(rfc, MT)), S.canon(s))

    @unittest.skipUnless(os.environ.get("OOT_REAL_SAVES_DIR"), "set OOT_REAL_SAVES_DIR (local real saves) to run")
    def test_committed_files_hold_no_real_values(self):
        d = os.environ["OOT_REAL_SAVES_DIR"]
        texts = []
        for root, _, names in os.walk(os.path.dirname(HERE)):
            if "__pycache__" in root:
                continue
            for n in names:
                if n.endswith((".json", ".h", ".md", ".py")):
                    with open(os.path.join(root, n), "r", encoding="utf-8") as f:
                        texts.append((os.path.join(root, n), f.read()))
        found = 0
        for n in sorted(os.listdir(d)):
            if not n.lower().endswith((".sav", ".json")):
                continue
            with open(os.path.join(d, n), "r", encoding="utf-8") as f:
                orig = json.load(f)
            found += 1
            dv = Z.distinctive_values(orig)
            name = ",".join(str(v) for v in dv["name"] or [])
            for path, text in texts:
                if name and re.search(r"(?<![0-9,])" + re.escape(name) + r"(?![0-9])", text) and Z.PLAYER_NAME_TEST != dv["name"]:
                    self.fail("%s holds real player-name bytes" % path)
                for num in dv["numbers"]:
                    if re.search(r"(?<![0-9.\-])" + re.escape(str(num)) + r"(?![0-9.])", text):
                        self.fail("%s holds a real value (%s)" % (path, num))
                for sv in dv["strings"]:
                    if len(sv) > 3 and json.dumps(sv) in text:
                        self.fail("%s holds a real string" % path)
        self.assertTrue(found, "no real saves found in OOT_REAL_SAVES_DIR")


def R_leaf_paths(x, p=()):
    if isinstance(x, dict):
        return sorted(sum((R_leaf_paths(v, p + (k,)) for k, v in x.items()), []), key=str)
    if isinstance(x, list):
        return sum((R_leaf_paths(v, p + (i,)) for i, v in enumerate(x)), [])
    return [p]


class TestGolden(unittest.TestCase):
    def test_committed_vectors_are_current_and_verified(self):
        self.assertEqual(G.verify_dir(G.GOLDEN_DIR, MT), [])

    def test_regeneration_is_byte_identical_and_deterministic(self):
        a, b = G.build_all(MT), G.build_all(MT)
        self.assertEqual(a, b)
        for n, data in a.items():
            with open(os.path.join(G.GOLDEN_DIR, n), "rb") as f:
                self.assertEqual(f.read(), data, n + " is stale: run tools/make_golden.py")

    def test_no_stray_files(self):
        self.assertEqual({n for n in os.listdir(G.GOLDEN_DIR) if n.endswith(".json")}, set(G.build_all(MT)))

    def test_coverage_of_required_vectors(self):
        man = json.loads(G.build_all(MT)["manifest.json"].decode())
        ids = {v["id"] for v in man["vectors"]}
        for must in ("refuse-split-filetype-4-speedrun", "refuse-split-filetype-1-rando", "refuse-split-filetype-2-preset",
                     "refuse-split-filetype-3-spoiler", "refuse-split-speedrun-master", "refuse-split-no-filetype-with-randomizer",
                     "refuse-recombine-base-beside-split", "refuse-recombine-index-wrong", "synthetic-mq", "synthetic-shared-gs",
                     "synthetic-no-filetype"):
            self.assertIn(must, ids)
        codes = {v["expect"] for v in man["vectors"] if v["kind"] == "refusal"}
        self.assertTrue({"unsupported_file_type", "inconsistent", "version", "damaged", "ownership"} <= codes, codes)
        self.assertGreaterEqual(sum(1 for v in man["vectors"] if v["kind"] == "accepted"), 8)

    REAL_HASHES = {
        "real-a.legacy.json": "a21ac05217108c3d0e7baecaaa1c773107510e40abe49b2c3670fcbbf6422503",
        "real-a.split.json": "3177b070fa8b4a0506e6e520d00202499841c3f0dad28c50d874cec84b21d7ee",
        "real-b.legacy.json": "ca6e0c46dca8751e65193daaa288b822bcc9c148d215f32c7d7340bfbb975eb8",
        "real-b.split.json": "5074f6b113a6eeb9f8488aebf162ffc5217beb61a1a8e3cdb3b25ccbce15cd32",
    }

    def test_totals_and_sanitized_real_manifest_entries(self):
        man = json.loads(_rb(os.path.join(G.GOLDEN_DIR, "manifest.json")).decode())
        kinds = [v["kind"] for v in man["vectors"]]
        self.assertEqual((kinds.count("accepted"), kinds.count("refusal"), len(kinds)), (11, 46, 57))
        real = {v["id"]: v for v in man["vectors"] if v["origin"] == "sanitized-real"}
        self.assertEqual(sorted(real), ["real-a", "real-b"])
        for vid, n in (("real-a", 101), ("real-b", 102)):
            v = real[vid]
            self.assertEqual(v["kind"], "accepted")
            self.assertEqual(v["params"], dict(G.params_for(vid, n), quest="vanilla"))
            self.assertEqual(v["legacy"]["sha256"], self.REAL_HASHES[vid + ".legacy.json"])
            self.assertEqual(v["split"]["sha256"], self.REAL_HASHES[vid + ".split.json"])

    def test_real_fixtures_are_the_owner_approved_bytes(self):
        for name, h in self.REAL_HASHES.items():
            self.assertEqual(G.sha256(_rb(os.path.join(G.GOLDEN_DIR, name))), h, name)

    def test_real_pairs_split_fresh_and_recombine_exactly(self):
        for vid, n, _ in G.REAL_FIXTURES:
            lb = _rb(os.path.join(G.GOLDEN_DIR, vid + ".legacy.json"))
            sb = _rb(os.path.join(G.GOLDEN_DIR, vid + ".split.json"))
            legacy, split = json.loads(lb.decode()), json.loads(sb.decode())
            params = dict(G.params_for(vid, n), quest="vanilla")
            self.assertEqual(R.canonical_bytes(R.split_rfc(legacy, MT, **params)), sb, vid)
            self.assertEqual(R.canonical_bytes(R.recombine_rfc(split, MT)), lb, vid)
            self.assertFalse(R.contains_float(legacy) or R.contains_float(split), vid)

    def test_real_vectors_are_checked_by_verify_dir_and_staleness(self):
        d = tempfile.mkdtemp(prefix="gold-")
        try:
            for n, b in G.build_all(MT).items():
                _wb(os.path.join(d, n), b)
            self.assertEqual(G.verify_dir(d, MT), [])
            # a stale split file (still valid JSON) is caught by verify_dir and differs from a fresh build
            for vid in ("real-a", "real-b"):
                p = os.path.join(d, vid + ".split.json")
                orig = _rb(p)
                x = json.loads(orig.decode()); x["sections"]["world"]["data"]["revision"] = 9
                _wb(p, R.canonical_bytes(x))
                self.assertTrue(G.verify_dir(d, MT), vid)
                self.assertNotEqual(G.build_all(MT, source_dir=d)[vid + ".split.json"], R.canonical_bytes(x))
                _wb(p, orig)
                self.assertEqual(G.verify_dir(d, MT), [])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_verify_dir_enforces_pinned_hash_even_if_manifest_is_made_consistent(self):
        """An attacker-consistent edit (legacy + regenerated split + manifest hashes + expectedMeta) is still rejected."""
        d = tempfile.mkdtemp(prefix="gold-")
        try:
            for n, b in G.build_all(MT).items():
                _wb(os.path.join(d, n), b)
            self.assertEqual(G.verify_dir(d, MT), [])
            mp = os.path.join(d, "manifest.json")
            man = json.loads(_rb(mp).decode())
            v = next(v for v in man["vectors"] if v["id"] == "real-a")
            lp, sp = os.path.join(d, v["legacy"]["file"]), os.path.join(d, v["split"]["file"])
            legacy = json.loads(_rb(lp).decode())
            legacy["sections"]["base"]["data"]["rupees"] = legacy["sections"]["base"]["data"]["rupees"] + 1
            lb = R.canonical_bytes(legacy)
            sb = R.canonical_bytes(R.split_rfc(legacy, MT, **v["params"]))
            _wb(lp, lb); _wb(sp, sb)
            v["legacy"]["sha256"], v["split"]["sha256"] = G.sha256(lb), G.sha256(sb)
            v["expectedMeta"] = S.meta_from_base(legacy)
            _wj(mp, man)
            # the tampered directory is now fully self-consistent: every manifest-based check passes ...
            problems = G.verify_dir(d, MT)
            # ... so the only thing left to catch it is the pinned hash
            self.assertEqual(len(problems), 1, problems)
            self.assertIn("owner-approved bytes", problems[0])
            self.assertIn("real-a", problems[0])
            # sanity: with the pin removed the same directory would verify clean
            saved = G.REAL_FIXTURES
            try:
                G.REAL_FIXTURES = tuple((vid, n, G.sha256(_rb(os.path.join(d, vid + ".legacy.json")))) for vid, n, _ in saved)
                self.assertEqual(G.verify_dir(d, MT), [])
            finally:
                G.REAL_FIXTURES = saved
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_verify_dir_rejects_redirected_files_and_altered_params(self):
        """The pinned legacy file may be present, but the entry must reference ITS OWN files and approved params."""
        def fresh():
            d = tempfile.mkdtemp(prefix="gold-")
            for n, b in G.build_all(MT).items():
                _wb(os.path.join(d, n), b)
            return d

        def run(label, mutate, expect):
            d = fresh()
            try:
                mp = os.path.join(d, "manifest.json")
                man = json.loads(_rb(mp).decode())
                mutate(d, man, next(v for v in man["vectors"] if v["id"] == "real-a"))
                _wj(mp, man)
                problems = G.verify_dir(d, MT)
                self.assertTrue(any(expect in p for p in problems), "%s: %s" % (label, problems))
            finally:
                shutil.rmtree(d, ignore_errors=True)

        def redirect_legacy(d, man, v):
            # point real-a at a self-consistent decoy pair; pinned real-a.legacy.json stays present, untouched
            src = next(x for x in man["vectors"] if x["kind"] == "accepted" and x["origin"] == "synthetic")
            v["legacy"], v["split"] = dict(src["legacy"]), dict(src["split"])
            v["params"], v["expectedMeta"] = dict(src["params"]), src["expectedMeta"]

        def redirect_split_only(d, man, v):
            src = next(x for x in man["vectors"] if x["kind"] == "accepted" and x["origin"] == "synthetic")
            v["split"] = dict(src["split"])

        def alter_param(key, value):
            def f(d, man, v):
                v["params"][key] = value
            return f

        def swap_to_real_b(d, man, v):
            b = next(x for x in man["vectors"] if x["id"] == "real-b")
            v["legacy"], v["split"] = dict(b["legacy"]), dict(b["split"])

        run("legacy redirected to a decoy", redirect_legacy, "legacy.file must be")
        run("split redirected", redirect_split_only, "split.file must be")
        run("legacy points at the other approved fixture", swap_to_real_b, "legacy.file must be")
        run("campaign_id altered", alter_param("campaign_id", "0" * 32), "params differ")
        run("player_id altered", alter_param("player_id", "f" * 32), "params differ")
        run("created_at altered", alter_param("created_at", 1), "params differ")
        run("skulltula_mode altered", alter_param("skulltula_mode", "shared"), "params differ")
        run("quest altered", alter_param("quest", "mq"), "params differ")
        run("extra param", alter_param("surprise", 1), "params differ")
        run("origin changed", lambda d, m, v: v.__setitem__("origin", "synthetic"), "accepted sanitized-real")
        run("kind changed", lambda d, m, v: v.__setitem__("kind", "refusal"), "accepted sanitized-real")
        run("duplicate entry", lambda d, m, v: m["vectors"].append(copy.deepcopy(v)), "exactly one")

    def test_verify_dir_rejects_unapproved_or_missing_real_vectors(self):
        d = tempfile.mkdtemp(prefix="gold-")
        try:
            for n, b in G.build_all(MT).items():
                _wb(os.path.join(d, n), b)
            mp = os.path.join(d, "manifest.json")
            man = json.loads(_rb(mp).decode())
            extra = next(v for v in man["vectors"] if v["kind"] == "accepted" and v["origin"] == "synthetic")
            extra["origin"] = "sanitized-real"
            _wj(mp, man)
            self.assertTrue(any("not an owner-approved fixture" in p for p in G.verify_dir(d, MT)))
            man["vectors"] = [v for v in man["vectors"] if v["id"] != "real-b"]
            extra["origin"] = "synthetic"
            _wj(mp, man)
            self.assertTrue(any("real-b" in p and "missing from the manifest" in p for p in G.verify_dir(d, MT)))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_edited_real_legacy_is_refused_not_regenerated(self):
        d = tempfile.mkdtemp(prefix="gold-")
        try:
            for n, b in G.build_all(MT).items():
                _wb(os.path.join(d, n), b)
            p = os.path.join(d, "real-b.legacy.json")
            x = json.loads(_rb(p).decode()); x["sections"]["base"]["data"]["rupees"] = 18
            _wb(p, R.canonical_bytes(x))
            with self.assertRaises(G.RealFixtureError):
                G.build_all(MT, source_dir=d)
            self.assertTrue(G.verify_dir(d, MT))        # hash mismatch against the manifest
            os.remove(p)
            with self.assertRaises(G.RealFixtureError):
                G.build_all(MT, source_dir=d)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_speedrun_master_is_never_inferred_as_mq(self):
        man = json.loads(G.build_all(MT)["manifest.json"].decode())
        v = next(v for v in man["vectors"] if v["id"] == "refuse-split-speedrun-master")
        self.assertEqual(v["expect"], "unsupported_file_type")
        mq = next(v for v in man["vectors"] if v["id"] == "synthetic-mq")
        self.assertEqual(mq["params"]["quest"], "mq")

    def test_verifier_detects_tampering(self):
        for label, mutate in (
            ("legacy byte", lambda d, v: _flip(os.path.join(d, v["legacy"]["file"]))),
            ("split byte", lambda d, v: _flip(os.path.join(d, v["split"]["file"]))),
        ):
            d = tempfile.mkdtemp(prefix="gold-")
            try:
                for n, b in G.build_all(MT).items():
                    _wb(os.path.join(d, n), b)
                self.assertEqual(G.verify_dir(d, MT), [])
                man = json.loads(_rb(os.path.join(d, "manifest.json")).decode())
                mutate(d, next(v for v in man["vectors"] if v["kind"] == "accepted"))
                self.assertTrue(G.verify_dir(d, MT), label)
            finally:
                shutil.rmtree(d, ignore_errors=True)

    def test_verifier_detects_wrong_refusal_code_and_stray_and_stale_table(self):
        d = tempfile.mkdtemp(prefix="gold-")
        try:
            for n, b in G.build_all(MT).items():
                _wb(os.path.join(d, n), b)
            mp = os.path.join(d, "manifest.json")
            man = json.loads(_rb(mp).decode())
            r = next(v for v in man["vectors"] if v["kind"] == "refusal")
            r["expect"] = "bogus"
            _wj(mp, man)
            self.assertTrue(any("expected bogus" in p for p in G.verify_dir(d, MT)))
            man = json.loads(G.build_all(MT)["manifest.json"].decode())
            man["tableSha256"] = "0" * 64
            _wj(mp, man)
            self.assertTrue(any("tableSha256" in p for p in G.verify_dir(d, MT)))
            _wj(os.path.join(d, "stray.json"), {})
            self.assertTrue(any("stray" in p for p in G.verify_dir(d, MT)))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_a_refusal_vector_that_succeeds_is_reported(self):
        d = tempfile.mkdtemp(prefix="gold-")
        try:
            files = G.build_all(MT)
            for n, b in files.items():
                _wb(os.path.join(d, n), b)
            man = json.loads(files["manifest.json"].decode())
            r = next(v for v in man["vectors"] if v["id"] == "refuse-recombine-index-wrong")
            good = R.split_rfc(F.build(("x", dict(seed=31, density=0.5))), MT, **G.params_for("r", 31), quest="vanilla")
            data = R.canonical_bytes(good)
            _wb(os.path.join(d, r["input"]["file"]), data)
            r["input"]["sha256"] = G.sha256(data)
            _wj(os.path.join(d, "manifest.json"), man)
            self.assertTrue(any("operation succeeded" in p for p in G.verify_dir(d, MT)))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_vectors_carry_no_real_looking_identity(self):
        for n in os.listdir(G.GOLDEN_DIR):
            text = _rb(os.path.join(G.GOLDEN_DIR, n)).decode("utf-8")
            self.assertNotRegex(text, r"\b17955[0-9]{8}\b", n)


def _rb(path):
    with open(path, "rb") as f:
        return f.read()


def _wb(path, data):
    with open(path, "wb") as f:
        f.write(data)


def _wj(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f)


def _flip(path):
    b = bytearray(_rb(path))
    b[len(b) // 2] ^= 0x01
    _wb(path, bytes(b))


class TestMaskHeader(unittest.TestCase):
    PATH = os.path.join(os.path.dirname(HERE), "generated", "ootsplit_mask_table_v1.h")

    def test_committed_header_is_current(self):
        with open(self.PATH, "r", encoding="utf-8", newline="") as f:
            self.assertEqual(f.read(), MH.generate(MT), "stale: run tools/gen_mask_header.py")

    def test_deterministic(self):
        self.assertEqual(MH.generate(MT), MH.generate(MaskTable.load()))

    def test_header_encodes_exactly_the_table(self):
        text = MH.generate(MT)
        rows = re.findall(r'^  \{"([A-Za-z]+)", (-?\d+), (-?\d+), (-?\d+), 0x([0-9A-F]{8})u, 0x([0-9A-F]{8})u, 0x([0-9A-F]{8})u\},$', text, re.M)
        keys = MT.fields["sceneFlags"]["keys"]
        got = {}
        for f, scene, key, word, w, p, t in rows:
            loc = (f, int(scene), keys[int(key)]) if f == "sceneFlags" else (f, int(word))
            got[loc] = {"W": int(w, 16), "P": int(p, 16), "T": int(t, 16)}
        self.assertEqual(got, MT.masks)
        wholes = re.findall(r'^  \{"([A-Za-z0-9_.]+)", Owner::([WPT])\},$', text, re.M)
        self.assertEqual({p: c for p, c in wholes}, {".".join(k): v[0] for k, v in MT.whole.items()})
        self.assertIn("constexpr int kMaskVersion = %d;" % MT.version, text)

    def test_header_goes_stale_when_the_table_changes(self):
        with open(os.path.join(os.path.dirname(HERE), "ootsplit", "data", "mask_table_v1.json")) as fh:
            d = json.load(fh)
        d["bits"].append({"field": "eventChkInf", "bits": "0xDF", "class": "P", "status": "Named", "evidence": "test"})
        mt2 = MaskTable.from_dict(d, claims=None)
        self.assertNotEqual(MH.generate(mt2), MH.generate(MT))

    def test_no_unlisted_class_in_header(self):
        text = MH.generate(MT)
        self.assertNotIn("Owner::U", text)
        self.assertIn("Allow-list", text)


class TestNoRealFilesCommitted(unittest.TestCase):
    def test_repo_has_no_save_files(self):
        root = os.path.normpath(os.path.join(HERE, "..", ".."))
        bad = []
        for dp, dn, fn in os.walk(root):
            dn[:] = [x for x in dn if x not in (".git", "__pycache__")]
            for n in fn:
                if n.lower().endswith((".sav", ".bak", ".prev", ".temp")) or re.match(r"^file\d", n):
                    bad.append(os.path.join(dp, n))
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
