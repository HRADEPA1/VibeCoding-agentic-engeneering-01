#!/usr/bin/env python3
"""Upsert a single CandidateRecord v1.1 JSON dict from stdin into data/research.db.

Output (stdout, JSON): {"ok": bool, "candidate_id": int, "dedup_key": str, "action": "insert"|"update"}
"""

import json
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "research.db"


def compute_dedup_key(name: str) -> str:
    """ADR-0002 normalisation pipeline.

    Steps: NFKC → drop subtitle after first ':' / em-dash / spaced hyphen
           → casefold → NFKD+ascii transliterate → strip punctuation
           → collapse whitespace.
    """
    s = unicodedata.normalize("NFKC", name)
    # Drop subtitle: stop at first ':', em-dash U+2014, or spaced ' - '
    for sep in (":", "—", " – ", " - "):
        idx = s.find(sep)
        if idx != -1:
            s = s[:idx]
            break
    s = s.casefold()
    # Transliterate diacritics: NFKD decompose, then drop non-ASCII bytes
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^\w\s]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _bool_to_int(value: object) -> int:
    return 1 if value else 0


def upsert(record: dict) -> dict:
    """Insert or update a survey_candidates row; return result dict."""
    dedup_key = compute_dedup_key(record["name"])

    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        conn.execute("BEGIN")

        # Detect insert vs update BEFORE running the upsert
        existing = conn.execute(
            "SELECT rowid FROM survey_candidates WHERE dedup_key = ?", (dedup_key,)
        ).fetchone()

        sql = """
        INSERT INTO survey_candidates (
            id, name, vendor_or_authors, year, vertical, formalism,
            strict_ontology, schema_data_separation, deployment_tier,
            evidence_class, state_source, event_model_present,
            rescheduling_latency_band, industrial_partner, dataset,
            license, licensing_model, indicative_price_band, ttv_weeks,
            switching_cost, ip_risk, patent_ids, retraction_check,
            correction_status, journal_quality, url_primary, url_archived,
            local_snapshot_sha256, provisional, record_version,
            created_at, updated_at, created_by_agent, dedup_key,
            evidence_quotes, notes
        ) VALUES (
            :id, :name, :vendor_or_authors, :year, :vertical, :formalism,
            :strict_ontology, :schema_data_separation, :deployment_tier,
            :evidence_class, :state_source, :event_model_present,
            :rescheduling_latency_band, :industrial_partner, :dataset,
            :license, :licensing_model, :indicative_price_band, :ttv_weeks,
            :switching_cost, :ip_risk, :patent_ids, :retraction_check,
            :correction_status, :journal_quality, :url_primary, :url_archived,
            :local_snapshot_sha256, :provisional, :record_version,
            :created_at, :updated_at, :created_by_agent, :dedup_key,
            :evidence_quotes, :notes
        )
        ON CONFLICT(dedup_key) DO UPDATE SET
            name                      = excluded.name,
            vendor_or_authors         = excluded.vendor_or_authors,
            year                      = excluded.year,
            vertical                  = excluded.vertical,
            formalism                 = excluded.formalism,
            strict_ontology           = excluded.strict_ontology,
            schema_data_separation    = excluded.schema_data_separation,
            deployment_tier           = excluded.deployment_tier,
            evidence_class            = excluded.evidence_class,
            state_source              = excluded.state_source,
            event_model_present       = excluded.event_model_present,
            rescheduling_latency_band = excluded.rescheduling_latency_band,
            industrial_partner        = excluded.industrial_partner,
            dataset                   = excluded.dataset,
            license                   = excluded.license,
            licensing_model           = excluded.licensing_model,
            indicative_price_band     = excluded.indicative_price_band,
            ttv_weeks                 = excluded.ttv_weeks,
            switching_cost            = excluded.switching_cost,
            ip_risk                   = excluded.ip_risk,
            patent_ids                = excluded.patent_ids,
            retraction_check          = excluded.retraction_check,
            correction_status         = excluded.correction_status,
            journal_quality           = excluded.journal_quality,
            url_primary               = excluded.url_primary,
            url_archived              = excluded.url_archived,
            local_snapshot_sha256     = excluded.local_snapshot_sha256,
            provisional               = excluded.provisional,
            record_version            = excluded.record_version,
            updated_at                = excluded.updated_at,
            created_by_agent          = excluded.created_by_agent,
            evidence_quotes           = excluded.evidence_quotes,
            notes                     = excluded.notes
        """

        params: dict = {
            "id":                       record["id"],
            "name":                     record["name"],
            "vendor_or_authors":        record["vendor_or_authors"],
            "year":                     record["year"],
            "vertical":                 record["vertical"],
            "formalism":                record["formalism"],
            "strict_ontology":          _bool_to_int(record["strict_ontology"]),
            "schema_data_separation":   _bool_to_int(record["schema_data_separation"]),
            "deployment_tier":          record["deployment_tier"],
            "evidence_class":           record["evidence_class"],
            "state_source":             record["state_source"],
            "event_model_present":      _bool_to_int(record["event_model_present"]),
            "rescheduling_latency_band": record["rescheduling_latency_band"],
            "industrial_partner":       record.get("industrial_partner"),
            "dataset":                  record.get("dataset"),
            "license":                  record["license"],
            "licensing_model":          record["licensing_model"],
            "indicative_price_band":    record["indicative_price_band"],
            "ttv_weeks":                record.get("ttv_weeks"),
            "switching_cost":           record["switching_cost"],
            "ip_risk":                  record["ip_risk"],
            "patent_ids":               json.dumps(record.get("patent_ids", [])),
            "retraction_check":         record["retraction_check"],
            "correction_status":        record.get("correction_status"),
            "journal_quality":          record["journal_quality"],
            "url_primary":              record["url_primary"],
            "url_archived":             record.get("url_archived"),
            "local_snapshot_sha256":    record.get("local_snapshot_sha256"),
            "provisional":              _bool_to_int(record["provisional"]),
            "record_version":           record["record_version"],
            "created_at":               record["created_at"],
            "updated_at":               record["updated_at"],
            "created_by_agent":         record["created_by_agent"],
            "dedup_key":                dedup_key,
            "evidence_quotes":          json.dumps(record.get("evidence_quotes", [])),
            "notes":                    record.get("notes"),
        }

        conn.execute(sql, params)

        # Fetch the rowid to return as candidate_id
        row = conn.execute(
            "SELECT rowid FROM survey_candidates WHERE dedup_key = ?", (dedup_key,)
        ).fetchone()

        conn.execute("COMMIT")

        return {
            "ok": True,
            "candidate_id": row[0] if row else None,
            "dedup_key": dedup_key,
            "action": "insert" if existing is None else "update",
        }

    except Exception:
        conn.execute("ROLLBACK")
        raise

    finally:
        conn.close()


def main() -> None:
    record: dict = json.load(sys.stdin)
    result = upsert(record)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
