#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
MT5 INTELLIGENCE - READ-ONLY DIAGNOSTIC PROBE
Version: 3.1

Purpose:
- Inspect the connected MetaTrader 5 terminal and account safely.
- Enumerate broker symbols and distinguish server availability from Market Watch visibility.
- Classify instruments using symbol metadata (not name substring alone).
- Read ticks only for symbols already visible in Market Watch.
- Read OHLC history only for visible XAU instruments unless explicitly configured otherwise.
- Produce detailed JSON and Markdown reports.

Safety:
- Does NOT submit, modify, or close orders.
- Does NOT call trading functions.
- Does NOT select hidden symbols or change Market Watch.
- Does NOT request or print account passwords.
- Masks account login in reports.
"""

from __future__ import annotations

import argparse
import json
import math
import numbers
import os
import platform
import hashlib
import uuid
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import MetaTrader5 as mt5
except Exception as exc:
    print("ERROR: Cannot import MetaTrader5 package:", type(exc).__name__)
    raise SystemExit(2)


SCRIPT_VERSION = "3.1"
TIMEFRAMES = {
    "W1": (mt5.TIMEFRAME_W1, 7 * 24 * 60 * 60),
    "H4": (mt5.TIMEFRAME_H4, 4 * 60 * 60),
    "H2": (mt5.TIMEFRAME_H2, 2 * 60 * 60),
    "H1": (mt5.TIMEFRAME_H1, 60 * 60),
    "M15": (mt5.TIMEFRAME_M15, 15 * 60),
}
HISTORY_REQUESTS = [1000, 10000, 100000, 300000]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (str, bool)):
        return value
    if isinstance(value, numbers.Integral):
        return int(value)
    if isinstance(value, numbers.Real):
        number = float(value)
        return number if math.isfinite(number) else None
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    if hasattr(value, "_asdict"):
        return json_safe(value._asdict())
    return f"<{type(value).__name__}>"


def safe_error(value: Any) -> dict[str, Any]:
    """Keep MT5 error codes while avoiding uncontrolled exception/path disclosure."""
    try:
        parts = tuple(value)
        code = int(parts[0]) if parts else None
        return {"code": code}
    except Exception:
        return {"code": None}


def safe_exception(exc: BaseException) -> dict[str, str]:
    return {"type": type(exc).__name__}


def mask_login(login: Any) -> str | None:
    if login is None:
        return None
    s = str(login)
    if len(s) <= 4:
        return "*" * len(s)
    return "*" * (len(s) - 4) + s[-4:]


def object_dict(obj: Any, fields: list[str] | None = None) -> dict[str, Any]:
    if obj is None:
        return {}
    try:
        raw = obj._asdict()
    except Exception as exc:
        return {"_serialization_error": type(exc).__name__}
    if fields is not None:
        raw = {k: raw.get(k) for k in fields if k in raw}
    return json_safe(raw)


def classify_symbol(info: Any) -> str:
    """Conservative metadata-based classification; does not infer from ticker text alone."""
    d = object_dict(info)
    desc = str(d.get("description") or "").lower()
    path = str(d.get("path") or "").lower()
    base = str(d.get("currency_base") or "").upper()
    profit = str(d.get("currency_profit") or "").upper()
    calc = str(d.get("trade_calc_mode") or "").lower()

    # Classify spot metals conservatively. Do not mistake share names such as
    # Goldman Sachs (GS) or gold-backed ETFs (GLD) for broker spot-metal symbols.
    if base == "XAU" and ("metals" in path or "gold" in desc):
        return "precious_metal_gold"
    if base == "XAG" and ("metals" in path or "silver" in desc):
        return "precious_metal_silver"
    if "shares" in path or "equities" in path:
        return "equity"
    if any(x in path for x in ("crypto", "cryptocurrency")) or any(
        x in desc for x in ("bitcoin", "ethereum", "crypto", "solana")
    ):
        return "crypto_candidate"
    if "index" in path or "indices" in path or "index" in desc:
        return "index"
    if base and profit and len(base) == 3 and len(profit) == 3 and base != profit:
        return "currency_or_cfd_pair"
    if any(x in path for x in ("forex", "currencies")):
        return "currency_or_cfd_pair"
    if any(x in path for x in ("stock", "shares", "equities")):
        return "equity"
    if any(x in path for x in ("energy", "oil", "gas")) or any(
        x in desc for x in ("crude", "natural gas", "brent", "wti")
    ):
        return "energy"
    if "bond" in path or "bond" in desc:
        return "bond"
    return "other_or_unclassified"


def symbol_snapshot(info: Any) -> dict[str, Any]:
    # Explicit public-report allowlist: omit broker-specific descriptions, paths,
    # ISINs, contract details and other potentially identifying metadata.
    fields = [
        "name", "currency_base", "currency_profit", "digits", "point",
        "spread", "visible", "trade_mode"
    ]
    d = object_dict(info, fields)
    d["classification"] = classify_symbol(info)
    return d


def strict_integer(value: Any) -> int:
    """Accept integral numeric scalars only; never truncate floats or parse strings."""
    if isinstance(value, bool) or not isinstance(value, numbers.Integral):
        raise ValueError("non_integral_value")
    return int(value)


def strict_real(value: Any) -> float:
    """Accept finite real numeric scalars only; reject bools and numeric strings."""
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise ValueError("non_real_value")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("non_finite_real_value")
    return result


def valid_epoch_seconds(value: Any) -> bool:
    try:
        return strict_integer(value) > 0
    except (TypeError, ValueError, OverflowError):
        return False


def analyze_rates(rates: Any, timeframe_seconds: int) -> dict[str, Any]:
    if rates is None:
        return {"returned": 0, "response_status": "api_error", "error": safe_error(mt5.last_error())}
    if len(rates) == 0:
        return {"returned": 0, "response_status": "empty_successful_response", "rejected_rows": 0}
    rows = []
    rejected_rows = 0
    rejection_reasons: dict[str, int] = {}
    for r in rates:
        try:
            row = {
                "time": strict_integer(r["time"]),
                "open": strict_real(r["open"]),
                "high": strict_real(r["high"]),
                "low": strict_real(r["low"]),
                "close": strict_real(r["close"]),
                "tick_volume": strict_integer(r["tick_volume"]),
                "spread": strict_integer(r["spread"]),
                "real_volume": strict_integer(r["real_volume"]),
            }
            prices = (row["open"], row["high"], row["low"], row["close"])
            reason = None
            if row["time"] <= 0:
                reason = "invalid_timestamp"
            elif not all(math.isfinite(v) and v > 0 for v in prices):
                reason = "invalid_price"
            elif row["high"] < max(row["open"], row["close"], row["low"]):
                reason = "ohlc_high_invariant"
            elif row["low"] > min(row["open"], row["close"], row["high"]):
                reason = "ohlc_low_invariant"
            elif min(row["tick_volume"], row["spread"], row["real_volume"]) < 0:
                reason = "negative_volume_or_spread"
            if reason:
                rejected_rows += 1
                rejection_reasons[reason] = rejection_reasons.get(reason, 0) + 1
                continue
            rows.append(row)
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            rejected_rows += 1
            reason = str(exc) if str(exc) in {
                "non_integral_value", "non_real_value", "non_finite_real_value"
            } else "malformed_or_non_integral_field"
            rejection_reasons[reason] = rejection_reasons.get(reason, 0) + 1
    times = [x["time"] for x in rows]
    duplicates = len(times) - len(set(times))
    out_of_order = sum(1 for i in range(1, len(times)) if times[i] < times[i - 1])
    # OHLC invariant violations are rejected above; accepted rows cannot be anomalous.
    anomalies: list[dict[str, Any]] = []

    gaps = []
    for i in range(1, len(times)):
        delta = times[i] - times[i - 1]
        if delta > timeframe_seconds:
            gaps.append({
                "from_epoch_seconds": times[i - 1],
                "to_epoch_seconds": times[i],
                "seconds": delta,
                "expected_seconds": timeframe_seconds,
                "excess_seconds": delta - timeframe_seconds,
            })

    zero_tick = sum(1 for r in rows if r["tick_volume"] == 0)
    first_time = times[0] if times else None
    last_time = times[-1] if times else None
    return {
        "returned": len(rows),
        "response_status": "populated" if rows else "all_rows_rejected",
        "rejected_rows": rejected_rows,
        "rejection_reasons": dict(sorted(rejection_reasons.items())),
        "time_basis": "raw MT5 epoch seconds; UTC interpretation not asserted",
        "duplicates": duplicates,
        "out_of_order": out_of_order,
        "ohlc_anomaly_count": len(anomalies),
        "ohlc_anomalies_sample": anomalies[:20],
        "zero_tick_volume_count": zero_tick,
        "gap_count": len(gaps),
        "largest_gap_seconds": max((g["seconds"] for g in gaps), default=0),
        "gap_samples": gaps[:20],
        "first_bar_epoch_seconds": first_time,
        "last_bar_epoch_seconds": last_time,
        "last_bar_closed_status": "undetermined_time_basis_unverified",
        "first_bar": rows[0] if rows else None,
        "last_bar": rows[-1] if rows else None,
    }


def fetch_history(symbol: str, tf_name: str, tf_value: int, tf_seconds: int) -> dict[str, Any]:
    results: dict[str, Any] = {}
    for count in HISTORY_REQUESTS:
        try:
            rates = mt5.copy_rates_from_pos(symbol, tf_value, 0, count)
            results[str(count)] = analyze_rates(rates, tf_seconds)
            results[str(count)]["requested"] = count
            results[str(count)]["api_last_error"] = safe_error(mt5.last_error())
        except Exception as exc:
            results[str(count)] = {
                "requested": count,
                "exception": safe_exception(exc),
            }
    return results


def build_markdown(report: dict[str, Any]) -> str:
    lines = []
    lines.append("# MT5 INTELLIGENCE — READ-ONLY PROBE REPORT")
    lines.append("")
    lines.append(f"- Probe version: `{report['probe_version']}`")
    lines.append(f"- Generated UTC: `{report['generated_utc']}`")
    lines.append(f"- Overall status: **{report['status']}**")
    lines.append(f"- Errors: **{len(report['errors'])}**")
    lines.append("")
    lines.append("## 1. Safety and execution")
    safety = report["execution_safety"]
    lines += [
        f"- Read-only mode: `{safety['read_only']}`",
        f"- Orders submitted: `{safety['orders_submitted']}`",
        f"- Trading functions called: `{safety['trade_functions_called']}`",
        f"- Hidden symbols selected: `{safety['hidden_symbols_selected']}`",
        f"- Market Watch changed by probe: `{safety['market_watch_changed']}`",
        f"- Safety evidence level: `{safety.get('evidence_level', 'unspecified')}`",
        ""
    ]
    lines.append("## 2. Environment and terminal")
    for k, v in report["environment"].items():
        lines.append(f"- {k}: `{v}`")
    lines.append("")
    lines.append("## 3. Account summary (sensitive fields masked/omitted)")
    for k, v in report.get("account_summary", {}).items():
        lines.append(f"- {k}: `{v}`")
    lines.append("")
    lines.append("## 4. Broker symbol universe")
    lines.append(f"- Total symbols returned by `symbols_get`: **{report['symbol_counts']['total']}**")
    lines.append(f"- Visible in Market Watch at probe start: **{report['symbol_counts']['visible']}**")
    lines.append(f"- Not visible in Market Watch: **{report['symbol_counts']['not_visible']}**")
    lines.append(f"- Inventory response: `{report.get('symbol_inventory_status', 'n/a')}`")
    lines.append("")
    lines.append("### Classification counts")
    for k, v in report["classification_counts"].items():
        lines.append(f"- {k}: {v}")
    lines.append("")
    lines.append("### Gold candidates (metadata-based)")
    if report["gold_candidates"]:
        for item in report["gold_candidates"]:
            lines.append(
                f"- `{item['name']}` | visible={item['visible']} | "
                f"digits={item.get('digits')} | trade_mode={item.get('trade_mode')}"
            )
    else:
        lines.append("- No gold instrument identified from metadata.")
    lines.append("")
    lines.append("### Other instrument examples")
    for item in report["instrument_examples"]:
        lines.append(
            f"- `{item.get('name')}` — {item.get('classification')} — "
            f"visible={item.get('visible')} — base={item.get('currency_base')} / "
            f"profit={item.get('currency_profit')}"
        )
    lines.append("")
    lines.append("## 5. Tick checks")
    for name, item in report["tick_results"].items():
        lines.append(f"### `{name}`")
        lines.append(f"- Status: `{item.get('status')}`")
        if item.get("tick"):
            t = item["tick"]
            lines.append(
                f"- bid={t.get('bid')} ask={t.get('ask')} "
                f"time_epoch_seconds={t.get('time')}"
            )
        if item.get("reason"):
            lines.append(f"- Reason: {item['reason']}")
        if item.get("last_error") is not None:
            lines.append(f"- MT5 last_error: `{item['last_error']}`")
    lines.append("")
    lines.append("## 6. Gold history checks")
    for symbol, sym_data in report["gold_history"].items():
        lines.append(f"### `{symbol}`")
        lines.append(f"- Visible at start: `{sym_data['visible']}`")
        for tf, tf_data in sym_data.get("timeframes", {}).items():
            lines.append(f"#### {tf}")
            for req, result in tf_data.get("requests", {}).items():
                lines.append(
                    f"- Requested {req}: returned {result.get('returned', 0)}; "
                    f"duplicates={result.get('duplicates', 'n/a')}; "
                    f"out_of_order={result.get('out_of_order', 'n/a')}; "
                    f"OHLC anomalies={result.get('ohlc_anomaly_count', 'n/a')}; "
                    f"gaps={result.get('gap_count', 'n/a')}; "
                    f"last bar closed status={result.get('last_bar_closed_status', 'n/a')}; "
                    f"rejected={result.get('rejected_rows', 'n/a')}"
                )
            comp = tf_data.get("api_comparison", {})
            lines.append(
                f"- API comparison status: `{comp.get('status', 'n/a')}`; "
                f"note={comp.get('note', 'n/a')}"
            )
    lines.append("")
    lines.append("## 7. Errors and warnings")
    if report["errors"]:
        for e in report["errors"]:
            detail = e.get("message", e.get("reason"))
            lines.append(f"- **ERROR** `{e.get('stage')}`: {detail}")
    else:
        lines.append("- No fatal probe errors recorded.")
    if report["warnings"]:
        for w in report["warnings"]:
            lines.append(f"- **WARNING** {w}")
    lines.append("")
    lines.append("## 8. Interpretation limits")
    lines += [
        "- A symbol returned by `symbols_get` is present in the broker's symbol universe; this alone does not prove the account can trade it.",
        "- `visible=true` means it was visible in Market Watch at probe time; it does not prove trading permission.",
        "- Tick/history retrieval proves data was returned at probe time, not that an instrument is currently tradable.",
        "- Gaps may represent sessions, weekends, holidays, or missing data. They are not automatically data corruption.",
        "- A likely-forming final candle must not be treated as a closed candle for confirmed structure signals.",
        "- This probe intentionally does not select hidden symbols. Hidden-symbol data availability remains untested.",
        "- The history counts are observations, not proof of the broker's absolute historical-data limit.",
        ""
    ]
    return "\n".join(lines)


def write_report_artifacts(
    report: dict[str, Any],
    json_path: Path,
    md_path: Path,
    manifest_path: Path,
) -> dict[str, str]:
    """Publish a JSON/Markdown pair; the manifest is the only commit marker."""
    json_tmp = json_path.with_suffix(json_path.suffix + ".tmp")
    md_tmp = md_path.with_suffix(md_path.suffix + ".tmp")
    manifest_tmp = manifest_path.with_suffix(manifest_path.suffix + ".tmp")
    try:
        payload = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        json_tmp.write_text(payload, encoding="utf-8")
        md_tmp.write_text(build_markdown(report), encoding="utf-8")
        os.replace(json_tmp, json_path)
        os.replace(md_tmp, md_path)

        manifest = {
            "schema": "mt5_probe_artifact_manifest/1",
            "json_file": json_path.name,
            "json_sha256": hashlib.sha256(json_path.read_bytes()).hexdigest(),
            "markdown_file": md_path.name,
            "markdown_sha256": hashlib.sha256(md_path.read_bytes()).hexdigest(),
        }
        manifest_tmp.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        os.replace(manifest_tmp, manifest_path)
        return manifest
    except Exception:
        for tmp_path in (json_tmp, md_tmp, manifest_tmp):
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only detailed MT5 diagnostic probe")
    parser.add_argument("--terminal", default=r"C:\Program Files\MetaTrader 5\terminal64.exe",
                        help="Full path to terminal64.exe")
    parser.add_argument("--output-dir", default=str(Path.home() / "reports"),
                        help="Directory for JSON and Markdown reports")
    parser.add_argument("--history-symbol", action="append", default=[],
                        help="Explicit symbol name to inspect for history, e.g. XAUUSD. Can be repeated. "
                             "Only inspected if already visible; never auto-selects it.")
    args = parser.parse_args()

    output_dir = Path(args.output_dir).expanduser()
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print("Could not prepare report directory:", type(exc).__name__)
        return 4
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f") + "_" + uuid.uuid4().hex[:8]
    json_path = output_dir / f"mt5_probe_v3_{stamp}.json"
    md_path = output_dir / f"mt5_probe_v3_{stamp}.md"
    manifest_path = output_dir / f"mt5_probe_v3_{stamp}.manifest.json"

    report: dict[str, Any] = {
        "schema": "mt5_intelligence_readonly_probe/3.1",
        "probe_version": SCRIPT_VERSION,
        "generated_utc": utc_now(),
        "status": "STARTED",
        "environment": {
            "os": platform.platform(),
            "python": sys.version,
            "mt5_package_version": getattr(mt5, "__version__", "unknown"),
        },
        "terminal": {},
        "account_summary": {},
        "symbol_counts": {"total": 0, "visible": 0, "not_visible": 0},
        "classification_counts": {},
        "gold_candidates": [],
        "instrument_examples": [],
        "tick_results": {},
        "gold_history": {},
        "errors": [],
        "warnings": [],
        "execution_safety": {
            "read_only": True,
            "orders_submitted": False,
            "trade_functions_called": False,
            "hidden_symbols_selected": False,
            "market_watch_changed": False,
            "password_requested": False,
            "evidence_level": "probe_source_assertion_only; not an independent runtime attestation",
        },
    }

    initialized = False
    return_code = 3
    try:
        ok = mt5.initialize(path=args.terminal)
        if not ok:
            report["errors"].append({
                "stage": "initialize",
                "message": safe_error(mt5.last_error())
            })
            report["status"] = "FAILED_INITIALIZE"
            return_code = 2
        else:
            initialized = True
            report["terminal"]["initialize"] = True
            report["terminal"]["last_error_after_initialize"] = safe_error(mt5.last_error())

            terminal = mt5.terminal_info()
            version = mt5.version()
            # Keep operational fields only; omit local filesystem paths from shareable reports.
            if terminal is None:
                report["errors"].append({"stage": "terminal_info", "reason": "no_data_returned", "last_error": safe_error(mt5.last_error())})
                report["terminal"]["info"] = {}
            else:
                terminal_fields = object_dict(terminal, [
                    "connected", "trade_allowed", "tradeapi_disabled", "dlls_allowed",
                    "community_account", "community_connection", "build", "maxbars",
                    "codepage", "ping_last", "language", "retransmission"
                ])
                if "_serialization_error" in terminal_fields:
                    report["errors"].append({
                        "stage": "terminal_info_serialization",
                        "reason": {"type": terminal_fields["_serialization_error"]},
                    })
                    report["terminal"]["info"] = {}
                else:
                    report["terminal"]["info"] = terminal_fields
            if version is None:
                report["errors"].append({"stage": "version", "reason": "no_data_returned", "last_error": safe_error(mt5.last_error())})
            report["terminal"]["version"] = json_safe(version)

            account = mt5.account_info()
            if account is not None:
                a = object_dict(account)
                if "_serialization_error" in a:
                    report["errors"].append({
                        "stage": "account_info_serialization",
                        "reason": {"type": a["_serialization_error"]},
                    })
                    report["account_summary"] = {
                        "available": False,
                        "reason": "serialization_failed",
                    }
                else:
                    report["account_summary"] = {
                        "available": True,
                        "login_masked": mask_login(a.get("login")),
                        "currency": a.get("currency"),
                        "trade_mode": a.get("trade_mode"),
                        "account_trade_allowed": a.get("trade_allowed"),
                        "account_trade_expert": a.get("trade_expert"),
                    }
            else:
                report["account_summary"] = {
                    "available": False,
                    "last_error": safe_error(mt5.last_error())
                }
                report["warnings"].append(
                    "account_info returned no data; account state is unavailable."
                )

            all_symbols = mt5.symbols_get()
            symbols_api_error = all_symbols is None
            if all_symbols is None:
                report["errors"].append({
                    "stage": "symbols_get",
                    "message": safe_error(mt5.last_error())
                })
                all_symbols = []

            snapshots = []
            for info in all_symbols:
                s = symbol_snapshot(info)
                if "_serialization_error" in s:
                    report["errors"].append({
                        "stage": "symbol_info_serialization",
                        "reason": {"type": s["_serialization_error"]},
                    })
                    continue
                snapshots.append(s)

            visible_symbols = {s["name"] for s in snapshots if s.get("visible") is True}
            all_names = {s["name"] for s in snapshots if s.get("name")}
            report["symbol_counts"] = {
                "total": len(snapshots),
                "visible": len(visible_symbols),
                "not_visible": len(all_names - visible_symbols),
            }

            counts: dict[str, int] = {}
            for s in snapshots:
                cat = s["classification"]
                counts[cat] = counts.get(cat, 0) + 1
            report["classification_counts"] = dict(sorted(counts.items()))

            gold = [s for s in snapshots if s["classification"] == "precious_metal_gold"]
            report["gold_candidates"] = [
                {
                    "name": s.get("name"),
                    "visible": s.get("visible"),
                    "currency_base": s.get("currency_base"),
                    "currency_profit": s.get("currency_profit"),
                    "digits": s.get("digits"),
                    "trade_mode": s.get("trade_mode"),
                } for s in gold
            ]

            examples = []
            for category in ("currency_or_cfd_pair", "crypto_candidate", "index", "equity", "energy", "other_or_unclassified"):
                matches = [s for s in snapshots if s["classification"] == category]
                examples.extend(matches[:8])
            report["instrument_examples"] = [
                {
                    "name": s.get("name"),
                    "classification": s.get("classification"),
                    "visible": s.get("visible"),
                    "currency_base": s.get("currency_base"),
                    "currency_profit": s.get("currency_profit"),
                    "trade_mode": s.get("trade_mode"),
                } for s in examples
            ]

            # Tick reads: visible symbols only. No symbol_select() call is made.
            for s in snapshots:
                name = s.get("name")
                if not name:
                    continue
                if s.get("visible") is not True:
                    continue
                try:
                    tick = mt5.symbol_info_tick(name)
                    if tick is None:
                        report["tick_results"][name] = {
                            "status": "NO_TICK_RETURNED",
                            "tick": {},
                            "last_error": safe_error(mt5.last_error()),
                        }
                    else:
                        td = object_dict(tick, ["time", "time_msc", "bid", "ask", "last", "volume", "volume_real", "flags"])
                        if "_serialization_error" in td:
                            report["tick_results"][name] = {
                                "status": "TICK_SERIALIZATION_ERROR",
                                "reason": {"type": td["_serialization_error"]},
                            }
                            continue
                        tick_time = td.get("time")
                        bid = td.get("bid")
                        ask = td.get("ask")
                        timestamp_ok = valid_epoch_seconds(tick_time)
                        try:
                            bid_value = strict_real(bid)
                            bid_ok = bid_value > 0
                        except (TypeError, ValueError, OverflowError):
                            bid_value = None
                            bid_ok = False
                        try:
                            ask_value = strict_real(ask)
                            ask_ok = ask_value > 0
                        except (TypeError, ValueError, OverflowError):
                            ask_value = None
                            ask_ok = False
                        spread_ok = (
                            bid_ok and ask_ok and ask_value >= bid_value
                        )
                        tick_status = "TICK_OK" if timestamp_ok and spread_ok else "TICK_RETURNED_BUT_INVALID"
                        report["tick_results"][name] = {
                            "status": tick_status,
                            "tick": td,
                            "time_epoch_seconds": tick_time,
                            "time_utc_interpretation": "not_asserted",
                            "validation": {
                                "positive_finite_timestamp": timestamp_ok,
                                "positive_finite_bid": bid_ok,
                                "positive_finite_ask": ask_ok,
                                "ask_not_below_bid": spread_ok,
                            },
                        }
                except Exception as exc:
                    report["tick_results"][name] = {
                        "status": "EXCEPTION",
                        "reason": safe_exception(exc),
                    }

            # History target list: all visible gold symbols plus explicit visible symbols.
            requested_history_names = set(args.history_symbol)
            history_targets = sorted(
                {s["name"] for s in gold if s.get("visible") is True}
                | {n for n in requested_history_names if n in visible_symbols}
            )
            for hidden_name in sorted(requested_history_names - visible_symbols):
                report["warnings"].append(
                    f"Requested history symbol {hidden_name!r} is not visible; skipped to preserve Market Watch."
                )

            for symbol in history_targets:
                symbol_result: dict[str, Any] = {
                    "visible": True,
                    "timeframes": {},
                }
                for tf_name, (tf_value, tf_seconds) in TIMEFRAMES.items():
                    requests = fetch_history(symbol, tf_name, tf_value, tf_seconds)
                    symbol_result["timeframes"][tf_name] = {
                        "requests": requests,
                        "api_comparison": {
                            "status": "not_run_time_basis_unverified",
                            "note": "Cross-API datetime comparison is deferred until the project confirms the timestamp mapping contract."
                        },
                    }
                    for requested_count, result in requests.items():
                        if "exception" in result or "error" in result:
                            report["errors"].append({
                                "stage": "history",
                                "symbol": symbol,
                                "timeframe": tf_name,
                                "requested": requested_count,
                                "reason": result.get("exception", result.get("error")),
                            })
                        elif result.get("response_status") == "empty_successful_response":
                            report["warnings"].append(
                                f"History API returned an empty successful response for {symbol}/{tf_name}/{requested_count}."
                            )
                        elif result.get("response_status") == "all_rows_rejected":
                            report["warnings"].append(
                                f"All returned history rows were rejected for {symbol}/{tf_name}/{requested_count}."
                            )
                report["gold_history"][symbol] = symbol_result

            # Store the complete metadata inventory in JSON for auditability.
            report["all_symbol_metadata"] = snapshots
            report["symbol_inventory_status"] = (
                "api_error" if symbols_api_error else
                "empty_successful_response" if not snapshots else "populated"
            )
            if not symbols_api_error and not snapshots:
                report["warnings"].append(
                    "symbols_get returned an empty successful response."
                )
            report["status"] = "COMPLETED_WITH_ERRORS" if report["errors"] else "COMPLETED"
            return_code = 1 if report["errors"] else 0

    except Exception as exc:
        report["errors"].append({
            "stage": "unexpected_exception",
            "message": safe_exception(exc),
        })
        report["status"] = "FAILED_WITH_EXCEPTION"
        return_code = 3
    finally:
        if initialized:
            try:
                mt5.shutdown()
                report["terminal"]["shutdown_called"] = True
            except Exception as exc:
                report["errors"].append({
                    "stage": "shutdown",
                    "reason": safe_exception(exc),
                })
                report["status"] = "COMPLETED_WITH_ERRORS"
                return_code = max(return_code, 1)

        if report["warnings"] and report["status"] == "COMPLETED":
            report["status"] = "COMPLETED_WITH_WARNINGS"
        report["completed_utc"] = utc_now()
        try:
            write_report_artifacts(report, json_path, md_path, manifest_path)
            print("\nMT5 INTELLIGENCE — READ-ONLY PROBE v3.1")
            print("Status:", report["status"])
            print("Symbols:", report["symbol_counts"])
            print("Gold candidates:", [x["name"] for x in report["gold_candidates"]])
            print("History symbols:", list(report["gold_history"].keys()))
            print("Errors:", len(report["errors"]))
            print("JSON:", json_path)
            print("Markdown:", md_path)
            print("Manifest:", manifest_path)
            print("Orders submitted: False")
            print("Trading functions called: False")
            print("Market Watch changed: False")
        except Exception as exc:
            for tmp_path in (json_path.with_suffix(json_path.suffix + ".tmp"),
                             md_path.with_suffix(md_path.suffix + ".tmp"),
                             manifest_path.with_suffix(manifest_path.suffix + ".tmp")):
                try:
                    tmp_path.unlink(missing_ok=True)
                except OSError:
                    pass
            print("Could not write report files:", type(exc).__name__)
            return_code = 4

    return return_code


if __name__ == "__main__":
    raise SystemExit(main())
