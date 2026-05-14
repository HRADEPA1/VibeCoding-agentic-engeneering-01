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
