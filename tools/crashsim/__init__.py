"""RFC-004 host-only simulator package.

The implementation modules are bundled as source in source_bundle.zip and are
imported directly from that archive by extending this package path.
"""
from pathlib import Path

__path__.append(str(Path(__file__).with_name("source_bundle.zip") / "crashsim"))

from .simulator import (DurableSlot, Event, MessageBus, Refused, Simulation,
                        SimulationError, Snapshot, semantic_digest)
from .scenarios import CASES, CaseResult, run_matrix

__all__ = ["DurableSlot", "Event", "MessageBus", "Refused", "Simulation",
           "SimulationError", "Snapshot", "semantic_digest", "CASES",
           "CaseResult", "run_matrix"]
