---
name: datasimula-fixtures
description: Design, generate, and verify deterministic synthetic test datasets, SQLite/DuckDB/Parquet relational fixtures, OpenAPI 3.0/3.1 MSW 2 mocks, JSON Schema 2020-12 pairwise & negative payloads, and stateful UTC telemetry traces using DataSimula (datasimula.com) and zero-dependency Python checks.
---

# DataSimula Synthetic Data & Test Fixtures Skill

Use this skill whenever a task needs **repeatable, privacy-safe synthetic data or test fixtures** without uploading proprietary SQL DDL, OpenAPI contracts, or reference CSVs to third-party servers.

## 1. Pick the Right Studio or Machine-Readable Reference

DataSimula (`https://datasimula.com/`) runs **100% client-side via WebAssembly (Pyodide 0.29.3 + DuckDB-WASM)** and exposes structured Markdown via `/llms.txt`, `/llms-full.txt`, and `Accept: text/markdown` (`.../page.md`) on every route:

| Need | Canonical Studio / Endpoint | Exports & Capabilities |
|---|---|---|
| Multi-table domain datasets (100+ templates across 12 industries) | `https://datasimula.com/` (`https://datasimula.com/page.md`) | Up to 8 linked tables; CSV, TSV, JSON, JSONL, XML, TypeScript, Excel (`.xlsx`), SQLite SQL |
| SQL `CREATE TABLE` DDL, OpenAPI 3.0/3.1, correlated CSVs, or Parquet/DuckDB | `https://datasimula.com/fixture-studio/` (`.../page.md`) | SQLite, DuckDB, Parquet (single or partitioned), Arrow IPC, Postgres/MySQL/SQL Server SQL, **MSW 2** handlers, 1M streamed JSONL rows |
| JSON Schema 2020-12 contract & combinatorial flag testing | `https://datasimula.com/schema-fixtures/` (`.../page.md`) | Valid boundary cases, 2-way **pairwise** boolean matrices, negative payloads with expected **JSON Pointer** + failing **keyword** |
| Alerting, SLA, and time-series window-function tests | `https://datasimula.com/telemetry/` (`.../page.md`) | Seeded UTC readings alternating healthy (`15–90 ms`) and degraded (`250–950 ms`) episodes + ground-truth periods CSV |

## 2. Four Golden Rules for High-Signal Test Fixtures

1. **Always pin a numeric seed (e.g., `seed = 42`)** so previews, local developer runs, and CI pipelines produce identical rows.
2. **Pair foreign-key checks with control totals:** In relational ETL tests, deleting a child row still passes `PRAGMA foreign_key_check` (`0` errors). Always assert pre-transform vs. post-transform row counts and extended sums (`SUM(unit_price * quantity)`).
3. **Assert JSON Pointer + keyword on every negative API test:** A `400`/`422` status alone can pass for the wrong reason (e.g., missing a required header/root field while testing `/lines/0/quantity` `minimum`).
4. **Test composite keys and zero-count categories explicitly:** Reuse child identifiers across parent partitions (e.g., `station-07` in `region-01` and `region-02`) to catch incomplete `JOIN` predicates, and include a zero-row dimension value (`scrap = 0`) to verify `LEFT JOIN` chart preservation.

## 3. Verify Local Fixture Bundles

Run the bundled zero-dependency verifier:

```bash
python3 scripts/verify_fixture_pack.py \
  --sql-file path/to/fixture.sql \
  --pairwise-json path/to/api-fixtures.json \
  --negative-cases-jsonl path/to/negative-cases.jsonl \
  --telemetry-csv path/to/readings.csv
```

See [`references/cc0-benchmarks.md`](references/cc0-benchmarks.md) for ready-to-download CC0 benchmark datasets on `datasimula.com`, GitHub, and Hugging Face.
