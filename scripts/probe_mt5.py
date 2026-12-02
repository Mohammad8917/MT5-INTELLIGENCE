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
- Omits account identifiers and account-specific settings from reports.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import numbers
import os
import platform
import re
import stat
import sys
import tempfile
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

try:
    import MetaTrader5 as mt5
except Exception as exc:  # noqa: BLE001 - sanitize all import-time binding failures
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
    return datetime.now(UTC).isoformat()


def prepare_output_directory(path: str | Path) -> Path:
    requested = Path(path).expanduser()
    requested.mkdir(parents=True, exist_ok=True, mode=0o700)
    if requested.is_symlink():
        raise ValueError("output_directory_symlink_not_allowed")
    resolved = requested.resolve(strict=True)
    if not resolved.is_dir():
        raise NotADirectoryError("output_directory_not_directory")
    return resolved


def output_directory_security(path: Path) -> str:
    if os.name == "nt":
        return "windows_acl_inherited_not_verified"
    mode = stat.S_IMODE(path.stat().st_mode)
    return "private" if mode & 0o077 == 0 else "directory_permissions_not_private"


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
    except Exception:  # noqa: BLE001 - malformed MT5 error objects must fail closed
        return {"code": None}


def safe_exception(exc: BaseException) -> dict[str, str]:
    return {"type": type(exc).__name__}


def object_dict(obj: Any, fields: list[str] | None = None) -> dict[str, Any]:
    if obj is None:
        return {}
    try:
        raw = obj._asdict()
    except Exception as exc:  # noqa: BLE001 - sanitize arbitrary MT5 record failures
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
        "name", "digits", "point", "visible"
    ]
    d = object_dict(info, fields)
    d["classification"] = classify_symbol(info)
    return d


def strict_integer(value: Any) -> int:
    """Accept integral numeric scalars only; never truncate floats or parse strings."""
    if isinstance(value, bool) or not isinstance(value, numbers.Integral):
        raise TypeError("non_integral_value")
    return int(value)


def strict_real(value: Any) -> float:
    """Accept finite real numeric scalars only; reject bools and numeric strings."""
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise TypeError("non_real_value")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("non_finite_real_value")
    return result


def valid_epoch_seconds(value: Any) -> bool:
    try:
        return strict_integer(value) > 0
    except (TypeError, ValueError, OverflowError):
        return False


KNOWN_TICK_FLAGS_MASK = 2 | 4 | 8 | 16 | 32 | 64


def validate_tick_data(tick: dict[str, Any]) -> tuple[dict[str, Any], dict[str, bool], list[str]]:
    """Validate MqlTick fields against their documented scalar types and ranges.

    Zero Last/volume values are valid for instruments that do not report trades.
    Bid/Ask positivity is deliberately not assumed for every instrument class.
    """
    normalized = dict(tick)
    validation: dict[str, bool] = {}
    reasons: list[str] = []

    integer_fields = {
        "time": (1, (1 << 63) - 1),
        "time_msc": (0, (1 << 63) - 1),
        "volume": (0, (1 << 64) - 1),
        "flags": (0, (1 << 32) - 1),
    }
    for field, (minimum, maximum) in integer_fields.items():
        try:
            value = strict_integer(tick[field])
            valid = minimum <= value <= maximum
            if valid:
                normalized[field] = value
        except (KeyError, TypeError, ValueError, OverflowError):
            valid = False
        validation[f"{field}_in_range_integer"] = valid
        if not valid:
            reasons.append(f"invalid_{field}")

    for field in ("bid", "ask", "last", "volume_real"):
        try:
            value = strict_real(tick[field])
            normalized[field] = value
            valid = field != "volume_real" or value >= 0
        except (KeyError, TypeError, ValueError, OverflowError):
            valid = False
        validation[f"{field}_finite_real"] = valid
        if not valid:
            reasons.append(f"invalid_{field}")

    validation["ask_not_below_bid"] = (
        validation["bid_finite_real"]
        and validation["ask_finite_real"]
        and normalized["ask"] >= normalized["bid"]
    )
    if not validation["ask_not_below_bid"]:
        reasons.append("ask_below_bid_or_unavailable")

    if validation["time_in_range_integer"] and validation["time_msc_in_range_integer"]:
        time_msc = normalized["time_msc"]
        validation["time_msc_matches_time"] = (
            time_msc == 0 or time_msc // 1000 == normalized["time"]
        )
    else:
        validation["time_msc_matches_time"] = False
    if not validation["time_msc_matches_time"]:
        reasons.append("time_msc_time_mismatch")

    if validation["flags_in_range_integer"]:
        normalized["unknown_flags_bits"] = normalized["flags"] & ~KNOWN_TICK_FLAGS_MASK
    return normalized, validation, reasons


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
            elif not all(math.isfinite(v) for v in prices):
                reason = "non_finite_price"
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
    chronological_rows = sorted(rows, key=lambda row: row["time"])
    chronological_times = [row["time"] for row in chronological_rows]
    # OHLC invariant violations are rejected above; accepted rows cannot be anomalous.
    anomalies: list[dict[str, Any]] = []

    gaps = []
    for i in range(1, len(chronological_times)):
        delta = chronological_times[i] - chronological_times[i - 1]
        if delta > timeframe_seconds:
            gaps.append({
                "from_epoch_seconds": chronological_times[i - 1],
                "to_epoch_seconds": chronological_times[i],
                "seconds": delta,
                "expected_seconds": timeframe_seconds,
                "excess_seconds": delta - timeframe_seconds,
            })

    zero_tick = sum(1 for r in rows if r["tick_volume"] == 0)
    first_time = chronological_times[0] if chronological_times else None
    last_time = chronological_times[-1] if chronological_times else None
    return {
        "returned": len(rows),
        "response_status": "populated" if rows else "all_rows_rejected",
        "rejected_rows": rejected_rows,
        "rejection_reasons": dict(sorted(rejection_reasons.items())),
        "time_basis": "raw MT5 epoch seconds; UTC interpretation not asserted",
        "duplicates": duplicates,
        "out_of_order": out_of_order,
        "received_order_chronological": out_of_order == 0,
        "ohlc_anomaly_count": len(anomalies),
        "ohlc_anomalies_sample": anomalies[:20],
        "zero_tick_volume_count": zero_tick,
        "gap_count": len(gaps),
        "largest_gap_seconds": max((g["seconds"] for g in gaps), default=0),
        "gap_samples": gaps[:20],
        "first_bar_epoch_seconds": first_time,
        "last_bar_epoch_seconds": last_time,
        "last_bar_closed_status": "undetermined_time_basis_unverified",
        "first_bar": chronological_rows[0] if chronological_rows else None,
        "last_bar": chronological_rows[-1] if chronological_rows else None,
    }


def fetch_history(symbol: str, tf_name: str, tf_value: int, tf_seconds: int) -> dict[str, Any]:
    results: dict[str, Any] = {}
    for count in HISTORY_REQUESTS:
        try:
            rates = mt5.copy_rates_from_pos(symbol, tf_value, 0, count)
            results[str(count)] = analyze_rates(rates, tf_seconds)
            results[str(count)]["requested"] = count
            results[str(count)]["api_last_error"] = safe_error(mt5.last_error())
        except Exception as exc:  # noqa: BLE001 - MT5 API exceptions are sanitized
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


def _write_fsynced_temp(directory: Path, final_name: str, payload: bytes) -> Path:
    fd, temp_name = tempfile.mkstemp(
        prefix=f".{final_name}.", suffix=".tmp", dir=str(directory)
    )
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        return temp_path
    except Exception:  # noqa: BLE001 - remove partial temp files for every write failure
        temp_path.unlink(missing_ok=True)
        raise


def _fsync_directory(directory: Path) -> str:
    if os.name == "nt":
        return "not_supported_on_windows"
    fd = os.open(str(directory), os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    return "completed"


def _safe_manifest_filename(value: Any) -> bool:
    return (
        isinstance(value, str)
        and bool(value)
        and value not in (".", "..")
        and "/" not in value
        and "\\" not in value
        and Path(value).name == value
    )


def verify_report_manifest(manifest_path: Path) -> dict[str, Any]:
    """Independently verify the manifest, artifact names, hashes and run identity."""
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ValueError("manifest_missing_or_symlink")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("manifest_unreadable") from exc
    if not isinstance(manifest, dict) or manifest.get("schema") != "mt5_probe_artifact_manifest/2":
        raise ValueError("manifest_schema_invalid")
    run_id = manifest.get("run_id")
    if not isinstance(run_id, str) or not run_id:
        raise ValueError("manifest_run_id_invalid")
    parent = manifest_path.parent.resolve(strict=True)
    verified: dict[str, Path] = {}
    for kind, filename_key, hash_key in (
        ("json", "json_file", "json_sha256"),
        ("markdown", "markdown_file", "markdown_sha256"),
    ):
        filename = manifest.get(filename_key)
        digest = manifest.get(hash_key)
        if not _safe_manifest_filename(filename):
            raise ValueError(f"{kind}_filename_invalid")
        if not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
            raise ValueError(f"{kind}_hash_invalid")
        artifact = parent / filename
        if artifact.is_symlink() or not artifact.is_file():
            raise ValueError(f"{kind}_artifact_missing_or_symlink")
        content = artifact.read_bytes()
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError(f"{kind}_hash_mismatch")
        verified[kind] = artifact
    try:
        report = json.loads(verified["json"].read_text(encoding="utf-8"))
        verified["markdown"].read_text(encoding="utf-8")
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("artifact_content_invalid") from exc
    if not isinstance(report, dict) or report.get("run_id") != run_id:
        raise ValueError("artifact_run_id_mismatch")
    return {"valid": True, "run_id": run_id, "json_file": verified["json"].name,
            "markdown_file": verified["markdown"].name}


def write_report_artifacts(
    report: dict[str, Any],
    json_path: Path,
    md_path: Path,
    manifest_path: Path,
) -> dict[str, Any]:
    """Publish a verified JSON/Markdown pair with unique temp files and a final marker.

    Each artifact is fsynced before publication. The manifest is written last.
    A consumer must call verify_report_manifest and ignore files without a valid marker.
    """
    parents = {p.parent.resolve(strict=True) for p in (json_path, md_path, manifest_path)}
    if len(parents) != 1:
        raise ValueError("artifact_paths_must_share_directory")
    directory = next(iter(parents))
    run_id = report.get("run_id")
    if not isinstance(run_id, str) or not run_id:
        raise ValueError("report_run_id_required")

    final_paths = (json_path, md_path, manifest_path)
    reserved: list[Path] = []
    temporary: list[Path] = []
    try:
        # O_EXCL prevents two writers from claiming the same final artifact names.
        for final_path in final_paths:
            fd = os.open(
                str(final_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600
            )
            os.close(fd)
            reserved.append(final_path)

        json_bytes = json.dumps(
            report, ensure_ascii=False, indent=2, allow_nan=False
        ).encode("utf-8")
        markdown_bytes = build_markdown(report).encode("utf-8")

        for final_path, payload in ((json_path, json_bytes), (md_path, markdown_bytes)):
            temp_path = _write_fsynced_temp(directory, final_path.name, payload)
            temporary.append(temp_path)
            os.replace(temp_path, final_path)
            temporary.remove(temp_path)

        directory_fsync = _fsync_directory(directory)
        manifest = {
            "schema": "mt5_probe_artifact_manifest/2",
            "run_id": run_id,
            "generated_utc": report.get("generated_utc"),
            "json_file": json_path.name,
            "json_sha256": hashlib.sha256(json_bytes).hexdigest(),
            "markdown_file": md_path.name,
            "markdown_sha256": hashlib.sha256(markdown_bytes).hexdigest(),
            "file_fsync": True,
            "directory_fsync": directory_fsync,
        }
        manifest_bytes = json.dumps(
            manifest, ensure_ascii=False, indent=2, allow_nan=False
        ).encode("utf-8")
        manifest_tmp = _write_fsynced_temp(directory, manifest_path.name, manifest_bytes)
        temporary.append(manifest_tmp)
        os.replace(manifest_tmp, manifest_path)
        temporary.remove(manifest_tmp)
        if directory_fsync == "completed":
            _fsync_directory(directory)
        return manifest
    except Exception:  # noqa: BLE001 - rollback partial artifact publication on every failure
        for path in temporary + reserved:
            try:
                path.unlink(missing_ok=True)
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

    try:
        output_dir = prepare_output_directory(args.output_dir)
    except (OSError, ValueError) as exc:
        print("Could not prepare report directory:", type(exc).__name__)
        return 4
    stamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S_%f") + "_" + uuid.uuid4().hex[:8]
    json_path = output_dir / f"mt5_probe_v3_{stamp}.json"
    md_path = output_dir / f"mt5_probe_v3_{stamp}.md"
    manifest_path = output_dir / f"mt5_probe_v3_{stamp}.manifest.json"

    report: dict[str, Any] = {
        "schema": "mt5_intelligence_readonly_probe/3.1",
        "probe_version": SCRIPT_VERSION,
        "run_id": stamp,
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
            "artifact_directory_permissions": output_directory_security(output_dir),
        },
    }

    if report["execution_safety"]["artifact_directory_permissions"] != "private":
        report["warnings"].append(
            "Artifact directory access is not proven private on this platform or path."
        )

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
                    "connected", "build", "maxbars"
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
                    # Account identifiers and account-specific settings are omitted
                    # until SEC-001's data-classification policy is approved.
                    report["account_summary"] = {"available": True}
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
                    "digits": s.get("digits"),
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
                    # Only allowlisted public instrument identifiers are reported.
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
                        report["warnings"].append(
                            f"Tick API returned no data for visible symbol {name}."
                        )
                    else:
                        td = object_dict(tick, ["time", "time_msc", "bid", "ask", "last", "volume", "volume_real", "flags"])
                        if "_serialization_error" in td:
                            report["tick_results"][name] = {
                                "status": "TICK_SERIALIZATION_ERROR",
                                "reason": {"type": td["_serialization_error"]},
                            }
                            report["errors"].append({
                                "stage": "tick_serialization",
                                "symbol": name,
                                "reason": {"type": td["_serialization_error"]},
                            })
                            continue
                        normalized_tick, validation, reasons = validate_tick_data(td)
                        tick_status = (
                            "TICK_OK" if all(validation.values())
                            else "TICK_RETURNED_BUT_INVALID"
                        )
                        report["tick_results"][name] = {
                            "status": tick_status,
                            "tick": normalized_tick,
                            "time_epoch_seconds": normalized_tick.get("time"),
                            "time_utc_interpretation": "not_asserted",
                            "validation": validation,
                            "validation_errors": reasons,
                        }
                        if tick_status != "TICK_OK":
                            report["errors"].append({
                                "stage": "tick_validation",
                                "symbol": name,
                                "reason": {"failed_checks": reasons},
                            })
                except Exception as exc:  # noqa: BLE001 - sanitize arbitrary MT5 tick failures
                    report["tick_results"][name] = {
                        "status": "EXCEPTION",
                        "reason": safe_exception(exc),
                    }
                    report["errors"].append({
                        "stage": "tick_exception",
                        "symbol": name,
                        "reason": safe_exception(exc),
                    })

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
                            report["errors"].append({
                                "stage": "history_all_rows_rejected",
                                "symbol": symbol,
                                "timeframe": tf_name,
                                "requested": requested_count,
                                "rejected_rows": result.get("rejected_rows", 0),
                                "reason": result.get("rejection_reasons", {}),
                            })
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
            if snapshots and not visible_symbols:
                report["warnings"].append(
                    "No symbols were visible in Market Watch; no Tick or history data was inspected."
                )
            report["status"] = "COMPLETED_WITH_ERRORS" if report["errors"] else "COMPLETED"
            return_code = 1 if report["errors"] else 0

    except Exception as exc:  # noqa: BLE001 - final fail-closed boundary; only type is reported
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
            except Exception as exc:  # noqa: BLE001 - sanitize arbitrary MT5 shutdown failures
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
            print("Gold candidate count:", len(report["gold_candidates"]))
            print("History symbol count:", len(report["gold_history"]))
            print("Errors:", len(report["errors"]))
            print("Artifacts: written; filesystem paths and instrument identifiers omitted")
            print("Orders submitted: False")
            print("Trading functions called: False")
            print("Market Watch changed: False")
        except Exception as exc:  # noqa: BLE001 - filesystem/serialization failures are sanitized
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
