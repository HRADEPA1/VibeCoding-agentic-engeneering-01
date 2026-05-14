# ADR-0003 — SQLite Migration & Rollback for `survey_candidates`

- **Date:** 2026-05-14
- **Status:** Accepted
- **Sprint:** 1 (Step 2)
- **Owner:** architect
- **Lift target:** `agent/migrations/0003_survey_candidates.up.sql` / `.down.sql` (programmer, Step 3).

---

## 1. Context

`data/research.db` already holds the `findings` table from prior Sprint 0 research. CandidateRecord v1.1 (ADR-0002) is structurally distinct: one row per *system / paper / vendor product* under evaluation, with many findings hanging off it as evidence. We therefore need a new `survey_candidates` table plus an optional FK from `findings`.

Constraints:

- The Write tool is forbidden for DB mutation (CLAUDE.md rule + Token Budget). Programmer must run SQL via `sqlite3` CLI inside `BEGIN/COMMIT`.
- research-mcp is **not available** this sprint, so `store_finding` falls back to direct SQL.
- Migration must be **reversible**. Sprint 1 may need to roll back if the pilot (step 5) exposes a schema bug.

---

## 2. Decision

### 2.1 Schema (frozen for Sprint 1)

One column per CandidateRecord v1.1 field. SQLite uses dynamic typing; `CHECK` constraints enforce enums.

### 2.2 Indices

- `UNIQUE(dedup_key)` — drives the upsert path.
- `INDEX(vertical, deployment_tier, strict_ontology)` — drives the most common rank/filter queries.
- `INDEX(evidence_class)` — drives the R1-gate ranker pass.
- `INDEX(year)` — drives recency-weight scoring.

### 2.3 FK from `findings`

- `findings.candidate_id TEXT NULL REFERENCES survey_candidates(id) ON DELETE SET NULL` — many findings to one candidate; orphans allowed (Sprint 0 findings predate this table).

### 2.4 Upsert pattern

```sql
INSERT INTO survey_candidates (id, name, ..., dedup_key, ..., created_at, updated_at)
VALUES (:id, :name, ..., :dedup_key, ..., :now, :now)
ON CONFLICT(dedup_key) DO UPDATE SET
    name = excluded.name,
    -- ...all non-PK columns...
    record_version = excluded.record_version,
    updated_at = excluded.updated_at;
```

### 2.5 Persistence interface

```mermaid
flowchart LR
    A[researcher subagent] -->|JSON CandidateRecord| B{research-mcp<br/>available?}
    B -- Yes --> C[research-mcp.store_finding]
    B -- No --> D[Direct sqlite3 CLI<br/>BEGIN/COMMIT]
    C --> E[(data/research.db)]
    D --> E
    E --> F[tester validates rowcount<br/>+ schema constraints]

    style C fill:#bbf7d0
    style D fill:#fde68a
```

### 2.6 ER diagram

```mermaid
erDiagram
    survey_candidates ||--o{ findings : "evidence"
    survey_candidates {
        string id PK
        string name
        string dedup_key UK
        int year
        string vertical
        string formalism
        bool strict_ontology
        bool schema_data_separation
        string deployment_tier
        string evidence_class
        string state_source
        bool event_model_present
        string rescheduling_latency_band
        string industrial_partner
        string dataset
        string license
        string licensing_model
        string indicative_price_band
        real ttv_weeks
        string switching_cost
        string ip_risk
        json patent_ids
        string retraction_check
        string correction_status
        string journal_quality
        string url_primary
        string url_archived
        string local_snapshot_sha256
        bool provisional
        int record_version
        string created_at
        string updated_at
        string created_by_agent
        json evidence_quotes
        string notes
    }
    findings {
        int id PK
        string candidate_id FK
        string source
        string title
        string url
        string created_at
    }
```

---

## 3. `up.sql` — to be lifted by programmer (Step 3)

```sql
-- ADR-0003 up migration. Authored 2026-05-14.
-- Idempotent: re-running is a no-op except for column ADDs that already exist.

BEGIN;

CREATE TABLE IF NOT EXISTS survey_candidates (
    id                          TEXT    PRIMARY KEY,
    name                        TEXT    NOT NULL,
    vendor_or_authors           TEXT    NOT NULL,
    year                        INTEGER NOT NULL CHECK (year BETWEEN 1990 AND 2026),
    vertical                    TEXT    NOT NULL CHECK (vertical LIKE '%assembly%'),
    formalism                   TEXT    NOT NULL CHECK (formalism IN
                                    ('CP/OR','PDDL/HTN','MAS','hybrid_neuro_symbolic','other')),
    strict_ontology             INTEGER NOT NULL CHECK (strict_ontology IN (0,1)),
    schema_data_separation      INTEGER NOT NULL CHECK (schema_data_separation IN (0,1)),
    deployment_tier             TEXT    NOT NULL CHECK (deployment_tier IN ('S1','S2','S3')),
    evidence_class              TEXT    NOT NULL CHECK (evidence_class IN ('R1','R2','R3','R4','R5')),
    state_source                TEXT    NOT NULL CHECK (state_source IN
                                    ('OPC-UA','MQTT/IoT','MES_API','ERP_API','simulation','manual','not_reported')),
    event_model_present         INTEGER NOT NULL CHECK (event_model_present IN (0,1)),
    rescheduling_latency_band   TEXT    NOT NULL CHECK (rescheduling_latency_band IN
                                    ('<1min','1-10min','10-60min','>60min','not_reported')),
    industrial_partner          TEXT,
    dataset                     TEXT,
    license                     TEXT    NOT NULL,
    licensing_model             TEXT    NOT NULL CHECK (licensing_model IN
                                    ('OSS-permissive','OSS-copyleft','commercial-perpetual',
                                     'commercial-subscription','dual','unknown')),
    indicative_price_band       TEXT    NOT NULL CHECK (indicative_price_band IN
                                    ('free','<10k€','10-100k€','100k-1M€','>1M€','unknown')),
    ttv_weeks                   REAL,
    switching_cost              TEXT    NOT NULL CHECK (switching_cost IN ('low','medium','high')),
    ip_risk                     TEXT    NOT NULL CHECK (ip_risk IN ('high','medium','low','not_assessed')),
    patent_ids                  TEXT    NOT NULL DEFAULT '[]',  -- JSON array
    retraction_check            TEXT    NOT NULL CHECK (retraction_check IN
                                    ('clean','retracted','corrected','not_checked')),
    correction_status           TEXT,
    journal_quality             TEXT    NOT NULL CHECK (journal_quality IN
                                    ('top-tier','mid-tier','workshop','arxiv-only','vendor-blog','unknown')),
    url_primary                 TEXT    NOT NULL,
    url_archived                TEXT,
    local_snapshot_sha256       TEXT    CHECK (local_snapshot_sha256 IS NULL
                                              OR length(local_snapshot_sha256) = 64),
    provisional                 INTEGER NOT NULL CHECK (provisional IN (0,1)),
    record_version              INTEGER NOT NULL CHECK (record_version BETWEEN 1 AND 4),
    created_at                  TEXT    NOT NULL,
    updated_at                  TEXT    NOT NULL,
    created_by_agent            TEXT    NOT NULL,
    dedup_key                   TEXT    NOT NULL,
    evidence_quotes             TEXT    NOT NULL DEFAULT '[]',  -- JSON array
    notes                       TEXT
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_survey_candidates_dedup_key
    ON survey_candidates(dedup_key);

CREATE INDEX IF NOT EXISTS idx_survey_candidates_filter
    ON survey_candidates(vertical, deployment_tier, strict_ontology);

CREATE INDEX IF NOT EXISTS idx_survey_candidates_evidence
    ON survey_candidates(evidence_class);

CREATE INDEX IF NOT EXISTS idx_survey_candidates_year
    ON survey_candidates(year);

-- Optional FK on findings. ALTER TABLE … ADD COLUMN is safe in SQLite
-- but adding a REFERENCES clause requires foreign_keys pragma.
-- We add a plain column; FK enforcement is enabled at connect time.
ALTER TABLE findings ADD COLUMN candidate_id TEXT
    REFERENCES survey_candidates(id) ON DELETE SET NULL;

CREATE INDEX IF NOT EXISTS idx_findings_candidate_id
    ON findings(candidate_id);

-- Drift log for Sprint 3 re-verification (ADR-0005)
CREATE TABLE IF NOT EXISTS drift_log (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    candidate_id    TEXT    NOT NULL REFERENCES survey_candidates(id) ON DELETE CASCADE,
    checked_at      TEXT    NOT NULL,
    old_sha256      TEXT,
    new_sha256      TEXT,
    drift_detected  INTEGER NOT NULL CHECK (drift_detected IN (0,1)),
    action_taken    TEXT
);

COMMIT;

-- Programmer: after COMMIT, run `PRAGMA foreign_keys = ON;` in every session.
```

---

## 4. `down.sql` — rollback path

```sql
-- ADR-0003 down migration. Drops survey_candidates and the FK column.
-- Note: SQLite cannot DROP a column before 3.35 reliably; we use the
-- "create new table, copy, swap" idiom for findings.

BEGIN;

DROP INDEX IF EXISTS idx_findings_candidate_id;
DROP INDEX IF EXISTS idx_survey_candidates_year;
DROP INDEX IF EXISTS idx_survey_candidates_evidence;
DROP INDEX IF EXISTS idx_survey_candidates_filter;
DROP INDEX IF EXISTS idx_survey_candidates_dedup_key;

DROP TABLE IF EXISTS drift_log;
DROP TABLE IF EXISTS survey_candidates;

-- Recreate findings without candidate_id. Programmer: adapt column list
-- to whatever findings currently has at rollback time.
CREATE TABLE findings_new AS
    SELECT id, source, title, url, created_at
    FROM findings;

DROP TABLE findings;
ALTER TABLE findings_new RENAME TO findings;

COMMIT;
```

---

## 5. Consequences

**Positive**

- Single table absorbs all CandidateRecord v1.1 fields; no schema fragmentation.
- Upsert path handles tier promote/demote without a separate UPDATE statement.
- Drift log table is provisioned now, so Sprint 3 re-verification has no schema dependency on a later migration.

**Negative / costs**

- SQLite CHECK constraints on `vertical LIKE '%assembly%'` is a soft enforcement (substring match); a future Sprint 2 expansion to multi-vertical will need a CHECK relaxation.
- Down-migration on `findings` is destructive in the sense that it rewrites the table; programmer must back up `data/research.db` before running it.

---

## 6. Rejected alternatives

| Alternative | Rejected because |
|---|---|
| **One row per (candidate, version) — temporal table** | Adds JOIN cost; `record_version` int is enough for our audit needs. |
| **PostgreSQL** | We have a single agent runner on a laptop; SQLite removes ops overhead. |
| **Drop & re-create `findings` for the FK** | Loses Sprint 0 data; the ADD COLUMN path is safe. |
| **No FK at all (loose coupling via dedup_key)** | Makes evidence traceability brittle; tester cannot enforce referential integrity. |
| **Store enums in a lookup table** | Premature normalisation for ≤90 rows. |

---

## 7. References

- ADR-0002 (CandidateRecord v1.1 fields).
- ADR-0005 (drift_log usage).
- ADR-0007 (persistence interface contracts).

---

## Revision 2026-05-14 — Migration 0002 forward-fix

### R1. Trigger

ADR-0002 §R1 records the Sprint 1 Step 4 gate failure: the title-only `dedup_key` overwrote Luke-2005 (`candidate_id=1`) with Lemaignan-2006 manufacturing-ontology content. ADR-0002 §R2 now mandates a composite key `{name_norm}|{first_author_surname_norm}|{year}`. The DB must be migrated forward without dropping or rebuilding `survey_candidates`.

### R2. Forward migration (`0002_composite_dedup_key_up.sql`)

The `dedup_key` column is already `TEXT NOT NULL` and large enough for the composite form, so the migration is **data-side**, not DDL-side. The programmer (Step 4c) must:

```sql
BEGIN;

-- 1. Drop the UNIQUE index so the recompute UPDATE cannot collide with itself
--    on intermediate states.
DROP INDEX IF EXISTS idx_survey_candidates_dedup_key;

-- 2. Recompute dedup_key for every existing row.
--    The composite formula is not expressible in pure SQL (it needs NFKC,
--    NFKD, casefold). Programmer executes a Python helper that:
--      SELECT id, name, vendor_or_authors, year FROM survey_candidates;
--      for row in rows:
--          new_key = compose_dedup_key(row.name, row.vendor_or_authors, row.year)
--          UPDATE survey_candidates SET dedup_key = :new_key WHERE id = :id;
--    All UPDATE statements are wrapped inside this same transaction.
--    (Pseudocode block — actual implementation lives in the helper script.)

-- 3. Re-create the UNIQUE index. If any duplicates survive, the index
--    creation FAILS and the BEGIN block aborts → the migration is safe.
CREATE UNIQUE INDEX idx_survey_candidates_dedup_key
    ON survey_candidates(dedup_key);

-- 4. Insert the Lemaignan-2006 row that was lost in Step 4.
--    Programmer pipes the JSON record through agent/tools/upsert_candidate.py,
--    which itself must adopt the composite formula (see §R4 below).
--    The expected action is 'insert' (not 'update') because
--    'mason|lemaignan|2006' ≠ 'mason|luke|2005'.

COMMIT;
```

Notes:

- Step 3 is the safety net. If a programmer-side bug yields two rows with the same composite key, the UNIQUE INDEX CREATE will fail and the entire migration rolls back — no partial data corruption.
- Step 4 is mandatory: the gate-failure replay is the migration's acceptance criterion.

### R3. Rollback (`0002_composite_dedup_key_down.sql`)

```sql
BEGIN;

-- 1. Drop the UNIQUE index.
DROP INDEX IF EXISTS idx_survey_candidates_dedup_key;

-- 2. Revert dedup_key to name_norm only. Programmer executes a Python helper:
--      SELECT id, name FROM survey_candidates;
--      for row in rows:
--          old_key = name_norm_only(row.name)
--          UPDATE survey_candidates SET dedup_key = :old_key WHERE id = :id;

-- 3. The Luke-2005 vs Lemaignan-2006 pair will once again collide on
--    dedup_key='mason'. To restore the pre-0002 state exactly, the rollback
--    DELETES the Lemaignan-2006 row (the one re-inserted by 0002 up step 4)
--    BEFORE the UNIQUE INDEX is re-created.
DELETE FROM survey_candidates
    WHERE dedup_key = 'mason'
      AND vendor_or_authors LIKE 'Lemaignan%';

-- 4. Re-create the UNIQUE index. With the Lemaignan row gone the index
--    creation succeeds against the pre-0002 dataset.
CREATE UNIQUE INDEX idx_survey_candidates_dedup_key
    ON survey_candidates(dedup_key);

COMMIT;
```

**The rollback is destructive** — it deletes the Lemaignan-2006 row that was rescued by the forward migration. Programmer must back up `data/research.db` before running `_down.sql`.

### R4. `upsert_candidate.py` contract update

The helper script `agent/tools/upsert_candidate.py` is the single writer for `survey_candidates`. After this revision lands it **must**:

1. Compute the composite `dedup_key` using the algorithm in ADR-0002 §R2 (call into a shared `dedup.py` module so the migration helper and the upsert helper share one implementation).
2. Return `action='insert'` when no row matches the composite key.
3. Return `action='update'` only when the composite key matches exactly **and** the candidate is not flagged for manual review per ADR-0002 §R5.
4. Apply the `#2`/`#3` tiebreaker suffix path of ADR-0002 §R5 when a manual-review collision is detected.

A unit test must replay the Luke-2005 / Lemaignan-2006 gate failure and assert two distinct rows survive.

### R5. Sequence diagram

```mermaid
sequenceDiagram
    participant Prog as programmer
    participant DB as data/research.db
    participant H as upsert_candidate.py
    participant T as tester

    Prog->>DB: BEGIN
    Prog->>DB: DROP INDEX idx_survey_candidates_dedup_key
    Prog->>DB: SELECT id, name, vendor_or_authors, year
    DB-->>Prog: rows
    loop for each row
        Prog->>Prog: compose_dedup_key(name, authors, year)
        Prog->>DB: UPDATE survey_candidates SET dedup_key=...
    end
    Prog->>DB: CREATE UNIQUE INDEX (safety check)
    Prog->>H: upsert(Lemaignan-2006 JSON)
    H->>DB: INSERT (action='insert' expected)
    Prog->>DB: COMMIT
    Prog->>T: run gate replay tests
    T-->>Prog: PASS (2 rows, distinct composite keys)
```
