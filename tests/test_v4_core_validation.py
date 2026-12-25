"""Offline core input, storage command, and bounded diagnostic regression tests."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core import research_store
from core.experiment_store import ExperimentStore
from core.experiment_report import report
from core.fairness import verify
from core.hpc_research import run
from core.ledger import units
from core.research_contract import ResearchConfig
from core.research_service import execute
from core.risk_intelligence import diagnostics, depletion_probability
from core.simulator import run_simulation_internal


class CoreValidationTests(unittest.TestCase):
    def test_invalid_quantities_and_simulation_inputs(self):
        for value in ("bad", "NaN", "Infinity", -1, True, "0.000000001"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                units(value)
        for config in ({"bets_to_simulate":True}, {"bets_to_simulate":10001},
                       {"seed":-1}, {"seed":True}, {"loss_cap":0},
                       {"starting_balance":1,"loss_cap":2}, {"unknown":1}, None):
            with self.subTest(config=config), self.assertRaises(ValueError):
                run_simulation_internal(config)
        with self.assertRaises(ValueError):
            run(5, True)

    def test_reject_malformed_historical_fixtures(self):
        for record in (None, {}, {"revealed_seed":"", "commitment":"0"*64,
                                    "client_seed":"fixture","nonce":0,"recorded_cents":1},
                       {"revealed_seed":"fixture","commitment":"invalid",
                                    "client_seed":"fixture","nonce":0,"recorded_cents":1},
                       {"revealed_seed":"fixture","commitment":"0"*64,
                                    "client_seed":"fixture","nonce":True,"recorded_cents":1}):
            with self.subTest(record=record), self.assertRaises(ValueError):
                verify(record)

    def test_unexplained_early_stop_and_false_stop(self):
        e=execute(ResearchConfig(bets_to_simulate=1))
        e["config"]["bets_to_simulate"]=2
        with self.assertRaisesRegex(ValueError,"early termination"):
            report(e)
        e=execute(ResearchConfig(bets_to_simulate=1))
        e["result"]["stop_reason"]="unknown"
        with self.assertRaisesRegex(ValueError,"stop reason"):
            report(e)

    def test_risk_diagnostics_reject_empty_and_invalid(self):
        with self.assertRaises(ValueError):
            diagnostics([])
        with self.assertRaises(ValueError):
            depletion_probability(-1)

    def test_store_cli_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=str(Path(tmp)/"cli.db")
            def cli(*args):
                stdout=io.StringIO()
                with patch("sys.argv",["research_store","--db",path,*args]), contextlib.redirect_stdout(stdout):
                    research_store.main()
                return json.loads(stdout.getvalue())
            first=cli("record","--events","10","--seed","1")["id"]
            second=cli("record","--events","10","--seed","2")["id"]
            self.assertEqual(cli("get",first)["events"],10)
            self.assertEqual({row["id"] for row in cli("list")},{first,second})
            self.assertTrue(cli("compare",first,second)["same_model"])
            with self.assertRaises(ValueError):
                research_store.ResearchStore(path).recent(True)

    def test_failed_backup_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=ExperimentStore(Path(tmp)/"source.db")
            destination=Path(tmp)/"backup.db"
            with patch.object(store,"connect",side_effect=OSError("unavailable")):
                with self.assertRaises(OSError):
                    store.backup(destination)
            self.assertFalse(destination.exists())

    def test_authoritative_model_contract(self):
        for config in ({"starting_balance":100.5}, {"loss_cap":"10"}, {"starting_balance":True}):
            with self.assertRaises(ValueError):
                run_simulation_internal(config)
        with self.assertRaises(ValueError):
            run_simulation_internal({}, engine_class=object)
        e=execute(ResearchConfig(bets_to_simulate=1))
        self.assertEqual(e["schema_version"],2)
        self.assertEqual(e["model_version"],"bounded-unit-walk-v1")
        for patch_data in ({"schema_version":99}, {"mode":"live"}, {"model_version":"unknown"}):
            with self.assertRaises(ValueError):
                report(dict(e,**patch_data))
        legacy=dict(e,schema_version=1)
        self.assertTrue(report(legacy)["limits_verified"])
        e["result"]["seed"]=False
        with self.assertRaises(ValueError):
            report(e)
