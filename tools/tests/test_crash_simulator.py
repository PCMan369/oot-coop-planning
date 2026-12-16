"""Synthetic RFC-004 simulator tests; not source/protocol/filesystem evidence."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from crashsim import CASES, run_matrix  # noqa: E402
from crashsim.simulator import DurableSlot, MessageBus, Refused, Simulation, Snapshot  # noqa: E402


class TestCrashStateMatrix(unittest.TestCase):
    def test_every_rfc_case_passes(self):
        results = run_matrix()
        failures = ["%s %s: %s\n%s" % (r.case_id, r.description, r.error,
                                        r.report.get("trace", []))
                    for r in results if not r.passed]
        self.assertFalse(failures, "\n".join(failures))

    def test_all_rfc_case_ids_are_registered(self):
        ids = [case[0] for case in CASES]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue({"O1", "P5", "B7", "B8", "T1", "T2", "O6", "C6"}.issubset(ids))
        self.assertGreaterEqual(len(ids), 50)

    def test_counterexample_reports_state_and_trace(self):
        sim = Simulation()
        ev, candidate = sim.make_event({"doors": {"unsafe": True}})
        sim.origin_prepare(ev, {"keys_increment": 1})
        # A primary candidate without backup proof must not be finalized.
        sim.primary_prepare(ev, candidate)
        self.assertFalse(sim.primary_finalize(ev))
        report = sim.report()
        self.assertIn("actors", report["state"])
        self.assertTrue(report["trace"])
        self.assertFalse(report["violations"])


class TestModelPrimitives(unittest.TestCase):
    def test_torn_write_recovers_previous_valid_record(self):
        slot = DurableSlot({"generation": 1})
        self.assertFalse(slot.write({"generation": 2}, torn=True))
        slot.crash()
        self.assertEqual(slot.read(), {"generation": 1})

    def test_bus_independently_supports_loss_duplication_delay_and_reorder(self):
        bus = MessageBus()
        delivered = []
        bus.send("A", "B", "lost", 0, lambda p: delivered.append(p), lose=True)
        bus.send("A", "B", "delayed", 1, lambda p: delivered.append(p), delay=True)
        bus.send("A", "B", "duplicate", 2, lambda p: delivered.append(p), duplicate=True)
        self.assertEqual(len(bus.queue), 3)
        bus.deliver(2)  # duplicate copy first: deterministic reordering
        with self.assertRaisesRegex(Refused, "delayed until"):
            bus.deliver(0)
        bus.advance(2)
        bus.deliver(1)
        bus.deliver(0)
        self.assertEqual(delivered, [2, 2, 1])

    def test_payload_integrity_and_semantic_identity_are_separate(self):
        world = {"doors": {}, "claims": [], "water_level": 1}
        a = Snapshot.make("c", "e", "compat", 2, 1, world, "A")
        b = Snapshot.make("c", "e", "compat", 2, 1, world, "B")
        self.assertTrue(a.payload_valid() and b.payload_valid())
        self.assertEqual(a.identity(), b.identity())
        self.assertNotEqual(a.payload, b.payload)

    def test_corrupt_current_falls_back_to_previous_durable_record(self):
        slot = DurableSlot({"generation": 1})
        self.assertTrue(slot.write({"generation": 2}))
        slot.corrupt_current()
        self.assertEqual(slot.read(), {"generation": 1})

    def test_origin_refuses_second_unresolved_event(self):
        sim = Simulation()
        first, first_candidate = sim.make_event({"doors": {"one": True}}, event_id="first")
        self.assertTrue(sim.origin_prepare(first, {"keys_increment": 1}))
        self.assertTrue(sim.primary_prepare(first, first_candidate))
        second, _ = sim.make_event({"doors": {"two": True}}, event_id="second")
        self.assertFalse(sim.origin_prepare(second, {"keys_increment": 1}))
        self.assertEqual(sim.origin.next_origin_sequence, 2)

    def test_primary_rejects_candidate_not_bound_to_result_digest(self):
        sim = Simulation()
        event, candidate = sim.make_event({"doors": {"door": True}})
        self.assertTrue(sim.origin_prepare(event, {"keys_increment": 1}))
        candidate["doors"]["door"] = False
        self.assertFalse(sim.primary_prepare(event, candidate))
        self.assertIsNone(sim.primary.candidate.read())

    def test_abandonment_requires_explicit_consequence_and_confirmation(self):
        sim = Simulation()
        event, candidate = sim.make_event({"doors": {"door": True}})
        self.assertTrue(sim.origin_prepare(event, {"keys_increment": -1}))
        self.assertTrue(sim.primary_prepare(event, candidate))
        sim.fence_primary()
        with self.assertRaisesRegex(Refused, "explicit participant confirmation"):
            sim.abandon_unproven(event, evidence_examined=True, old_epoch_fenced=True,
                                 consequence_presented=True, participant_confirmed=False)
        self.assertNotIn(event.event_id, sim.origin.tombstones)
        sim.abandon_unproven(event, evidence_examined=True, old_epoch_fenced=True,
                             consequence_presented=True, participant_confirmed=True)
        reservation = sim.origin.resource_reservations[event.event_id]
        self.assertEqual(reservation["keys"]["amount"], -1)
        self.assertEqual(reservation["keys"]["direction"], "debit")

    def test_d039_rejects_pending_evidence_covered_by_watermark(self):
        sim = Simulation()
        sim.relay_cache_loss()
        save = {"campaign": sim.campaign, "compatibility": sim.compatibility,
                "world": sim.primary.world,
                "ledger": {"pending": {"origin_id": "A", "origin_event_sequence": 1,
                                       "status": "PENDING"}},
                "origin_replay": {"origin_id": "A", "terminal_through": 1,
                                  "next_origin_sequence": 2, "out_of_order": {}}}
        with self.assertRaisesRegex(Refused, "pending evidence conflicts"):
            sim.d039_recover([save])


    def test_d039_refuses_unmodeled_conflicting_field(self):
        sim = Simulation()
        sim.relay_cache_loss()
        a = {"doors": {"door": True}, "claims": [], "water_level": 0,
             "age": "child", "flags": {}, "completion": {}, "area_clocks": {}}
        b = {"doors": {"door": False}, "claims": [], "water_level": 0,
             "age": "child", "flags": {}, "completion": {}, "area_clocks": {}}
        with self.assertRaisesRegex(Refused, "no approved merge rule"):
            sim.d039_recover([{"world": a}, {"world": b}])

    def test_d039_unions_current_and_previous_save_ledgers(self):
        sim = Simulation()
        sim.relay_cache_loss()
        world = sim.primary.world
        previous = {"campaign": sim.campaign, "compatibility": sim.compatibility,
                    "world": world, "ledger": {"old-pending": {"status": "IN_DOUBT"}}}
        current = {"campaign": sim.campaign, "compatibility": sim.compatibility,
                   "world": world, "ledger": {"new-pending": {"status": "IN_DOUBT"}}}
        slot = DurableSlot(previous)
        self.assertTrue(slot.write(current))
        # D-039 receives both independently eligible current and .prev records.
        sim.d039_recover([slot.current.payload, slot.previous.payload])
        self.assertEqual(set(sim.primary.ledger.read()), {"old-pending", "new-pending"})

    def test_d039_preserves_replay_state_per_origin(self):
        sim = Simulation(origin_id="A")
        sim.relay_cache_loss()
        save = {"campaign": sim.campaign, "compatibility": sim.compatibility,
                "world": sim.primary.world,
                "origin_replay": {"origins": {
                    "A": {"terminal_through": 3, "next_origin_sequence": 4, "out_of_order": {}},
                    "B": {"terminal_through": 8, "next_origin_sequence": 10,
                         "out_of_order": {"9": {"event_id": "B-e9", "outcome": "COMMITTED",
                                                  "origin_event_sequence": 9, "source_epoch": "old"}}}}}}
        sim.d039_recover([save])
        self.assertEqual(sim.origin.terminal_through, 3)
        self.assertEqual(sim.origin.next_origin_sequence, 4)
        self.assertEqual(sim.other_origin_replay["B"]["terminal_through"], 8)
        self.assertIn("9", sim.other_origin_replay["B"]["out_of_order"])

    def test_d039_requires_explicit_admin_choice_for_mutable_conflict(self):
        sim = Simulation()
        sim.relay_cache_loss()
        a = dict(sim.primary.world, water_level=1)
        b = dict(sim.primary.world, water_level=4)
        with self.assertRaisesRegex(Refused, "D-060 mutable conflict"):
            sim.d039_recover([{"world": a}, {"world": b}])

    def test_invalid_duplicate_snapshot_is_not_accepted_as_idempotent(self):
        sim = Simulation()
        event, _ = sim.make_event({"doors": {"door": True}})
        self.assertTrue(sim.origin_prepare(event, {"keys_increment": 1}))
        self.assertTrue(sim.primary_prepare(event, sim.last_candidate))
        self.assertTrue(sim.backup_commit(event, sim.last_candidate))
        self.assertTrue(sim.primary_finalize(event))
        self.assertEqual(sim.publish(event), "ACCEPTED")
        bad_duplicate = sim.relay.snapshot
        bad_duplicate.payload = "tampered"
        with self.assertRaisesRegex(Refused, "payload digest"):
            sim.relay.publish(bad_duplicate)

    def test_private_resource_reservation_does_not_transfer_to_save_copy(self):
        sim = Simulation()
        event, candidate = sim.make_event({"doors": {"door": True}})
        self.assertTrue(sim.origin_prepare(event, {"keys_increment": -1}))
        self.assertTrue(sim.primary_prepare(event, candidate))
        sim.fence_primary()
        sim.abandon_unproven(event, evidence_examined=True, old_epoch_fenced=True,
                             consequence_presented=True, participant_confirmed=True)
        copied = sim.copy_save("B")
        self.assertNotIn("resource_reservations", copied)
        self.assertIn(event.event_id, copied["tombstones"])

    def test_d039_rejects_commit_certificate_conflicting_with_abandonment(self):
        sim = Simulation()
        sim.relay_cache_loss()
        event, _ = sim.make_event({"doors": {"door": True}})
        tombstone = {"event": event.public_record(), "status": "ABANDONED_UNPROVEN",
                     "origin_event_sequence": event.origin_sequence}
        committed = {**event.public_record(), "status": "COMMITTED"}
        save = {"campaign": sim.campaign, "compatibility": sim.compatibility,
                "world": sim.primary.world, "ledger": {event.event_id: committed},
                "tombstones": {event.event_id: tombstone}}
        with self.assertRaisesRegex(Refused, "committed outcome contradicts"):
            sim.d039_recover([save])


if __name__ == "__main__":
    unittest.main()
