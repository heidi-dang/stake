"""Regression tests for exact offline trace reconciliation and safety."""
import copy
import tempfile
import unittest
from pathlib import Path

from core.experiment_report import report
from core.experiment_store import ExperimentStore
from core.guardian import stop_reason
from core.oracle import analyze
from core.research_contract import ResearchConfig
from core.research_service import execute
from core.research_store import canonical, digest
from core.research_verify import verify_result


def fixture():
    return dict(starting_balance="100", final_balance="100",
                peak_balance="101", worst_drawdown_vu="1", wins=1, losses=1,
                equity_curve=[{"time": 0, "value": "100"},
                              {"time": 1, "value": "101"},
                              {"time": 2, "value": "100"}])


class TraceIntegrityTests(unittest.TestCase):
    def test_exact_trace_and_corrupt_extrema(self):
        self.assertEqual(verify_result(fixture()), {"verified": True, "events": 2, "net": "0"})
        for patch in ({"peak_balance": "102"}, {"worst_drawdown_vu": "2"},
                      {"final_balance": "101"}, {"wins": True}, {"losses": -1},
                      {"wins": 10001}, {"wins": 2, "losses": 0},
                      {"equity_curve": []}, {"equity_curve": None}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                verify_result(dict(fixture(), **patch))

    def test_missing_impossible_and_reordered_events(self):
        for edits in ((0, {"time": 0, "value": "99"}),
                      (1, {"time": 1, "value": "103"}),
                      (1, {"time": 1, "value": "100.5"}),
                      (1, {"time": True, "value": "101"}),
                      (1, {"time": 2, "value": "101"}),
                      (1, {"time": 1, "value": "NaN"}),
                      (1, {"time": 1}), (1, None)):
            e = fixture()
            e["equity_curve"][edits[0]] = edits[1]
            with self.subTest(edits=edits), self.assertRaises(ValueError):
                verify_result(e)
        e = fixture()
        e["equity_curve"].pop(1)
        with self.assertRaises(ValueError):
            verify_result(e)
        with self.assertRaises(ValueError):
            verify_result({})

    def test_guardian_fail_closed_boundaries(self):
        self.assertEqual(stop_reason(100, 100, 10, 100, 10000), "event_limit")
        self.assertEqual(stop_reason(0, 1, 1, 1, 1), "insufficient_balance")
        self.assertEqual(stop_reason(90, 100, 10, 100, 10), "capital_loss_limit")
        self.assertEqual(stop_reason(101, 100, 10, 111, 10), "peak_drawdown_limit")
        for args in ((100, 100, 10, 99, 1), (100, 100, 0, 100, 1),
                     (100, 100, 10, 100, True), (100, 100, 10, 100, -1),
                     ("NaN", 100, 10, 100, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                stop_reason(*args)

    def test_deterministic_safety_invariants(self):
        for seed in range(40):
            config = ResearchConfig(seed=seed, loss_cap=5, bets_to_simulate=100)
            e = execute(config)
            self.assertEqual(e, execute(config))
            self.assertTrue(report(e)["limits_verified"])
            values = [int(p["value"]) for p in e["result"]["equity_curve"]]
            self.assertEqual(len(values), e["verification"]["events"] + 1)
            self.assertEqual(max(values), int(e["result"]["peak_balance"]))
            self.assertGreaterEqual(min(values), config.starting_balance - config.loss_cap)

    def test_report_rejects_bad_termination_and_budget(self):
        e = execute(ResearchConfig(bets_to_simulate=2))
        for edit in ("bad_reason", "event_limit"):
            bad = copy.deepcopy(e)
            bad["result"]["stop_reason"] = edit
            if edit == e["result"]["stop_reason"]:
                continue
            with self.assertRaises(ValueError):
                report(bad)
        e["config"]["bets_to_simulate"] = 1
        with self.assertRaises(ValueError):
            report(e)

    def test_report_rejects_event_after_safety_stop(self):
        e = {"schema_version": 1, "mode": "synthetic_offline", "config": ResearchConfig(loss_cap=1).payload(), "result": fixture()}
        e["result"].update(seed=0, stop_reason="event_limit",
                           equity_curve=[{"time": 0, "value": "100"},
                                         {"time": 1, "value": "99"},
                                         {"time": 2, "value": "100"}],
                           peak_balance="100")
        with self.assertRaisesRegex(ValueError, "safety boundary"):
            report(e)

    def test_single_observation_not_a_tail_estimate(self):
        self.assertFalse(analyze([fixture()])["sample_sufficient_for_tail_estimate"])
        with self.assertRaises(ValueError):
            analyze([])

    def test_retrieval_revalidates_even_matching_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            store = ExperimentStore(Path(directory) / "research.db")
            e = execute(ResearchConfig(bets_to_simulate=2))
            e["result"]["peak_balance"] = "999"
            payload = canonical(e)
            key = digest(payload)
            with store.connect() as db:
                db.execute("INSERT INTO verified_experiments VALUES (?,?)", (key, payload))
            with self.assertRaises(ValueError):
                store.get_experiment(key)
