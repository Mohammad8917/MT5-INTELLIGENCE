"""Offline unit tests for the MT5 probe; no terminal or network access required."""
import importlib.util
import math
import sys
import types
import unittest
from pathlib import Path


FAKE_MT5 = types.ModuleType("MetaTrader5")
for _name in ("W1", "H4", "H2", "H1", "M15"):
    setattr(FAKE_MT5, f"TIMEFRAME_{_name}", _name)
FAKE_MT5.last_error = lambda: (0, "ok")

_previous_mt5 = sys.modules.get("MetaTrader5")
sys.modules["MetaTrader5"] = FAKE_MT5
try:
    _spec = importlib.util.spec_from_file_location(
        "probe_mt5_under_test", Path(__file__).with_name("probe_mt5.py")
    )
    probe = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(probe)
finally:
    if _previous_mt5 is None:
        sys.modules.pop("MetaTrader5", None)
    else:
        sys.modules["MetaTrader5"] = _previous_mt5


def rate(**overrides):
    row = {
        "time": 1_700_000_000,
        "open": 10.0,
        "high": 12.0,
        "low": 9.0,
        "close": 11.0,
        "tick_volume": 10,
        "spread": 2,
        "real_volume": 0,
    }
    row.update(overrides)
    return row


class ProbeValidationTests(unittest.TestCase):
    def test_strict_integer_rejects_fractional_and_string_values(self):
        for value in (1.5, "12", True, float("nan")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    probe.strict_integer(value)

    def test_valid_integral_fields_are_preserved(self):
        result = probe.analyze_rates([rate()], 60)
        self.assertEqual(result["returned"], 1)
        self.assertEqual(result["rejected_rows"], 0)
        self.assertEqual(result["last_bar"]["time"], 1_700_000_000)

    def test_invalid_ohlc_rows_are_rejected_not_merely_flagged(self):
        result = probe.analyze_rates(
            [rate(high=8.0), rate(time=1_700_000_060)], 60
        )
        self.assertEqual(result["returned"], 1)
        self.assertEqual(result["rejected_rows"], 1)
        self.assertEqual(result["rejection_reasons"]["ohlc_high_invariant"], 1)
        self.assertEqual(result["ohlc_anomaly_count"], 0)

    def test_fractional_timestamp_and_volume_are_rejected(self):
        result = probe.analyze_rates(
            [rate(time=1_700_000_000.5), rate(tick_volume=4.25)], 60
        )
        self.assertEqual(result["returned"], 0)
        self.assertEqual(result["rejected_rows"], 2)

    def test_nonfinite_prices_and_negative_volume_are_rejected(self):
        result = probe.analyze_rates(
            [rate(open=math.nan), rate(real_volume=-1)], 60
        )
        self.assertEqual(result["returned"], 0)
        self.assertEqual(result["rejected_rows"], 2)

    def test_markdown_uses_schema_3_1_fields(self):
        report = {
            "probe_version": "3.1",
            "generated_utc": "2026-01-01T00:00:00+00:00",
            "status": "COMPLETED",
            "errors": [],
            "warnings": [],
            "execution_safety": {
                "read_only": True, "orders_submitted": False,
                "trade_functions_called": False, "hidden_symbols_selected": False,
                "market_watch_changed": False,
            },
            "environment": {},
            "account_summary": {},
            "symbol_counts": {"total": 0, "visible": 0, "not_visible": 0},
            "classification_counts": {},
            "gold_candidates": [],
            "instrument_examples": [],
            "tick_results": {},
            "gold_history": {
                "XAUUSD": {
                    "visible": True,
                    "timeframes": {
                        "M15": {
                            "requests": {
                                "1000": {
                                    "returned": 0, "duplicates": 0,
                                    "out_of_order": 0, "ohlc_anomaly_count": 0,
                                    "gap_count": 0, "last_bar_closed_status":
                                    "undetermined_time_basis_unverified",
                                    "rejected_rows": 2,
                                }
                            },
                            "api_comparison": {
                                "status": "not_run_time_basis_unverified",
                                "note": "deferred",
                            },
                        }
                    },
                }
            },
        }
        markdown = probe.build_markdown(report)
        self.assertIn("last bar closed status=undetermined_time_basis_unverified", markdown)
        self.assertIn("rejected=2", markdown)
        self.assertIn("not_run_time_basis_unverified", markdown)
        self.assertNotIn("last likely forming", markdown)
        self.assertNotIn("base/from equal", markdown)


if __name__ == "__main__":
    unittest.main()
