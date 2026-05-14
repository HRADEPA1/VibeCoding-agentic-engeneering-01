#!/usr/bin/env python3
"""Round-trip dedup-key test for Sprint 1 Step 3.

Pipes a synthetic CandidateRecord v1.1 through upsert_candidate.py,
then independently re-derives dedup_key and asserts byte-equality with
what was stored, then verifies every field round-trips correctly.

Output (stdout, JSON):
  {"roundtrip_pass": bool, "dedup_key_match": bool, "fields_match": bool, "candidate_id": int}
"""

import json
import re
import sqlite3
import subprocess
import sys
import unicodedata
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "research.db"
UPSERT_SCRIPT = Path(__file__).resolve().parent / "upsert_candidate.py"

# ---------------------------------------------------------------------------
# Independent dedup_key computation — different code path from upsert_candidate
# ---------------------------------------------------------------------------

def _compute_dedup_key_independent(name: str) -> str:
    """ADR-0002 normalisation via regex split — independent path from upsert helper.

    Steps: NFKC → re.split on subtitle separators → casefold
           → NFKD+ascii transliterate → strip punctuation → collapse whitespace.
    """
    s = unicodedata.normalize("NFKC", name)
    # Split on first occurrence of ':', em-dash (U+2014), spaced en-dash, or ' - '
    parts = re.split(r"[:—]| – | - ", s, maxsplit=1)
    base = parts[0]
    casefolded = base.casefold()
    ascii_only = (
        unicodedata.normalize("NFKD", casefolded).encode("ascii", "ignore").decode("ascii")
    )
    no_punct = re.sub(r"[^\w\s]", "", ascii_only)
    collapsed = re.sub(r"\s+", " ", no_punct).strip()
    return collapsed


# ---------------------------------------------------------------------------
# Synthetic CandidateRecord — all required v1.1 fields (assembly scope)
# ---------------------------------------------------------------------------

CANDIDATE: dict = {
    "id":                       "00000000-0000-4000-a000-000000000001",
    "name":                     "MASON: Multi-Agent Simulator Of Neighborhoods — Industrial",
    "vendor_or_authors":        "Luke et al.",
    "year":                     2005,
    "vertical":                 "assembly",
    "formalism":                "MAS",
    "strict_ontology":          True,
    "schema_data_separation":   True,
    "deployment_tier":          "S2",
    "evidence_class":           "R3",
    "state_source":             "simulation",
    "event_model_present":      True,
    "rescheduling_latency_band": "1-10min",
    "industrial_partner":       None,
    "dataset":                  None,
    "license":                  "AFL",
    "licensing_model":          "OSS-permissive",
    "indicative_price_band":    "free",
    "ttv_weeks":                None,
    "switching_cost":           "low",
    "ip_risk":                  "not_assessed",
    "patent_ids":               [],
    "retraction_check":         "not_checked",
    "correction_status":        None,
    "journal_quality":          "arxiv-only",
    "url_primary":              "https://cs.gmu.edu/~eclab/projects/mason/",
    "url_archived":             None,
    "local_snapshot_sha256":    None,
    "provisional":              False,
    "record_version":           1,
    "created_at":               "2026-05-14T00:00:00+00:00",
    "updated_at":               "2026-05-14T00:00:00+00:00",
    "created_by_agent":         "programmer",
    "dedup_key":                "",   # upsert script computes this; field ignored
    "evidence_quotes":          [],
    "notes":                    None,
}


def run_test() -> dict:
    # 1. Pipe CANDIDATE through upsert_candidate.py
    proc = subprocess.run(
        [sys.executable, str(UPSERT_SCRIPT)],
        input=json.dumps(CANDIDATE),
        capture_output=True,
        text=True,
        check=True,
    )
    upsert_result: dict = json.loads(proc.stdout.strip())
    stored_dedup_key: str = upsert_result["dedup_key"]
    candidate_id: int = upsert_result["candidate_id"]

    # 2. Independent dedup_key re-derivation and byte-equality check
    expected_dedup_key: str = _compute_dedup_key_independent(CANDIDATE["name"])
    dedup_key_match: bool = stored_dedup_key == expected_dedup_key

    # 3. Query DB and verify field round-trip
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT * FROM survey_candidates WHERE dedup_key = ?",
        (stored_dedup_key,),
    ).fetchone()
    conn.close()

    fields_match: bool = (
        row is not None
        and row["name"]                      == CANDIDATE["name"]
        and row["vendor_or_authors"]         == CANDIDATE["vendor_or_authors"]
        and row["year"]                      == CANDIDATE["year"]
        and row["vertical"]                  == CANDIDATE["vertical"]
        and row["formalism"]                 == CANDIDATE["formalism"]
        and bool(row["strict_ontology"])     == CANDIDATE["strict_ontology"]
        and bool(row["schema_data_separation"]) == CANDIDATE["schema_data_separation"]
        and row["deployment_tier"]           == CANDIDATE["deployment_tier"]
        and row["evidence_class"]            == CANDIDATE["evidence_class"]
        and row["state_source"]              == CANDIDATE["state_source"]
        and bool(row["event_model_present"]) == CANDIDATE["event_model_present"]
        and row["rescheduling_latency_band"] == CANDIDATE["rescheduling_latency_band"]
        and row["industrial_partner"]        == CANDIDATE["industrial_partner"]
        and row["dataset"]                   == CANDIDATE["dataset"]
        and row["license"]                   == CANDIDATE["license"]
        and row["licensing_model"]           == CANDIDATE["licensing_model"]
        and row["indicative_price_band"]     == CANDIDATE["indicative_price_band"]
        and row["ttv_weeks"]                 == CANDIDATE["ttv_weeks"]
        and row["switching_cost"]            == CANDIDATE["switching_cost"]
        and row["ip_risk"]                   == CANDIDATE["ip_risk"]
        and json.loads(row["patent_ids"])    == CANDIDATE["patent_ids"]
        and row["retraction_check"]          == CANDIDATE["retraction_check"]
        and row["correction_status"]         == CANDIDATE["correction_status"]
        and row["journal_quality"]           == CANDIDATE["journal_quality"]
        and row["url_primary"]               == CANDIDATE["url_primary"]
        and row["url_archived"]              == CANDIDATE["url_archived"]
        and row["local_snapshot_sha256"]     == CANDIDATE["local_snapshot_sha256"]
        and bool(row["provisional"])         == CANDIDATE["provisional"]
        and row["record_version"]            == CANDIDATE["record_version"]
        and row["created_by_agent"]          == CANDIDATE["created_by_agent"]
        and json.loads(row["evidence_quotes"]) == CANDIDATE["evidence_quotes"]
        and row["dedup_key"]                 == stored_dedup_key
    )

    roundtrip_pass: bool = dedup_key_match and fields_match

    return {
        "roundtrip_pass": roundtrip_pass,
        "dedup_key_match": dedup_key_match,
        "fields_match": fields_match,
        "candidate_id": candidate_id,
    }


if __name__ == "__main__":
    result = run_test()
    print(json.dumps(result))
