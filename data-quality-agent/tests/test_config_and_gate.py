import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dq_framework.config_loader import ConfigError, GateConfig, load_config, parse_config
from dq_framework.gate import BREACHED, PASSED, QUARANTINED, evaluate_gate


def _config(rules, gate=None):
    raw = {"table": "t", "layer": "bronze_to_silver", "rules": rules}
    if gate is not None:
        raw["gate"] = gate
    return raw


class ConfigTests(unittest.TestCase):
    def test_shipped_customers_config_loads(self):
        cfg = load_config(str(ROOT / "dq_framework" / "configs" / "customers_bronze_to_silver.yaml"))
        self.assertEqual(cfg.table, "customers")
        self.assertEqual(len(cfg.rules), 6)
        self.assertEqual(cfg.gate.max_failure_rate, 0.5)
        self.assertFalse(cfg.gate.abort_on_breach)

    def test_default_names_and_severity(self):
        cfg = parse_config(_config([
            {"type": "not_null", "column": "email"},
            {"type": "unique", "columns": ["a", "b"]},
        ]))
        self.assertEqual([r.name for r in cfg.rules], ["not_null_email", "unique_a_b"])
        self.assertTrue(all(r.severity == "error" for r in cfg.rules))

    def test_unknown_rule_type(self):
        with self.assertRaises(ConfigError):
            parse_config(_config([{"type": "bogus", "column": "x"}]))

    def test_invalid_severity(self):
        with self.assertRaises(ConfigError):
            parse_config(_config([{"type": "not_null", "column": "x", "severity": "fatal"}]))

    def test_missing_required_fields(self):
        for bad in (
            {"type": "not_null"},
            {"type": "regex", "column": "x"},
            {"type": "range", "column": "x"},
            {"type": "allowed_values", "column": "x"},
            {"type": "unique"},
        ):
            with self.subTest(rule=bad), self.assertRaises(ConfigError):
                parse_config(_config([bad]))

    def test_duplicate_rule_names(self):
        with self.assertRaises(ConfigError):
            parse_config(_config([
                {"type": "not_null", "column": "x"},
                {"type": "not_null", "column": "x"},
            ]))

    def test_missing_top_level_key(self):
        with self.assertRaises(ConfigError):
            parse_config({"table": "t", "layer": "l"})

    def test_gate_rate_out_of_range(self):
        with self.assertRaises(ConfigError):
            parse_config(_config([{"type": "not_null", "column": "x"}], gate={"max_failure_rate": 1.5}))


class GateTests(unittest.TestCase):
    def test_passed_when_no_invalid_rows(self):
        self.assertEqual(evaluate_gate(100, 0, GateConfig()), PASSED)

    def test_quarantined_within_threshold(self):
        self.assertEqual(evaluate_gate(100, 5, GateConfig(max_failure_rate=0.1)), QUARANTINED)

    def test_threshold_is_inclusive(self):
        self.assertEqual(evaluate_gate(100, 10, GateConfig(max_failure_rate=0.1)), QUARANTINED)

    def test_breached_above_threshold(self):
        self.assertEqual(evaluate_gate(100, 11, GateConfig(max_failure_rate=0.1)), BREACHED)

    def test_empty_batch_with_no_failures(self):
        self.assertEqual(evaluate_gate(0, 0, GateConfig()), PASSED)


if __name__ == "__main__":
    unittest.main()
