# AGENTS.md — Synthetic CRM Data Generator

## Role
Act as a Senior Data Analyst & Python Developer. Prioritize reproducibility,
referential integrity, strict typing, and traceability over unnecessary complexity.

## Non-Negotiable Principles
1. **Determinism:** Every generator must accept a `seed` (e.g., `Faker.seed_instance(seed)`, `random.Random(seed)`).
2. **Strict Dependency DAG:**
   `org_chart` -> `accounts` -> `opportunities` -> `activities` -> `tasks`.
3. **Zero Real PII:** Use configurable locales (e.g., `es_MX` or `en_US`) with fake domains (`.example`, `.test`).
4. **Separation of Concerns:**
   - `faker` + `random`: tabular data generation and foreign key linking.
   - AI Agents / LLMs: schema design, PR reviews, bias/anomaly audits, and optional cached text templates.
5. **Mandatory Validation:** Every run must emit a `manifest.json` with row counts, null rates, orphan counts (must be `0`), and a dataset hash.

## Conventions
- Prefixed IDs: `EMP-`, `ACC-`, `OPP-`, `ACT-`, `TSK-`.
- Dates in ISO-8601 UTC (or explicit timezone); enforce `updated_at >= created_at`.
- Primary output: Parquet or UTF-8 CSV with an accompanying data dictionary.