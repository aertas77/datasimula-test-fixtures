# DataSimula CC0 Synthetic Test Fixtures & Verification Suite

[![Verify Fixtures](https://github.com/aertas77/datasimula-test-fixtures/actions/workflows/verify.yml/badge.svg)](https://github.com/aertas77/datasimula-test-fixtures/actions/workflows/verify.yml)
[![License: CC0-1.0](https://img.shields.io/badge/License-CC0_1.0-brightgreen.svg)](https://creativecommons.org/publicdomain/zero/1.0/)
[![Interactive Generator](https://img.shields.io/badge/Browser_Studio-datasimula.com-0ea5e9)](https://datasimula.com/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2)

Deterministic, seed-reproducible **CC0 synthetic test fixtures** and a zero-dependency Python verification runner covering six common failure modes in SQL pipelines, BI dashboards, API validators, and observability alerts.

Every dataset in this repository was generated locally in a browser with **[DataSimula](https://datasimula.com/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2)** (WebAssembly via Pyodide + DuckDB-WASM — zero server uploads, no signup).

- **Interactive Browser Playground:** [aertas77.github.io/datasimula-test-fixtures](https://aertas77.github.io/datasimula-test-fixtures/)
- **Generate Custom Relational Datasets (CSV, JSON, Excel, SQLite):** [datasimula.com](https://datasimula.com/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2)
- **Fixture Studio (SQL DDL, OpenAPI 3.0/3.1, DuckDB, Parquet, Arrow, MSW 2):** [datasimula.com/fixture-studio](https://datasimula.com/fixture-studio/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2)
- **JSON Schema 2020-12 Positive, Pairwise & Negative Fixtures:** [datasimula.com/schema-fixtures](https://datasimula.com/schema-fixtures/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2)
- **Stateful Device & Service Telemetry Generator:** [datasimula.com/telemetry](https://datasimula.com/telemetry/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2)

---

## Six Included Fixture Packs

| Folder | Records | Bug / Edge Case Tested | Worked Guide |
|---|---:|---|---|
| [`invoices/`](invoices/) | 30 invoices + 90 lines | Deleting 1 child line drops Invoice 1001 from `261.80` to `164.34` while `PRAGMA foreign_key_check` reports `0` errors | [Invoice Guide](https://datasimula.com/guides/synthetic-invoice-data/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2) |
| [`pairwise-api/`](pairwise-api/) | 9 JSON requests (8 flags) | 100% 2-way pairwise coverage (`112 / 112` flag pairs) in 9 requests instead of `256`, plus inspection of `117` uncovered triples | [Pairwise Lab](https://datasimula.com/guides/pairwise-api-testing/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2) |
| [`json-schema-negative/`](json-schema-negative/) | 10 contract cases | Boundary values (`1`, `10`) and negative cases (`0`, `11`, missing required, enum, type, pattern) paired with expected JSON Pointer + keyword | [Schema Studio](https://datasimula.com/schema-fixtures/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2) |
| [`telemetry/`](telemetry/) | 100 12h + 120 1m readings | SQL `LAG()` 24-hour interior gap vs. endpoint drop + 2-sample alert hysteresis deduplicating 3 degraded incidents | [Telemetry Guide](https://datasimula.com/guides/missing-telemetry-reading/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2) |
| [`support-tickets/`](support-tickets/) | 8 accounts + 120 tickets | Why unweighted priority-tier SLA average gives `54.08%` while true ticket-level 2-hour response rate is `25.0%` (`30 / 120`) | [Support Dataset](https://datasimula.com/guides/sample-customer-support-ticket-dataset/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2) |
| [`warehouse-dashboard/`](warehouse-dashboard/) | 256 warehouse & QC rows | Weighted vs. unweighted 48h delivery rate (`16.7%` vs. `51.5%`) and preserving `0` scrap categories via `LEFT JOIN` (`114 / 6 / 0`) | [Dashboard Checks](https://datasimula.com/guides/dashboard-checks/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2) |
| [`openapi-msw/`](openapi-msw/) | OpenAPI 3.1 + MSW 2 | Deterministic Mock Service Worker (`msw` v2) HTTP handler generated from an OpenAPI 3.1 response contract | [Fixture Studio](https://datasimula.com/fixture-studio/?utm_source=github&utm_medium=repo&utm_campaign=dec15_wave2) |

## Quick Verification (Python 3 Standard Library Only)

```bash
python3 verify_fixtures.py
# OK: All 6 DataSimula CC0 fixture benchmarks verified.
```

## Mirror Datasets on Hugging Face Hub

- [`aertas77/datasimula-invoice-reconciliation`](https://huggingface.co/datasets/aertas77/datasimula-invoice-reconciliation)
- [`aertas77/datasimula-pairwise-api-json-schema`](https://huggingface.co/datasets/aertas77/datasimula-pairwise-api-json-schema)
- [`aertas77/datasimula-stateful-telemetry-benchmarks`](https://huggingface.co/datasets/aertas77/datasimula-stateful-telemetry-benchmarks)
- [`aertas77/datasimula-synthetic-support-tickets`](https://huggingface.co/datasets/aertas77/datasimula-synthetic-support-tickets)
- [`aertas77/datasimula-warehouse-quality-dashboard`](https://huggingface.co/datasets/aertas77/datasimula-warehouse-quality-dashboard)


## Use as a GitHub Action (`action.yml`)

Verify deterministic SQLite foreign keys, 2-way pairwise boolean API flag coverage, JSON Schema negative pointer discipline, and UTC telemetry cadence in CI with zero third-party dependencies:

```yaml
- uses: aertas77/datasimula-test-fixtures@v1
  with:
    sql-file: invoices/invoice-example.sql
    pairwise-json: pairwise-api/api-fixtures.json
    negative-cases-jsonl: json-schema-negative/cases.jsonl
    telemetry-csv: telemetry/equipment_readings_12h.csv
    expected-cadence-seconds: "43200"
```

## Install as an AI Coding Agent Skill (`SKILL.md`)

Compatible with Claude Code, OpenAI Codex, Cursor, Gemini CLI / Antigravity, and Windsurf:

```bash
npx skills add aertas77/datasimula-test-fixtures
# Or install directly from DataSimula's live llms.txt:
npx llmstxt-cli add https://datasimula.com/llms.txt
```

- [`aertas77/datasimula-composite-key-sql-joins`](https://huggingface.co/datasets/aertas77/datasimula-composite-key-sql-joins)
- [`aertas77/datasimula-openapi-msw-fixtures`](https://huggingface.co/datasets/aertas77/datasimula-openapi-msw-fixtures)
- **Interactive Spaces:** [`datasimula-fixture-bench`](https://huggingface.co/spaces/aertas77/datasimula-fixture-bench) · [`datasimula-sql-join-traps`](https://huggingface.co/spaces/aertas77/datasimula-sql-join-traps)
