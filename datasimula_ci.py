#!/usr/bin/env python3
"""Zero-dependency CLI & GitHub Action runner for verifying deterministic test fixtures.

Generate seeded SQLite, DuckDB, Parquet, OpenAPI/MSW 2, JSON Schema, and telemetry fixtures
100% locally in your browser (zero server uploads) at https://datasimula.com/
"""
import argparse
import csv
import itertools
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path


def verify_sql(path: Path) -> str:
    sql = path.read_text(encoding="utf-8")
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(sql)
    violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
    if violations:
        raise AssertionError(f"Foreign-key violations in {path}: {violations[:5]}")
    tables = [
        r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
    ]
    counts = {t: conn.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0] for t in tables}
    conn.close()
    return f"SQLite OK ({path.name}): 0 FK violations across {counts}"


def verify_pairwise(path: Path) -> str:
    data = json.loads(path.read_text(encoding="utf-8"))
    fields = data["coverage"]["fields"]
    reqs = [item["payload"] for item in data["fixtures"]]
    expected_pairs = len(fields) * (len(fields) - 1) // 2 * 4
    seen = {
        (a, bool(r[a]), b, bool(r[b]))
        for r in reqs
        for a, b in itertools.combinations(fields, 2)
    }
    if len(seen) != expected_pairs:
        raise AssertionError(f"Pairwise coverage {len(seen)}/{expected_pairs} incomplete in {path}")
    return f"Pairwise OK ({path.name}): {len(reqs)} requests cover {len(seen)}/{expected_pairs} 2-way pairs"


def verify_negative_jsonl(path: Path) -> str:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    neg = 0
    for idx, row in enumerate(rows, start=1):
        if not row.get("expected_valid", True):
            neg += 1
            if not row.get("expected_pointer") or not row.get("expected_keyword"):
                raise AssertionError(
                    f"Row {idx} ({row.get('case_id', idx)}) is negative but missing expected_pointer or expected_keyword"
                )
    return f"JSON Schema Contract Suite OK ({path.name}): {len(rows)} cases ({neg} negative with pointer+keyword)"


def verify_telemetry_csv(path: Path, cadence_s: int) -> str:
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise AssertionError(f"Empty telemetry CSV: {path}")
    ts_col = next((c for c in ("observed_at", "observed_at_utc", "timestamp") if c in rows[0]), None)
    if not ts_col:
        raise AssertionError(f"No timestamp column found in {path}")
    parsed = [datetime.fromisoformat(r[ts_col].replace("Z", "+00:00")) for r in rows]
    for i in range(1, len(parsed)):
        delta = (parsed[i] - parsed[i - 1]).total_seconds()
        if delta <= 0:
            raise AssertionError(f"Non-monotonic timestamp at row {i + 1}: {rows[i][ts_col]}")
        if cadence_s > 0 and int(delta) != cadence_s:
            raise AssertionError(f"Cadence gap at row {i + 1}: expected {cadence_s}s, got {int(delta)}s")
    return f"Telemetry OK ({path.name}): {len(rows)} monotonic UTC samples" + (
        f" at {cadence_s}s cadence" if cadence_s > 0 else ""
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="DataSimula CI Synthetic Fixture & Contract Verifier")
    ap.add_argument("--sql-file", default="")
    ap.add_argument("--pairwise-json", default="")
    ap.add_argument("--negative-cases-jsonl", default="")
    ap.add_argument("--telemetry-csv", default="")
    ap.add_argument("--expected-cadence-seconds", type=int, default=0)
    args = ap.parse_args()

    ran = 0
    if args.sql_file:
        print(verify_sql(Path(args.sql_file)))
        ran += 1
    if args.pairwise_json:
        print(verify_pairwise(Path(args.pairwise_json)))
        ran += 1
    if args.negative_cases_jsonl:
        print(verify_negative_jsonl(Path(args.negative_cases_jsonl)))
        ran += 1
    if args.telemetry_csv:
        print(verify_telemetry_csv(Path(args.telemetry_csv), args.expected_cadence_seconds))
        ran += 1
    if ran == 0:
        print("No fixture inputs supplied; pass --sql-file, --pairwise-json, --negative-cases-jsonl, or --telemetry-csv.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
