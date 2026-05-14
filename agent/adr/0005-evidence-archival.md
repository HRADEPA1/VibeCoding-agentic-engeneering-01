# ADR-0005 — Evidence Archival, Soft-Archive Fallback & Drift Detection

- **Date:** 2026-05-14
- **Status:** Accepted
- **Sprint:** 1 (Step 2)
- **Owner:** architect

---

## 1. Context

Every R1/R2 source URL must remain reproducibly retrievable for Sprint 3 re-verification. Vendor pages are notorious for silent edits or 404 within 90 days. Sprint 0 confirmed `web.archive.org/save` returns HTTP 200, but Save-Page-Now (SPN) is rate-limited and intermittently returns 429/503 for paywalled or JS-heavy targets.

We need:

1. A retry/back-off policy for SPN.
2. A **soft-archive fallback** when SPN cannot save the page (paywalls, JS apps, robots.txt deny).
3. A **drift detection** pass in Sprint 3 — re-fetch and re-hash, compare against the snapshot taken at long-list time.
4. A **re-verification protocol** for every R1/R2 URL in Sprint 3 step 2.

---

## 2. Decision

### 2.1 Wayback Save-Page-Now retry/back-off policy

Per URL, attempt up to **3** SPN saves with exponential back-off:

| Attempt | Delay before attempt | Action on success | Action on failure |
|---|---|---|---|
| 1 | 0 s | Record `url_archived` | Wait 5 s, retry |
| 2 | 5 s | Record `url_archived` | Wait 30 s, retry |
| 3 | 30 s | Record `url_archived` | Wait 120 s, retry once; on final failure → soft-archive |

After 3 failed attempts → **soft-archive fallback** (§2.2). Total budget per URL ≤ 165 s wall-clock.

### 2.2 Soft-archive fallback

If SPN unavailable after retry budget:

1. `curl -L -A "Mozilla/5.0 VibeCoding-Survey/1.0" -o tmp.html <url>`.
2. `sha256sum tmp.html` → `<sha>`.
3. `mv tmp.html data/snapshots/<sha>.html` (mkdir -p `data/snapshots/` first; programmer task in Step 3).
4. Set `local_snapshot_sha256 = <sha>` on the candidate; leave `url_archived = null`.
5. Add an entry to `notes`: `"Soft-archived 2026-05-14; SPN failed 3x"`.

Snapshots committed to git via `.gitignore` exception (programmer adds `!data/snapshots/`).

### 2.3 Drift detection (Sprint 3 step 2)

For every candidate with `url_archived` OR `local_snapshot_sha256`:

1. Re-fetch the original `url_primary`.
2. Compute `sha256` of normalised body (strip `<script>`, `<style>`, comments; collapse whitespace).
3. Compare to the recorded `local_snapshot_sha256` (or, if archived only, fetch the Wayback copy and hash it the same way).
4. If hashes differ → **drift detected**:
   - Append a row to `drift_log` (table provisioned in ADR-0003 §3): `(candidate_id, checked_at, old_sha256, new_sha256, drift_detected=1, action_taken='refresh')`.
   - Refresh the archive (re-run §2.1).
   - Update `local_snapshot_sha256` and bump `record_version` to 4.
5. If hashes match → log `drift_detected=0`, `action_taken='no_op'`.

### 2.4 Re-verification protocol

Sprint 3 step 2 re-checks every R1/R2 URL:

- Confirm the deployment claim is still in the page text (substring match on the verbatim quote stored in `evidence_quotes`).
- If the quote is no longer present → demote `evidence_class` by one rung (R1→R2, R2→R3) and bump `record_version`.
- If the page now 404s → fall back to the archived copy; if both are gone, demote to R5 and flag `provisional=true`.

### 2.5 Pipeline diagram

```mermaid
flowchart LR
    A[Candidate URL] --> B{SPN attempt 1}
    B -- 200 OK --> Z[url_archived set]
    B -- fail --> C[wait 5s]
    C --> D{SPN attempt 2}
    D -- 200 OK --> Z
    D -- fail --> E[wait 30s]
    E --> F{SPN attempt 3}
    F -- 200 OK --> Z
    F -- fail --> G[wait 120s, retry once]
    G -- 200 OK --> Z
    G -- fail --> H[Soft-archive:<br/>curl + sha256<br/>data/snapshots/]
    H --> I[local_snapshot_sha256 set]
    Z --> J[Sprint 3 step 2:<br/>re-fetch + hash]
    I --> J
    J --> K{hash match?}
    K -- yes --> L[drift_log: no_op]
    K -- no --> M[drift_log: refresh<br/>+ re-archive<br/>+ bump record_version]

    style Z fill:#bbf7d0
    style I fill:#fde68a
    style M fill:#fecaca
```

---

## 3. Consequences

**Positive**

- Every R1/R2 source has at least one retrievable copy (SPN OR local SHA-256).
- Drift detection catches silent vendor edits without manual diff review.
- Re-verification protocol gives a defensible answer to "was this still true 30 days later?".

**Negative / costs**

- Soft-archive snapshots inflate repo size — typical HTML page is 50-200 KB; ≤90 candidates × ≤3 sources = ~50 MB worst case. Acceptable; not committed to LFS yet.
- 3-attempt SPN policy can take up to 165 s per URL × N URLs — bounded by Sprint 1 call cap (55 calls).

---

## 4. Rejected alternatives

| Alternative | Rejected because |
|---|---|
| **Single SPN attempt, no fallback** | Wayback's 429 rate is non-trivial; would lose ~10-20% of evidence. |
| **PDF render via headless Chrome instead of HTML snapshot** | Adds Chrome dependency; SHA-256 of rendered PDFs is unstable across Chrome versions. |
| **Trust Google Cache as fallback** | Google Cache was deprecated in 2024. |
| **Manual screenshot per URL** | Not reproducible; not auditable. |
| **No drift detection — accept Sprint-1 snapshot as ground truth** | A 90-day-old vendor page is likely to have changed; H3 thresholds become unverifiable. |

---

## 5. References

- ADR-0002 (`url_archived`, `local_snapshot_sha256`, `evidence_quotes`).
- ADR-0003 (`drift_log` table).
- ADR-0006 (Wayback fits in the fallback tree as the universal archival sink).
- Sprint 1 step 5 pilot will exercise §2.1 and §2.2 against 5 candidates.
