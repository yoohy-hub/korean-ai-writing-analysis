"""Verify text measurement and scoped statistical reproduction in one command.

Defaults to the sibling release package and its distributed text input. An
existing output directory is never reused. Manual error/coding decisions are
preserved; their substantive validity is not assessed by numerical agreement.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
import pandas as pd

TEXT_KEYS = ["participant_id", "task_id", "genre", "version"]
SOURCE_KEYS = ["participant_id", "task_id", "genre"]
AUTOMATED = ["characters", "eojeols", "sentences", "mattr20",
             "mean_sentence_length", "predicates_per_sentence"]
SOURCE_MEASURES = ["retention_ra", "borrowing_rb", "novelty_nc", "proximity_p",
                   "a_unique_bigrams", "b_unique_bigrams", "c_bigrams",
                   "a_retained_bigrams", "b_borrowed_bigrams", "c_new_bigrams"]
MANUAL = ["manual_error_count", "manual_errors_per_100_eojeols"]
CSV_INPUTS = ["text_metrics.csv", "source_metrics.csv", "meaning_codes.csv"]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compare(got_path: Path, ref_path: Path, keys: list[str], columns: list[str]) -> dict:
    got = pd.read_csv(got_path, encoding="utf-8-sig").set_index(keys).sort_index()
    ref = pd.read_csv(ref_path, encoding="utf-8-sig").set_index(keys).sort_index()
    if not got.index.is_unique or not ref.index.is_unique or not got.index.equals(ref.index):
        raise ValueError("Measurement row keys do not match the distributed reference")
    detail = []
    for column in columns:
        a = pd.to_numeric(got[column], errors="raise").to_numpy(dtype=float)
        b = pd.to_numeric(ref[column], errors="raise").to_numpy(dtype=float)
        exact = (a == b) | (np.isnan(a) & np.isnan(b))
        close = np.isclose(a, b, rtol=1e-12, atol=1e-12, equal_nan=True)
        finite = np.isfinite(a) & np.isfinite(b)
        delta = float(np.max(np.abs(a[finite] - b[finite]))) if finite.any() else 0.0
        detail.append({"column": column, "cells": len(a),
                       "exact_differences": int((~exact).sum()),
                       "differences_beyond_serialization_tolerance": int((~close).sum()),
                       "max_absolute_difference": delta})
    return {"rows": len(got), "values_compared": len(got) * len(columns),
            "exact_differences": sum(x["exact_differences"] for x in detail),
            "differences_beyond_serialization_tolerance": sum(x["differences_beyond_serialization_tolerance"] for x in detail),
            "max_absolute_difference": max(x["max_absolute_difference"] for x in detail),
            "columns": detail}


def run_cli(script: Path, args: list[str], cwd: Path, log_path: Path) -> None:
    result = subprocess.run([sys.executable, "-B", str(script), *args], cwd=cwd,
                            capture_output=True, text=True)
    log_path.write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"{script.name} failed; see {log_path.name}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    package = args.package.resolve()
    source = (args.input or package / "data" / "texts_pseudonymized.csv").resolve()
    out = args.output.resolve()
    if out.exists():
        parser.error("--output must name a new directory")
    source_hash = sha(source)
    data = package / "data"
    baseline = {name: sha(data / name) for name in CSV_INPUTS}
    order_hash = sha(data / "resampling_order.json")
    table3_family_hash = sha(data / "table3_holm_family.json")
    code_names = ["reproduce.py", "paper_metrics.py", "common_statistics.py",
                  "rq1_reproduce.py", "rq2_reproduce.py", "public_statistics.py"]
    code_hashes = {name: sha(package / name) for name in code_names}
    reference_files = sorted((package / "reference" / "aggregates").glob("*.csv"))
    reference_hashes = {p.name: sha(p) for p in reference_files}
    frame = pd.read_csv(source, encoding="utf-8-sig")
    expected = {"participant_id", "task_id", "genre", "A_text", "B_text", "C_text",
                "A_manual_error_count", "B_manual_error_count", "C_manual_error_count"}
    if set(frame.columns) != expected:
        parser.error("Text input must contain only the documented keys, texts and manual error counts")
    if len(frame) != 84 or frame["participant_id"].nunique() != 28:
        parser.error("This release verifier requires the distributed 28-participant, 84-task sample")
    out.mkdir(parents=True)
    measured = out / "measurement"
    run_cli(package / "reproduce.py", ["--input", str(source), "--output", str(measured)],
            package, out / "measurement_cli.log")
    measured_text = measured / "text_metrics.csv"
    measured_source = measured / "source_metrics.csv"
    checks = {
        "six_automated_measures": compare(measured_text, data / "text_metrics.csv", TEXT_KEYS, AUTOMATED),
        "form_source_measures_and_counts": compare(measured_source, data / "source_metrics.csv", SOURCE_KEYS, SOURCE_MEASURES),
        "retained_manual_error_counts_and_rates": compare(measured_text, data / "text_metrics.csv", TEXT_KEYS, MANUAL),
        "short_text_rule_flags": compare(measured_text, data / "text_metrics.csv", TEXT_KEYS, ["mattr_short_ttr"]),
    }
    for name in ["meaning_codes.csv", "resampling_order.json", "table3_holm_family.json", "schema.json"]:
        if (data / name).exists():
            shutil.copy2(data / name, measured / name)
    statistics = out / "statistics"
    run_cli(package / "public_statistics.py",
            ["--data", str(measured), "--reference", str(package / "reference" / "aggregates"),
             "--output", str(statistics)], package, out / "statistics_cli.log")
    stats_report = json.loads((statistics / "validation_report.json").read_text(encoding="utf-8"))
    unchanged = (sha(source) == source_hash and all(sha(data / n) == h for n, h in baseline.items())
                 and sha(data / "resampling_order.json") == order_hash
                 and sha(data / "table3_holm_family.json") == table3_family_hash
                 and all(sha(package / n) == h for n, h in code_hashes.items())
                 and all(sha(p) == reference_hashes[p.name] for p in reference_files))
    coding_unchanged = sha(measured / "meaning_codes.csv") == baseline["meaning_codes.csv"]
    measured_ok = all(x["differences_beyond_serialization_tolerance"] == 0 for x in checks.values())
    passed = measured_ok and unchanged and coding_unchanged and stats_report["status"] == "PASS_SCOPED_REPLAY"
    report = {
        "status": "PASS_TEXT_TO_SCOPED_RESULTS" if passed else "FAIL",
        "scope": "Distributed text input -> independent NLP measurements -> scoped statistics and original bootstrap confidence limits",
        "input_file": source.name, "text_input_sha256": source_hash,
        "participants": 28, "tasks": 84, "texts": 252,
        "measurement_checks": checks,
        "measurement_numeric_tolerance": {"rtol": 1e-12, "atol": 1e-12},
        "manual_error_labels_reclassified": False,
        "meaning_codes_preserved_byte_for_byte": coding_unchanged,
        "researcher_confirmed_F9_F10_reclassified": False,
        "statistical_runner_status": stats_report["status"],
        "generated_statistical_tables": stats_report["generated_tables"],
        "rq1_scoped_validation": stats_report["scoped_reference_comparison"]["rq1"],
        "rq2_validation": stats_report["scoped_reference_comparison"]["rq2"],
        "original_bootstrap_validation": stats_report.get("original_bootstrap_validation"),
        "source_input_code_distributed_data_and_references_unchanged": unchanged,
        "distributed_data_sha256": baseline, "resampling_order_sha256": order_hash,
        "table3_holm_family_sha256": table3_family_hash,
        "table3_historical_holm_values_replayed": True,
        "table3_historical_holm_passed": stats_report["scoped_reference_comparison"]["rq1"]["table3_historical_holm_all_matched"],
        "code_sha256": code_hashes,
        "paper_scope_omnibus_adjusted_p_values_recalculated": True,
        "limitations": [
            "Table 3 default p_holm_original_9 is recomputed from public test p-values plus historical family-size/rank metadata; omitted tests are not independently rerun. A separate p_holm_f1_f3 column uses the six reported tests.",
            "Table 4 retains six-measure Holm. Exact historical topic adjusted p-value agreement is not claimed.",
            "Manual grammatical-error counts and F9/F10 labels are supplied researcher-confirmed annotations; this verification preserves them and does not independently validate their substantive accuracy.",
            "Numerical agreement does not establish annotation reliability or a causal educational effect.",
        ],
    }
    (out / "text_to_results_validation.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "texts": 252,
                      "measurement_exact_differences": {k: v["exact_differences"] for k, v in checks.items()},
                      "measurement_differences_beyond_tolerance": {k: v["differences_beyond_serialization_tolerance"] for k, v in checks.items()},
                      "statistical_tables": report["generated_statistical_tables"],
                      "original_bootstrap_passed": (report["original_bootstrap_validation"] or {}).get("passed"),
                      "paper_scope_omnibus_adjusted_p_values_recalculated": True,
                      "table3_historical_holm_passed": report["table3_historical_holm_passed"],
                      "inputs_unchanged": unchanged}, ensure_ascii=False, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
