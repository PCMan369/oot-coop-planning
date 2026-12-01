"""Unit tests (stdlib unittest). Run: python3 -m unittest discover -s tools/tests -v

Synthetic fixtures only; these tests prove the validator logic and that its checks
CAN fail. They are not real-save evidence.
"""
import copy
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ootsplit import fixtures as F            # noqa: E402
from ootsplit import splitlib as S            # noqa: E402
from ootsplit import validator as V           # noqa: E402
from ootsplit.masks import MaskTable, MaskError, check_table   # noqa: E402

MT = MaskTable.load()
PA, PB = F.default_params("A"), F.default_params("B")


def base_dict():
    with open(os.path.join(os.path.dirname(__file__), "..", "ootsplit", "data", "mask_table_v1.json")) as f:
        return json.load(f)


class TestSyntheticProperties(unittest.TestCase):
    def test_all_properties_pass_on_synthetic(self):
        res = V.run_synthetic(MT)
        for prop, lst in res.items():
            self.assertTrue(lst, prop)
            for subj, st, det in lst:
                self.assertEqual(st, V.PASS, "%s %s: %s" % (prop, subj, det))

    def test_golden_decision_checks(self):
        for name, (st, det) in V.extra_checks(MT):
            self.assertEqual(st, V.PASS, name)


class TestP1CanFail(unittest.TestCase):
    def test_overlapping_classes_rejected(self):
        d = base_dict()
        d["bits"].append({"field": "eventChkInf", "bits": "0x05", "class": "P", "status": "Named", "evidence": "x"})
        with self.assertRaises(MaskError):
            MaskTable.from_dict(d)
        self.assertTrue(check_table(MaskTable.from_dict(d, strict=False)))

    def test_provisional_w_rejected(self):
        d = base_dict()
        d["bits"].append({"field": "eventChkInf", "bits": "0x10", "class": "W", "status": "Provisional", "evidence": "x"})
        with self.assertRaises(MaskError):
            MaskTable.from_dict(d)

    def test_missing_evidence_and_bad_bits_rejected(self):
        d = base_dict()
        d["bits"].append({"field": "eventChkInf", "bits": "0x10", "class": "P", "status": "Named", "evidence": ""})
        with self.assertRaises(MaskError):
            MaskTable.from_dict(d)
        d = base_dict()
        d["bits"].append({"field": "eventChkInf", "bits": "0x400", "class": "P", "status": "Named", "evidence": "x"})
        with self.assertRaises(MaskError):
            MaskTable.from_dict(d)

    def test_mask_corruption_detected(self):
        mt = MaskTable.load()
        mt.masks[("eventChkInf", 0)]["P"] |= mt.masks[("eventChkInf", 0)]["W"]
        self.assertTrue(check_table(mt))


class TestClaimList(unittest.TestCase):
    def _claims(self, **entry):
        e = {"id": "t", "category": "A", "class": "P", "active": True, "status": "Approved",
             "evidence": "synthetic test entry", "storage": [{"kind": "scene", "scene": 10, "key": "chest", "bits": "4"}]}
        e.update(entry)
        return {"entries": [e]}

    def load(self, claims, strict=True):
        with open(os.path.join(os.path.dirname(__file__), "..", "ootsplit", "data", "mask_table_v1.json")) as f:
            return MaskTable.from_dict(json.load(f), claims=claims, strict=strict)

    def test_missing_claim_list_never_defaults_to_w(self):
        mt = self.load(None)
        for s in range(124):
            for k in ("chest", "collect"):
                self.assertEqual(mt.class_masks(("sceneFlags", s, k)), (0, 0, 0))

    def test_shipped_claim_list_has_no_scene_entries(self):
        mt = MaskTable.load()
        self.assertEqual(mt.claim_scene_entries, [])

    def test_active_scene_claim_routes_by_category(self):
        a = self.load(self._claims())                                   # A -> P
        b = self.load(self._claims(category="B", **{"class": "W"}))      # B -> W
        self.assertEqual(a.class_masks(("sceneFlags", 10, "chest")), (0, 0x10, 0))
        self.assertEqual(b.class_masks(("sceneFlags", 10, "chest")), (0x10, 0, 0))
        for mt, want in ((a, "P"), (b, "W")):       # and it round-trips
            c = F.make_container(seed=9, density=0.5)
            s = S.Split(c, mt, **PA)
            self.assertEqual(S.canon(S.Recombine(s, mt)), S.canon(c))
            tree = s["sections"]["world" if want == "W" else "player"]["data"]["data"]
            self.assertIsNotNone(tree["sceneFlags"][10]["chest"])

    def test_unsafe_claims_rejected(self):
        for bad in (dict(mechanismCoupled=True), dict(category="U"), dict(category="C"),
                    dict(status="Provisional"), {"class": "W"}):
            with self.assertRaises(MaskError, msg=str(bad)):
                self.load(self._claims(**bad))

    def test_inactive_entry_changes_nothing(self):
        mt = self.load(self._claims(active=False))
        self.assertEqual(mt.class_masks(("sceneFlags", 10, "chest")), (0, 0, 0))

    def test_flag_claim_must_match_mask(self):
        claims = {"entries": [{"id": "x", "category": "B", "class": "W", "active": True, "status": "Approved",
                               "evidence": "e", "storage": [{"kind": "flag", "field": "eventChkInf", "bits": "0x50"}]}]}
        with self.assertRaises(MaskError):          # 0x50 is P in the mask table
            self.load(claims)


class TestSplitBehavior(unittest.TestCase):
    def setUp(self):
        self.c = F.make_container(seed=21, density=0.5)

    def test_u_by_default_for_unknown_keys_and_bits(self):
        s = S.Split(self.c, MT, **PA)
        U = s["sections"]["player"]["data"]["local"]["unresolved"]
        base = self.c["sections"]["base"]["data"]
        for k in ("randomizerInf", "cutsceneIndex", "ship", "unknownFutureField"):
            self.assertEqual(S.canon(U[k]), S.canon(base[k]))
        W = s["sections"]["world"]["data"]["data"]
        self.assertNotIn("randomizerInf", W)
        # an unlisted eventChkInf word (index 7) lives wholly in U
        self.assertEqual(U["eventChkInf"][7], base["eventChkInf"][7])
        self.assertIsNone(W["eventChkInf"][7])

    def test_water_and_forest_swch(self):
        c = copy.deepcopy(self.c)
        sc = c["sections"]["base"]["data"]["sceneFlags"]
        sc[5]["swch"] = 0xFFFFFFFF
        sc[3]["swch"] = 0xFFFFFFFF
        s = S.Split(c, MT, **PA)
        W = s["sections"]["world"]["data"]["data"]["sceneFlags"]
        T = s["sections"]["player"]["data"]["local"]["transient"]["sceneFlags"]
        U = s["sections"]["player"]["data"]["local"]["unresolved"]["sceneFlags"]
        self.assertEqual(W[5]["swch"], 0x70000000)
        self.assertEqual(T[3]["swch"], 0x08000000)
        self.assertEqual(U[5]["swch"], 0xFFFFFFFF & ~0x70000000)
        self.assertEqual(U[3]["swch"], 0xFFFFFFFF & ~0x08000000)
        self.assertNotIn("swch", W[3])

    def test_personal_never_in_world(self):
        s = S.Split(self.c, MT, **PA)
        W = s["sections"]["world"]["data"]["data"]
        for k in ("rupees", "inventory", "health", "healthCapacity", "gsFlags", "deaths", "playerName"):
            self.assertNotIn(k, W)
        self.assertNotIn("questItems", json.dumps(W))

    def test_gold_skulltula_modes(self):
        ind = S.Split(self.c, MT, **PA)
        self.assertEqual(ind["sections"]["world"]["data"]["campaign"]["skulltulaMode"], "individual")
        self.assertEqual(ind["sections"]["world"]["data"]["gsConsumed"], [])
        sh = S.Split(self.c, MT, **F.default_params("A", mode="shared"))
        gs = self.c["sections"]["base"]["data"]["gsFlags"]
        self.assertEqual(sh["sections"]["world"]["data"]["gsConsumed"], gs)         # D-029 seed
        self.assertEqual(sh["sections"]["player"]["data"]["data"]["gsFlags"], gs)    # founder keeps personal set
        self.assertEqual(S.effective_gs_flags(sh, MT), gs)
        self.assertEqual(S.Recombine(sh, MT)["sections"]["base"]["data"]["gsFlags"], gs)

    def test_quest_derived_from_is_master_quest(self):
        c = copy.deepcopy(self.c)
        kw = {k: v for k, v in PA.items() if k != "quest"}
        self.assertEqual(S.Split(c, MT, **kw)["sections"]["world"]["data"]["campaign"]["quest"], "vanilla")
        c["sections"]["base"]["data"]["isMasterQuest"] = True
        s = S.Split(c, MT, **kw)
        self.assertEqual(s["sections"]["world"]["data"]["campaign"]["quest"], "mq")
        self.assertEqual(S.canon(S.Recombine(s, MT)), S.canon(c))

    def test_refusals(self):
        s = S.Split(self.c, MT, **PA)
        with self.assertRaises(S.SplitError):
            S.Split(s, MT, **PA)                                  # already split
        rando = copy.deepcopy(self.c)
        rando["fileType"] = 1
        with self.assertRaises(S.UnsupportedFileTypeError):
            S.Split(rando, MT, **PA)                              # D-021
        dam = copy.deepcopy(s)
        del dam["sections"]["world"]
        with self.assertRaises(S.DamagedError):
            S.Recombine(dam, MT)
        with self.assertRaises(S.SplitError):
            S.Recombine(self.c, MT)                               # legacy, not split

    def test_inputs_not_mutated(self):
        snap = S.canon(self.c)
        s = S.Split(self.c, MT, **PA)
        self.assertEqual(S.canon(self.c), snap)
        s["sections"]["sohStats"]["data"]["z"] = 999
        s["sections"]["player"]["data"]["local"]["unresolved"]["randomizerInf"][0] = -1
        self.assertEqual(S.canon(self.c), snap)

    def test_tampered_components_rejected_by_recombine(self):
        s = S.Split(self.c, MT, **PA)
        for mutate in (
            lambda x: x["sections"]["world"]["data"]["data"].__setitem__("rupees", 5),
            lambda x: x["sections"]["world"]["data"]["data"]["eventChkInf"].__setitem__(0, 0xFFFF),
            lambda x: x["sections"]["player"]["data"]["data"]["eventChkInf"].__setitem__(1, 0x0001),
            lambda x: x["sections"]["player"]["data"]["local"]["unresolved"]["eventChkInf"].__setitem__(0, 0xFFFF),
        ):
            t = copy.deepcopy(s)
            mutate(t)
            with self.assertRaises(S.OwnershipError):
                S.Recombine(t, MT)

    def test_replace_world_rules(self):
        a, b = F.pair_for_replace()
        sa, sb = S.Split(a, MT, **PA), S.Split(b, MT, **PB)
        q = copy.deepcopy(sb)
        q["sections"]["world"]["data"]["campaign"]["quest"] = "mq"
        with self.assertRaises(S.SplitError):
            S.ReplaceWorld(sa, q, MT, join=True)                  # quest must match
        same = copy.deepcopy(sa)                                   # same campaign: higher revision applies, lower is a no-op
        same["sections"]["world"]["data"]["revision"] = 3
        up = S.ReplaceWorld(sa, same, MT)
        self.assertEqual(up["sections"]["world"]["data"]["revision"], 3)
        down = S.ReplaceWorld(up, sa, MT)
        self.assertEqual(S.canon(down), S.canon(up))


class TestMutants(unittest.TestCase):
    """A deliberately broken splitter must be caught (the properties can fail)."""

    def run_with(self, broken):
        orig = S.split_data
        S.split_data = broken
        try:
            return V.run_synthetic(MT)
        finally:
            S.split_data = orig

    def test_dropping_unresolved_data_fails_p2_p4(self):
        def broken(data, mt):
            W, P, T, U = orig(data, mt)
            U.pop("randomizerInf", None)
            return W, P, T, U
        orig = S.split_data
        res = self.run_with(broken)
        self.assertTrue(any(st == V.FAIL for _, st, _ in res["P2"]))
        self.assertTrue(any(st == V.FAIL for _, st, _ in res["P4"]))

    def test_leaking_personal_data_into_world_fails(self):
        def broken(data, mt):
            W, P, T, U = orig(data, mt)
            W["rupees"] = P.pop("rupees", 0)
            return W, P, T, U
        orig = S.split_data
        res = self.run_with(broken)
        self.assertTrue(any(st == V.FAIL for _, st, _ in res["P4"]))
        self.assertTrue(any(st == V.FAIL for _, st, _ in res["P2"]))


class TestFileTypeGate(unittest.TestCase):
    """Pinned source (ad4168a): top-level int fileType; 0 vanilla, 1 rando, 2 preset, 3 spoiler, 4 speedrun."""

    def setUp(self):
        self.c = F.make_container(seed=61)

    def _with(self, **top):
        c = copy.deepcopy(self.c)
        c.update(top)
        return c

    def test_only_vanilla_filetype_is_split(self):
        for ft in (1, 2, 3, 4, 5, -1, 99):
            c = self._with(fileType=ft)
            self.assertIsNotNone(S.unsupported_reason(c), ft)
            with self.assertRaises(S.UnsupportedFileTypeError):
                S.Split(c, MT, **PA)
        for bad in ("vanilla", "0", True, False, 0.0, None, [0]):
            with self.assertRaises(S.UnsupportedFileTypeError, msg=repr(bad)):
                S.Split(self._with(fileType=bad), MT, **PA)
        s = S.Split(self._with(fileType=0), MT, **PA)
        self.assertEqual(S.canon(S.Recombine(s, MT)), S.canon(self._with(fileType=0)))

    def test_speedrun_never_inferred_from_is_master_quest(self):
        for mq in (False, True):
            c = self._with(fileType=4)
            c["sections"]["base"]["data"]["isMasterQuest"] = mq
            with self.assertRaises(S.UnsupportedFileTypeError):
                S.Split(c, MT, **PA)
            with self.assertRaises(S.UnsupportedFileTypeError):
                S.derive_quest(c)
            with self.assertRaises(S.UnsupportedFileTypeError):      # even with an explicit quest override
                S.Split(c, MT, **dict(PA, quest="mq"))

    def test_missing_filetype_is_vanilla_unless_ambiguous(self):
        c = copy.deepcopy(self.c)
        del c["fileType"]
        self.assertIsNone(S.unsupported_reason(c))
        self.assertEqual(S.canon(S.Recombine(S.Split(c, MT, **PA), MT)), S.canon(c))
        c["sections"]["randomizer"] = {"version": 1, "data": {}}
        with self.assertRaises(S.UnsupportedFileTypeError):          # pinned loader infers rando-ness here
            S.Split(c, MT, **PA)

    def test_stray_randomizer_section_on_vanilla_filetype_is_preserved(self):
        c = self._with(fileType=0)
        c["sections"]["randomizer"] = {"version": 1, "data": {"keep": [1, 2]}}
        s = S.Split(c, MT, **PA)
        self.assertEqual(S.exact(s["sections"]["randomizer"]), S.exact(c["sections"]["randomizer"]))
        self.assertEqual(S.canon(S.Recombine(s, MT)), S.canon(c))

    def test_runner_refuses_speedrun_and_rando_files(self):
        sp = F.make_container(seed=62)
        sp["fileType"] = 4
        sp["sections"]["base"]["data"]["isMasterQuest"] = True
        ra = F.make_container(seed=63)
        ra["fileType"] = 1
        van = F.make_container(seed=64)
        spy = []
        orig = S.Split

        def watch(container, mt, **kw):
            try:
                out = orig(container, mt, **kw)
                spy.append((container["fileType"], "split"))
                return out
            except S.UnsupportedFileTypeError:
                spy.append((container["fileType"], "refused"))
                raise
        with tempfile.TemporaryDirectory() as d:
            paths = []
            for n, c in (("speedrun.sav", sp), ("rando.sav", ra), ("van.sav", van)):
                p = os.path.join(d, n)
                with open(p, "w") as f:
                    json.dump(c, f)
                paths.append(p)
            S.Split = watch
            try:
                res, unchanged = V.run_real(MT, paths)
            finally:
                S.Split = orig
        self.assertTrue(unchanged)
        self.assertNotIn((4, "split"), spy)
        self.assertNotIn((1, "split"), spy)
        for prop in ("P2", "P3", "P4", "P6", "P7", "P9"):
            rows = {n: (st, det) for n, st, det in res[prop]}
            for n in ("speedrun.sav", "rando.sav"):
                self.assertEqual(rows[n][0], V.NOT_RUN, (prop, n, rows[n]))
                self.assertIn("refusal verified", rows[n][1])
            self.assertEqual(rows["van.sav"][0], V.PASS)
        # unsupported files never reach the replace/crash/version checks or the P5 pairing
        for prop in ("P8", "P10"):
            self.assertEqual([n for n, _, _ in res[prop]], ["van.sav"])
        self.assertEqual(res["P5"][0][1], V.NOT_RUN)                 # only one supported save: needs two
        self.assertIn("two real saves", res["P5"][0][2])

    def test_runner_fails_if_an_unsupported_file_would_be_split(self):
        sp = F.make_container(seed=65)
        sp["fileType"] = 4
        orig = S.Split
        S.Split = lambda c, mt, **kw: {"fake": "split succeeded"}
        try:
            with tempfile.TemporaryDirectory() as d:
                p = os.path.join(d, "speedrun.sav")
                with open(p, "w") as f:
                    json.dump(sp, f)
                res, _ = V.run_real(MT, [p])
        finally:
            S.Split = orig
        self.assertTrue(all(st == V.FAIL for _, st, _ in res["P2"]))


class TestRunRealQuestDetection(unittest.TestCase):
    """Regression: the real-save runner must not pass an explicit quest to Split()."""

    def _write(self, d, name, c):
        p = os.path.join(d, name)
        with open(p, "w") as f:
            json.dump(c, f)
        return p

    def test_runner_omits_quest_and_detects_mq(self):
        self.assertNotIn("quest", F.real_params("A"))
        seen = []
        orig = S.Split

        def spy(container, mt, **kw):
            out = orig(container, mt, **kw)
            q = out["sections"]["world"]["data"]["campaign"]["quest"]
            seen.append(("quest" in kw, q, q == S.derive_quest(container)))
            return out
        mq = F.make_container(seed=41)
        mq["sections"]["base"]["data"]["isMasterQuest"] = True
        van = F.make_container(seed=42)
        van["sections"]["base"]["data"]["isMasterQuest"] = False
        with tempfile.TemporaryDirectory() as d:
            paths = [self._write(d, "mq.sav", mq), self._write(d, "van.sav", van)]
            S.Split = spy
            try:
                res, unchanged = V.run_real(MT, paths)
            finally:
                S.Split = orig
        self.assertTrue(unchanged)
        self.assertTrue(seen)
        # every Split used the quest the container's own isMasterQuest implies (old bug: always "vanilla")
        self.assertTrue(all(ok for _, _, ok in seen), seen)
        # the runner's own Split calls pass no quest; only P3's replay of params_of() (already derived) does
        fresh = [q for explicit, q, _ in seen if not explicit]
        self.assertIn("mq", fresh)
        self.assertIn("vanilla", fresh)
        for prop in ("P2", "P3", "P4", "P6", "P7", "P8", "P9", "P10"):
            for _, st, det in res[prop]:
                self.assertEqual(st, V.PASS, "%s %s" % (prop, det))
        # mixed quests: the refusal is verified, replace is reported NOT RUN (never a silent pass or a crash)
        self.assertEqual([st for _, st, _ in res["P5"]], [V.NOT_RUN, V.NOT_RUN])
        self.assertTrue(all("refusal verified" in det for _, _, det in res["P5"]))

    def _mixed_pair(self):
        mq = F.make_container(seed=51)
        mq["sections"]["base"]["data"]["isMasterQuest"] = True
        van = F.make_container(seed=52)
        van["sections"]["base"]["data"]["isMasterQuest"] = False
        return mq, van

    def test_failed_split_is_not_a_verified_quest_mismatch(self):
        mq, van = self._mixed_pair()
        orig = S.Split
        for failing in (0, 1):          # fail the first, then the second Split()
            calls = []

            def flaky(container, mt, **kw):
                calls.append(1)
                if len(calls) == failing + 1:
                    raise S.SplitError("simulated split failure")
                return orig(container, mt, **kw)
            S.Split = flaky
            try:
                st, det = V.p5_quest_mismatch(MT, mq, van, F.real_params("A"), F.real_params("B"), "mq", "vanilla")
            finally:
                S.Split = orig
            self.assertEqual(st, V.FAIL, det)
            self.assertNotIn("refusal verified", det)
            self.assertIn("simulated split failure", det)

    def test_only_quest_mismatch_counts_as_refusal(self):
        mq, van = self._mixed_pair()
        pa, pb = F.real_params("A"), F.real_params("B")
        self.assertEqual(V.p5_quest_mismatch(MT, mq, van, pa, pb, "mq", "vanilla")[0], V.NOT_RUN)   # real refusal
        orig = S.ReplaceWorld
        try:
            for exc in (S.SplitError("other split error"), S.JoinRequired("x"), S.OwnershipError("x"), RuntimeError("x")):
                def boom(*a, _e=exc, **k):
                    raise _e
                S.ReplaceWorld = boom
                st, det = V.p5_quest_mismatch(MT, mq, van, pa, pb, "mq", "vanilla")
                self.assertEqual(st, V.FAIL, det)
                self.assertNotIn("refusal verified", det)
            S.ReplaceWorld = lambda *a, **k: {}          # no refusal at all
            self.assertEqual(V.p5_quest_mismatch(MT, mq, van, pa, pb, "mq", "vanilla")[0], V.FAIL)
        finally:
            S.ReplaceWorld = orig

    def test_runner_reports_failed_split_as_fail(self):
        mq, van = self._mixed_pair()
        orig, state = S.Split, {"armed": False}

        def flaky(container, mt, **kw):
            if state["armed"]:
                raise S.SplitError("simulated split failure")
            return orig(container, mt, **kw)
        with tempfile.TemporaryDirectory() as d:
            paths = [self._write(d, "mq.sav", mq), self._write(d, "van.sav", van)]
            # arm only after the earlier per-file checks: patch the P5 helper's view via a wrapper
            real_p5 = V.p5_quest_mismatch

            def armed(*a, **k):
                S.Split = flaky
                state["armed"] = True
                try:
                    return real_p5(*a, **k)
                finally:
                    S.Split = orig
            V.p5_quest_mismatch = armed
            try:
                res, _ = V.run_real(MT, paths)
            finally:
                V.p5_quest_mismatch = real_p5
                S.Split = orig
        self.assertEqual([st for _, st, _ in res["P5"]], [V.FAIL, V.FAIL])

    def test_two_mq_saves_run_p5(self):
        a, b = F.make_container(seed=43), F.make_container(seed=44)
        for c in (a, b):
            c["sections"]["base"]["data"]["isMasterQuest"] = True
        with tempfile.TemporaryDirectory() as d:
            res, _ = V.run_real(MT, [self._write(d, "a.sav", a), self._write(d, "b.sav", b)])
        self.assertEqual([st for _, st, _ in res["P5"]], [V.PASS, V.PASS])


class TestRealPathWithCopies(unittest.TestCase):
    """The real-save runner on synthetic files standing in for owner copies (never real evidence)."""

    def test_runner_reads_copies_and_leaves_originals(self):
        with tempfile.TemporaryDirectory() as d:
            paths = []
            for i, seed in enumerate((31, 32)):
                p = os.path.join(d, "file%d.sav" % i)
                with open(p, "w") as f:
                    json.dump(F.make_container(seed=seed), f)
                paths.append(p)
            res, unchanged = V.run_real(MT, paths)
            self.assertTrue(unchanged)
            for prop in ("P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10"):
                self.assertTrue(res[prop], prop)
                for _, st, det in res[prop]:
                    self.assertEqual(st, V.PASS, "%s %s" % (prop, det))
            res1, _ = V.run_real(MT, paths[:1])
            self.assertEqual(res1["P5"][0][1], V.NOT_RUN)


if __name__ == "__main__":
    unittest.main()
