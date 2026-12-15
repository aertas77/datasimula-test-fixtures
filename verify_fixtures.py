#!/usr/bin/env python3
"""Zero-dependency verification suite for DataSimula CC0 test fixtures."""
import csv
import itertools
import json
import re
import sqlite3
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check_invoices() -> None:
    sql = (ROOT / "invoices" / "invoice-example.sql").read_text(encoding="utf-8")
    conn = sqlite3.connect(":memory:")
    conn.executescript(sql)
    inv_count = conn.execute("SELECT COUNT(*) FROM invoices").fetchone()[0]
    line_count = conn.execute("SELECT COUNT(*) FROM line_items").fetchone()[0]
    assert inv_count == 30 and line_count == 90
    ext_total, unit_sum = conn.execute("""
        SELECT ROUND(SUM(li.unit_price * li.quantity), 2), ROUND(SUM(li.unit_price), 2)
        FROM invoices i JOIN line_items li ON li.invoice_id = i.id
        WHERE i.invoice_number = 1001
    """).fetchone()
    assert ext_total == 261.80 and unit_sum == 109.62
    conn.execute("DELETE FROM line_items WHERE id = 'line_items-000001'")
    fk_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
    after_total = conn.execute("""
        SELECT ROUND(SUM(li.unit_price * li.quantity), 2)
        FROM invoices i JOIN line_items li ON li.invoice_id = i.id
        WHERE i.invoice_number = 1001
    """).fetchone()[0]
    assert fk_errors == [] and after_total == 164.34
    conn.close()


def check_pairwise() -> None:
    bundle = json.loads((ROOT / "pairwise-api" / "api-fixtures.json").read_text(encoding="utf-8"))
    fields = bundle["coverage"]["fields"]
    reqs = [f["payload"] for f in bundle["fixtures"]]
    assert len(fields) == 8 and len(reqs) == 9
    pairs = {(a, r[a], b, r[b]) for r in reqs for a, b in itertools.combinations(fields, 2)}
    assert len(pairs) == 112


def validate_order_payload(payload: dict):
    for req_key in ("order_id", "currency", "lines"):
        if req_key not in payload:
            return False, f"/{req_key}", "required"
    for k in payload:
        if k not in ("order_id", "currency", "priority", "lines"):
            return False, f"/{k}", "additionalProperties"
    if not isinstance(payload["order_id"], str) or not re.match(r"^ORD-[0-9]{4}$", payload["order_id"]):
        return False, "/order_id", "pattern"
    if payload["currency"] not in ("USD", "CAD", "EUR"):
        return False, "/currency", "enum"
    if not isinstance(payload["lines"], list) or len(payload["lines"]) < 1:
        return False, "/lines", "minItems"
    for idx, line in enumerate(payload["lines"]):
        q = line.get("quantity")
        if isinstance(q, bool) or not isinstance(q, int):
            return False, f"/lines/{idx}/quantity", "type"
        if q < 1:
            return False, f"/lines/{idx}/quantity", "minimum"
        if q > 10:
            return False, f"/lines/{idx}/quantity", "maximum"
    return True, "", ""


def check_json_schema_negative() -> None:
    lines = (ROOT / "json-schema-negative" / "cases.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 10
    for raw in lines:
        case = json.loads(raw)
        payload = json.loads(case["payload_json"])
        valid, ptr, kw = validate_order_payload(payload)
        assert valid == case["expected_valid"], case["case_id"]
        assert ptr == case["expected_pointer"], case["case_id"]
        assert kw == case["expected_keyword"], case["case_id"]


def check_telemetry() -> None:
    with open(ROOT / "telemetry" / "equipment_readings_12h.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 100
    kept = [r for r in rows if r["id"] != "readings-000003"]
    ts = [datetime.fromisoformat(r["observed_at"]) for r in kept]
    gaps = [(ts[i] - ts[i - 1]).total_seconds() / 3600.0 for i in range(1, len(ts))]
    assert gaps.count(24.0) == 1 and gaps.count(12.0) == 97

    with open(ROOT / "telemetry" / "latency_readings_1m.csv", encoding="utf-8") as f:
        samples = list(csv.DictReader(f))
    with open(ROOT / "telemetry" / "latency_episodes.csv", encoding="utf-8") as f:
        episodes = list(csv.DictReader(f))
    streak, active, alerts = 0, False, []
    for s in samples:
        if int(s["latency_ms"]) > 250:
            streak += 1
            if not active and streak >= 2:
                active = True
                alerts.append(s["observed_at_utc"])
        else:
            streak = 0
            active = False
    expected_alerts = [e["expected_alert_utc"] for e in episodes if e["triggers_2sample_alert"] == "true"]
    assert alerts == expected_alerts and len(alerts) == 3


def check_support_and_warehouse() -> None:
    with open(ROOT / "support-tickets" / "tickets.csv", encoding="utf-8") as f:
        tickets = list(csv.DictReader(f))
    assert len(tickets) == 120
    fast = 0
    for t in tickets:
        opened = datetime.fromisoformat(t["opened_at"].replace("Z", "+00:00"))
        replied = datetime.fromisoformat(t["first_response_at"].replace("Z", "+00:00"))
        if (replied - opened).total_seconds() <= 7200:
            fast += 1
    assert fast == 30  # 25.0% ticket-level SLA rate

    with open(ROOT / "warehouse-dashboard" / "receipts.csv", encoding="utf-8") as f:
        receipts = list(csv.DictReader(f))
    on_time = [r for r in receipts if float(r["elapsed_hours"]) <= 48.0]
    assert len(receipts) == 120 and len(on_time) == 20

    with open(ROOT / "warehouse-dashboard" / "inspections.csv", encoding="utf-8") as f:
        insp = list(csv.DictReader(f))
    outcomes = {k: sum(1 for r in insp if r["outcome"] == k) for k in ("accepted", "rework", "scrap")}
    assert outcomes == {"accepted": 114, "rework": 6, "scrap": 0}


if __name__ == "__main__":
    check_invoices()
    check_pairwise()
    check_json_schema_negative()
    check_telemetry()
    check_support_and_warehouse()
    print("OK: All 6 DataSimula CC0 fixture benchmarks verified.")
