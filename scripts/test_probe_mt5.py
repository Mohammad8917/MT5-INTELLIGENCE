"""Offline unit tests for the MT5 probe; no terminal or network access required."""

import contextlib
import hashlib
import importlib.util
import io
import json
import math
import os
import random
import sys
import tempfile
import types
import unittest
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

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


class Record:
    def __init__(self, **values):
        self._values = values

    def _asdict(self):
        return dict(self._values)


class BrokenRecord:
    def _asdict(self):
        raise RuntimeError("private serialization detail")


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
            with self.subTest(value=value), self.assertRaises(TypeError):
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

    def test_boolean_and_string_ohlc_prices_are_rejected(self):
        result = probe.analyze_rates(
            [rate(open="10.5"), rate(high=True), rate(low=False)], 60
        )
        self.assertEqual(result["returned"], 0)
        self.assertEqual(result["rejected_rows"], 3)
        self.assertEqual(result["rejection_reasons"]["non_real_value"], 3)

    def test_nonfinite_and_boolean_real_values_are_rejected(self):
        for value in (True, False, "12.5", math.nan, math.inf, -math.inf):
            with self.subTest(value=value), self.assertRaises((TypeError, ValueError)):
                probe.strict_real(value)
        self.assertEqual(probe.strict_real(12), 12.0)
        self.assertEqual(probe.strict_real(12.5), 12.5)

    def test_zero_and_negative_ohlc_prices_are_allowed_without_instrument_contract(self):
        result = probe.analyze_rates(
            [rate(open=-2.0, high=1.0, low=-3.0, close=0.0)], 60
        )
        self.assertEqual(result["returned"], 1)
        self.assertEqual(result["rejected_rows"], 0)

    def test_history_extrema_are_chronological_but_source_order_is_reported(self):
        result = probe.analyze_rates(
            [rate(time=1_700_000_120), rate(time=1_700_000_000)], 60
        )
        self.assertEqual(result["out_of_order"], 1)
        self.assertFalse(result["received_order_chronological"])
        self.assertEqual(result["first_bar_epoch_seconds"], 1_700_000_000)
        self.assertEqual(result["last_bar_epoch_seconds"], 1_700_000_120)
        self.assertEqual(result["first_bar"]["time"], 1_700_000_000)
        self.assertEqual(result["last_bar"]["time"], 1_700_000_120)

    def test_seeded_property_checks_for_ohlc_invariants_and_finite_prices(self):
        rng = random.Random(20261202)
        for _ in range(500):
            low = rng.uniform(-1_000_000, 1_000_000)
            high = low + rng.uniform(0, 1_000_000)
            open_price = rng.uniform(low, high)
            close_price = rng.uniform(low, high)
            result = probe.analyze_rates(
                [rate(open=open_price, high=high, low=low, close=close_price)], 60
            )
            self.assertEqual(result["returned"], 1)
            self.assertEqual(result["rejected_rows"], 0)

    def test_tick_validator_checks_documented_fields_and_allows_zero_trade_fields(self):
        tick = {
            "time": 1_700_000_000, "time_msc": 1_700_000_000_123,
            "bid": -0.5, "ask": 0.0, "last": 0.0,
            "volume": 0, "volume_real": 0.0, "flags": 6,
        }
        normalized, validation, reasons = probe.validate_tick_data(tick)
        self.assertTrue(all(validation.values()))
        self.assertEqual(reasons, [])
        self.assertEqual(normalized["unknown_flags_bits"], 0)

    def test_tick_validator_rejects_timestamp_mismatch_and_integer_overflow(self):
        tick = {
            "time": 1_700_000_000, "time_msc": 1_700_000_002_000,
            "bid": 1.0, "ask": 1.1, "last": 0.0,
            "volume": -1, "volume_real": 0.0, "flags": 1 << 32,
        }
        _, validation, reasons = probe.validate_tick_data(tick)
        self.assertFalse(validation["time_msc_matches_time"])
        self.assertFalse(validation["volume_in_range_integer"])
        self.assertFalse(validation["flags_in_range_integer"])
        self.assertIn("time_msc_time_mismatch", reasons)
        self.assertIn("invalid_volume", reasons)
        self.assertIn("invalid_flags", reasons)

    def test_tick_validator_rejects_unknown_flag_bits(self):
        tick = {
            "time": 1_700_000_000, "time_msc": 1_700_000_000_123,
            "bid": 1.0, "ask": 1.1, "last": 0.0,
            "volume": 0, "volume_real": 0.0, "flags": 1,
        }
        _, validation, reasons = probe.validate_tick_data(tick)
        self.assertFalse(validation["known_flags_only"])
        self.assertIn("unknown_flags_bits", reasons)

    def test_tick_validator_rejects_zero_millisecond_timestamp(self):
        tick = {
            "time": 1_700_000_000, "time_msc": 0,
            "bid": 1.0, "ask": 1.1, "last": 0.0,
            "volume": 0, "volume_real": 0.0, "flags": 2,
        }
        _, validation, reasons = probe.validate_tick_data(tick)
        self.assertFalse(validation["time_msc_in_range_integer"])
        self.assertFalse(validation["time_msc_matches_time"])
        self.assertIn("invalid_time_msc", reasons)
        self.assertIn("time_msc_time_mismatch", reasons)

    def test_tick_validator_rejects_invalid_last_and_negative_real_volume(self):
        tick = {
            "time": 1_700_000_000, "time_msc": 1_700_000_000_000,
            "bid": 1.0, "ask": 1.1, "last": math.nan,
            "volume": 0, "volume_real": -0.1, "flags": 0,
        }
        _, validation, reasons = probe.validate_tick_data(tick)
        self.assertFalse(validation["last_finite_real"])
        self.assertFalse(validation["volume_real_finite_real"])
        self.assertIn("invalid_last", reasons)
        self.assertIn("invalid_volume_real", reasons)

    def test_tick_real_validation_rejects_bool_and_numeric_strings(self):
        for value in (True, False, "1.25", math.nan, math.inf):
            with self.subTest(value=value), self.assertRaises((TypeError, ValueError)):
                probe.strict_real(value)

    def test_main_initialize_failure_runs_full_error_and_artifact_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls = {"shutdown": 0}
            def shutdown():
                calls["shutdown"] += 1
            with patch.object(sys, "argv", ["probe_mt5.py", "--output-dir", tmp]), patch.multiple(
                    probe.mt5,
                    initialize=lambda **kwargs: False,
                    last_error=lambda: (-100, "private terminal detail"),
                    shutdown=shutdown,
                    create=True,
                 ):
                exit_code = probe.main()
            self.assertEqual(exit_code, 2)
            self.assertEqual(calls["shutdown"], 0)
            artifacts = list(Path(tmp).glob("*.json"))
            self.assertEqual(len(artifacts), 2)  # report and manifest
            report_path = next(p for p in artifacts if not p.name.endswith(".manifest.json"))
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "FAILED_INITIALIZE")
            self.assertEqual(report["errors"][0]["message"], {"code": -100})
            self.assertNotIn("private terminal detail", report_path.read_text(encoding="utf-8"))

    def test_main_success_path_exercises_ticks_history_and_artifact_pair(self):
        symbols = [
            Record(name="EURUSD", currency_base="EUR", currency_profit="USD",
                   path="Forex\\Majors", description="Euro US Dollar", visible=True,
                   digits=5, point=0.00001, spread=1, trade_mode=4),
            Record(name="GBPUSD", currency_base="GBP", currency_profit="USD",
                   path="Forex\\Majors", description="Pound US Dollar", visible=True,
                   digits=5, point=0.00001, spread=1, trade_mode=4),
            Record(name="XAUUSD", currency_base="XAU", currency_profit="USD",
                   path="Metals\\Gold", description="Gold spot", visible=True,
                   digits=2, point=0.01, spread=2, trade_mode=4),
        ]

        def tick_for(name):
            prices = {
                "EURUSD": (True, 1.2),
                "GBPUSD": ("1.1", "1.2"),
                "XAUUSD": (2000.0, 2001.0),
            }
            bid, ask = prices[name]
            return Record(time=1_700_000_000, time_msc=1_700_000_000_000,
                          bid=bid, ask=ask, last=ask, volume=1,
                          volume_real=1.0, flags=2)

        terminal = Record(connected=True, trade_allowed=False,
                          tradeapi_disabled=False, dlls_allowed=False,
                          community_account=False, community_connection=False,
                          build=5000, maxbars=100000, codepage=65001,
                          ping_last=10, language="en", retransmission=0)
        account = Record(login=12345678, currency="USD", trade_mode=0,
                         trade_allowed=False, trade_expert=False,
                         server="PRIVATE-BROKER-SERVER", company="PRIVATE-BROKER")
        with tempfile.TemporaryDirectory() as tmp:
            captured = io.StringIO()
            with patch.object(sys, "argv", ["probe_mt5.py", "--output-dir", tmp]), patch.multiple(
                    probe.mt5,
                    initialize=lambda **kwargs: True,
                    terminal_info=lambda: terminal,
                    version=lambda: (500, 1, "build"),
                    account_info=lambda: account,
                    symbols_get=lambda: symbols,
                    symbol_info_tick=tick_for,
                    copy_rates_from_pos=lambda *args: [],
                    last_error=lambda: (0, "ok"),
                    shutdown=lambda: True,
                    create=True,
                 ), contextlib.redirect_stdout(captured):
                exit_code = probe.main()
            self.assertNotIn(tmp, captured.getvalue())
            self.assertNotIn("Manifest:", captured.getvalue())

            self.assertEqual(exit_code, 1)
            report_path = next(p for p in Path(tmp).glob("*.json")
                                if not p.name.endswith(".manifest.json"))
            manifest_path = next(Path(tmp).glob("*.manifest.json"))
            report = json.loads(report_path.read_text(encoding="utf-8"))
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "COMPLETED_WITH_ERRORS")
            self.assertEqual(report["symbol_counts"]["total"], 3)
            self.assertEqual(report["tick_results"]["EURUSD"]["status"],
                             "TICK_RETURNED_BUT_INVALID")
            self.assertFalse(report["tick_results"]["EURUSD"]["validation"]["bid_finite_real"])
            self.assertEqual(report["tick_results"]["GBPUSD"]["status"],
                             "TICK_RETURNED_BUT_INVALID")
            self.assertEqual(report["tick_results"]["XAUUSD"]["status"], "TICK_OK")
            self.assertEqual(len(report["gold_history"]["XAUUSD"]["timeframes"]), 5)
            self.assertNotIn("PRIVATE-BROKER-SERVER", report_path.read_text(encoding="utf-8"))
            self.assertNotIn("PRIVATE-BROKER", report_path.read_text(encoding="utf-8"))
            self.assertEqual(report["account_summary"], {"available": True})
            self.assertNotIn("login_masked", report["account_summary"])
            self.assertNotIn("currency", report["account_summary"])
            self.assertNotIn("company", json.dumps(report).lower())
            self.assertNotIn("server", json.dumps(report).lower())
            self.assertNotIn("description", json.dumps(report).lower())
            serialized = json.dumps(report).lower()
            # Check actual report content, not the generic word "path" in warnings.
            def contains_key(value, target):
                if isinstance(value, dict):
                    return any(
                        str(key).lower() == target or contains_key(item, target)
                        for key, item in value.items()
                    )
                if isinstance(value, list):
                    return any(contains_key(item, target) for item in value)
                return False

            self.assertFalse(contains_key(report, "path"))
            # JSON escapes backslashes; normalize them before checking sentinels.
            normalized = serialized.replace("\\\\", "\\")
            self.assertNotIn(r"forex\majors", normalized)
            self.assertNotIn(r"metals\gold", normalized)
            self.assertNotIn(tmp.lower(), normalized)
            self.assertEqual(manifest["json_sha256"],
                             hashlib.sha256(report_path.read_bytes()).hexdigest())

    def test_main_surfaces_object_serialization_failures_without_raw_details(self):
        symbol = Record(name="EURUSD", currency_base="EUR", currency_profit="USD",
                        path="Forex\\Majors", description="Euro US Dollar",
                        visible=True, digits=5, point=0.00001, spread=1, trade_mode=4)
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(sys, "argv", ["probe_mt5.py", "--output-dir", tmp]), patch.multiple(
                probe.mt5,
                initialize=lambda **kwargs: True,
                terminal_info=lambda: BrokenRecord(),
                version=lambda: (500, 1, "build"),
                account_info=lambda: BrokenRecord(),
                symbols_get=lambda: [BrokenRecord(), symbol],
                symbol_info_tick=lambda name: BrokenRecord(),
                last_error=lambda: (0, "ok"),
                shutdown=lambda: True,
                create=True,
            ):
                exit_code = probe.main()
            self.assertEqual(exit_code, 1)
            report_path = next(p for p in Path(tmp).glob("*.json")
                               if not p.name.endswith(".manifest.json"))
            report = json.loads(report_path.read_text(encoding="utf-8"))
            stages = {item["stage"] for item in report["errors"]}
            self.assertTrue({
                "terminal_info_serialization",
                "account_info_serialization",
                "symbol_info_serialization",
            }.issubset(stages))
            self.assertEqual(report["tick_results"]["EURUSD"]["status"],
                             "TICK_SERIALIZATION_ERROR")
            self.assertFalse(report["account_summary"]["available"])
            serialized = report_path.read_text(encoding="utf-8")
            self.assertNotIn("private serialization detail", serialized)

    def test_main_records_mt5_none_responses_and_shutdown_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            def shutdown():
                raise RuntimeError("private shutdown detail")
            with patch.object(sys, "argv", ["probe_mt5.py", "--output-dir", tmp]), patch.multiple(
                    probe.mt5,
                    initialize=lambda **kwargs: True,
                    terminal_info=lambda: None,
                    version=lambda: None,
                    account_info=lambda: None,
                    symbols_get=lambda: None,
                    last_error=lambda: (-2, "private api detail"),
                    shutdown=shutdown,
                    create=True,
                 ):
                exit_code = probe.main()
            self.assertEqual(exit_code, 1)
            report_path = next(p for p in Path(tmp).glob("*.json") if not p.name.endswith(".manifest.json"))
            report = json.loads(report_path.read_text(encoding="utf-8"))
            stages = {item["stage"] for item in report["errors"]}
            self.assertTrue({"terminal_info", "version", "symbols_get", "shutdown"}.issubset(stages))
            self.assertEqual(report["symbol_inventory_status"], "api_error")
            self.assertEqual(report["status"], "COMPLETED_WITH_ERRORS")
            serialized = report_path.read_text(encoding="utf-8")
            self.assertNotIn("private api detail", serialized)
            self.assertNotIn("private shutdown detail", serialized)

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

    def test_empty_history_is_distinct_from_api_error(self):
        empty = probe.analyze_rates([], 60)
        with patch.object(probe.mt5, "last_error", return_value=(-1, "hidden detail")):
            failed = probe.analyze_rates(None, 60)
        self.assertEqual(empty["response_status"], "empty_successful_response")
        self.assertEqual(failed["response_status"], "api_error")
        self.assertNotIn("hidden detail", repr(failed))

    def test_fetch_history_distinguishes_api_none_exceptions_and_empty_data(self):
        calls = {"count": 0}
        def copy_rates(*args):
            calls["count"] += 1
            if calls["count"] == 1:
                return None
            if calls["count"] == 2:
                raise RuntimeError("private broker response")
            return []
        with patch.object(probe.mt5, "copy_rates_from_pos", side_effect=copy_rates, create=True), patch.object(probe.mt5, "last_error", return_value=(-7, "private api text")):
            results = probe.fetch_history("XAUUSD", "M15", 15, 900)
        self.assertEqual(results["1000"]["response_status"], "api_error")
        self.assertEqual(results["1000"]["error"], {"code": -7})
        self.assertEqual(results["10000"]["exception"], {"type": "RuntimeError"})
        self.assertEqual(results["100000"]["response_status"], "empty_successful_response")
        self.assertEqual(results["300000"]["response_status"], "empty_successful_response")
        self.assertNotIn("private", repr(results))

    def test_json_safe_normalizes_nonfinite_values(self):
        value = probe.json_safe({"nan": math.nan, "inf": math.inf, "ok": 1.5})
        self.assertIsNone(value["nan"])
        self.assertIsNone(value["inf"])
        self.assertEqual(value["ok"], 1.5)
        self.assertEqual(probe.json_safe(Fraction(1, 2)), 0.5)
        json.dumps(value, allow_nan=False)

    def test_exception_serialization_never_includes_message(self):
        result = probe.safe_exception(RuntimeError("secret path and account details"))
        self.assertEqual(result, {"type": "RuntimeError"})
        self.assertNotIn("secret", repr(result))

    def test_artifact_manifest_commits_pair_and_hashes(self):
        report = self._minimal_report()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            jp, mp, manifest_path = root / "probe.json", root / "probe.md", root / "probe.manifest.json"
            manifest = probe.write_report_artifacts(report, jp, mp, manifest_path)
            self.assertTrue(jp.exists())
            self.assertTrue(mp.exists())
            self.assertTrue(manifest_path.exists())
            self.assertEqual(manifest["json_sha256"], hashlib.sha256(jp.read_bytes()).hexdigest())
            self.assertEqual(manifest["markdown_sha256"], hashlib.sha256(mp.read_bytes()).hexdigest())
            self.assertEqual(json.loads(manifest_path.read_text())["schema"], "mt5_probe_artifact_manifest/2")
            self.assertTrue(probe.verify_report_manifest(manifest_path)["valid"])
            self.assertTrue(manifest["file_fsync"])
            if os.name != "nt":
                self.assertEqual(jp.stat().st_mode & 0o777, 0o600)
                self.assertEqual(mp.stat().st_mode & 0o777, 0o600)

    def test_partial_pair_failure_never_publishes_manifest(self):
        report = self._minimal_report()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            jp, mp, manifest_path = root / "probe.json", root / "probe.md", root / "probe.manifest.json"
            real_replace = probe.os.replace
            calls = 0

            def fail_second_replace(src, dst):
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise OSError("simulated publication failure")
                return real_replace(src, dst)

            with patch.object(probe.os, "replace", side_effect=fail_second_replace), self.assertRaises(OSError):
                probe.write_report_artifacts(report, jp, mp, manifest_path)
            self.assertFalse(jp.exists())
            self.assertFalse(mp.exists())
            self.assertFalse(manifest_path.exists())
            self.assertEqual(list(root.iterdir()), [])

    def test_manifest_verifier_detects_tampering(self):
        report = self._minimal_report()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            jp, mp, manifest_path = root / "probe.json", root / "probe.md", root / "probe.manifest.json"
            probe.write_report_artifacts(report, jp, mp, manifest_path)
            jp.write_text(jp.read_text(encoding="utf-8") + " ", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "json_hash_mismatch"):
                probe.verify_report_manifest(manifest_path)

    def test_concurrent_publications_do_not_share_temporary_files(self):
        from concurrent.futures import ThreadPoolExecutor

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def publish(index):
                report = self._minimal_report()
                report["run_id"] = f"run-{index}"
                jp, mp, manifest = (
                    root / f"probe-{index}.json",
                    root / f"probe-{index}.md",
                    root / f"probe-{index}.manifest.json",
                )
                probe.write_report_artifacts(report, jp, mp, manifest)
                return probe.verify_report_manifest(manifest)["valid"]
            with ThreadPoolExecutor(max_workers=4) as executor:
                self.assertTrue(all(executor.map(publish, range(4))))
            self.assertEqual(len(list(root.glob("*.manifest.json"))), 4)
            self.assertEqual(list(root.glob("*.tmp")), [])

    def test_same_target_concurrent_publication_has_one_winner(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            barrier = Barrier(2)
            jp, mp, manifest = root / "same.json", root / "same.md", root / "same.manifest.json"

            def publish(run_id):
                report = self._minimal_report()
                report["run_id"] = run_id
                barrier.wait()
                try:
                    probe.write_report_artifacts(report, jp, mp, manifest)
                    return "published"
                except FileExistsError:
                    return "collision"

            with ThreadPoolExecutor(max_workers=2) as executor:
                outcomes = list(executor.map(publish, ("run-a", "run-b")))
            self.assertEqual(outcomes.count("published"), 1)
            self.assertEqual(outcomes.count("collision"), 1)
            self.assertTrue(probe.verify_report_manifest(manifest)["valid"])
            self.assertEqual(list(root.glob("*.tmp")), [])

    def test_output_directory_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "real"
            target.mkdir()
            link = root / "link"
            link.symlink_to(target, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "output_directory_symlink_not_allowed"):
                probe.prepare_output_directory(link)

    @staticmethod
    def _minimal_report():
        return {
            "probe_version": "3.1",
            "run_id": "test-run",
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
            "gold_history": {},
        }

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
