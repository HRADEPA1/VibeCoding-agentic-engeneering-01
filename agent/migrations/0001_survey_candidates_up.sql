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
