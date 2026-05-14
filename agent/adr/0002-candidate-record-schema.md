# ADR-0002 — CandidateRecord v1.1 Schema

- **Date:** 2026-05-14
- **Status:** Accepted
- **Sprint:** 1 (Step 2)
- **Owner:** architect
- **Companion artefact:** `agent/contracts/candidate-record.v1.1.schema.json`

---

## 1. Context

Sprint 0 used an ad-hoc CandidateRecord v1 (≈14 fields) for the pilot. After the Sprint 1 step 1 readiness review, the project-leader flagged five gaps:

1. No commercial-axis fields (price band, licence model, switching cost) → buy-vs-build verdict (ADR-0000 §6) cannot be computed.
2. No IP risk fields → patent-scan output (Sprint 2 step 5) has nowhere to land.
3. No archival fields → re-verification protocol (ADR-0005) cannot be audited.
4. No record_version → no audit trail for tier promote/demote.
5. No `evidence_quotes` array → reviewers cannot reproduce the tier assignment without re-reading the source.

CandidateRecord **v1.1** closes those gaps. The schema is frozen for Sprint 1; any extension goes to v2 (Sprint 2 enrichment).

---

## 2. Decision

### 2.1 Field enumeration (≥25 fields)

| # | Field | Type | Required | Description / constraint |
|---|---|---|---|---|
| 1 | `id` | string (UUIDv4) | yes | Stable primary key. |
| 2 | `name` | string | yes | Canonical system / paper title. |
| 3 | `vendor_or_authors` | string | yes | Comma-separated. |
| 4 | `year` | integer | yes | 1990 ≤ year ≤ 2026. |
| 5 | `vertical` | string | yes | Must contain `assembly` (Sprint 0 scope). |
| 6 | `formalism` | enum | yes | `CP/OR` \| `PDDL/HTN` \| `MAS` \| `hybrid_neuro_symbolic` \| `other`. |
| 7 | `strict_ontology` | bool | yes | True iff a retrievable T-Box artefact exists. |
| 8 | `schema_data_separation` | bool | yes | REQUIRED for S2/S3; see ADR-0001 §2.1. |
| 9 | `deployment_tier` | enum | yes | `S1` \| `S2` \| `S3`. |
| 10 | `evidence_class` | enum | yes | `R1` \| `R2` \| `R3` \| `R4` \| `R5`. |
| 11 | `state_source` | enum | yes | `OPC-UA` \| `MQTT/IoT` \| `MES_API` \| `ERP_API` \| `simulation` \| `manual` \| `not_reported`. |
| 12 | `event_model_present` | bool | yes | Has the candidate published an event model (CloudEvents, AsyncAPI, etc.)? |
| 13 | `rescheduling_latency_band` | enum | yes | `<1min` \| `1-10min` \| `10-60min` \| `>60min` \| `not_reported`. |
| 14 | `industrial_partner` | string \| null | yes | Named OEM/Tier-1 partner; `null` if none. |
| 15 | `dataset` | string \| null | yes | Public benchmark/dataset name; `null` if proprietary or none. |
| 16 | `license` | string | yes | SPDX identifier or `proprietary` / `unknown`. |
| 17 | `licensing_model` | enum | yes | `OSS-permissive` \| `OSS-copyleft` \| `commercial-perpetual` \| `commercial-subscription` \| `dual` \| `unknown`. |
| 18 | `indicative_price_band` | enum | yes | `free` \| `<10k€` \| `10-100k€` \| `100k-1M€` \| `>1M€` \| `unknown`. |
| 19 | `ttv_weeks` | number \| null | yes | Time-to-value in weeks (vendor- or paper-reported); `null` if unknown. |
| 20 | `switching_cost` | enum | yes | `low` \| `medium` \| `high`. |
| 21 | `ip_risk` | enum | yes | `high` \| `medium` \| `low` \| `not_assessed`. |
| 22 | `patent_ids` | array<string> | yes | EPO/USPTO IDs from Sprint 2 step 5; `[]` until then. |
| 23 | `retraction_check` | enum | yes | `clean` \| `retracted` \| `corrected` \| `not_checked`. |
| 24 | `correction_status` | string \| null | yes | Free-text note when `retraction_check != clean`. |
| 25 | `journal_quality` | enum | yes | `top-tier` \| `mid-tier` \| `workshop` \| `arxiv-only` \| `vendor-blog` \| `unknown`. |
| 26 | `url_primary` | string (URI) | yes | Canonical source URL. |
| 27 | `url_archived` | string (URI) \| null | yes | Wayback Save-Page-Now URL. |
| 28 | `local_snapshot_sha256` | string \| null | yes | SHA-256 hex digest if soft-archived (ADR-0005). |
| 29 | `provisional` | bool | yes | True for single-source R1 routed to caution tier. |
| 30 | `record_version` | integer | yes | 1 = pilot, 2 = long-list v1.1, 3 = enriched, 4 = re-verified. |
| 31 | `created_at` | string (ISO-8601) | yes | Audit. |
| 32 | `updated_at` | string (ISO-8601) | yes | Audit. |
| 33 | `created_by_agent` | string | yes | One of: `researcher`, `project-leader`, `architect`, `programmer`, `tester`. |
| 34 | `dedup_key` | string | yes | Output of normalisation algorithm in §2.2. UNIQUE in DB. |
| 35 | `evidence_quotes` | array<string> | yes | ≤5 entries; each ≤500 chars; verbatim from `url_primary`. |
| 36 | `notes` | string | no | Free-text reviewer notes. |

### 2.2 Dedup-key normalisation algorithm

Steps applied in order:

1. **Unicode NFKC** — collapse compatibility forms (e.g. fullwidth → ASCII).
2. **Casefold** (`str.casefold()` in Python; not `lower()`).
3. **Strip punctuation** — drop characters in Unicode category `P*` plus `™®©`.
4. **Collapse whitespace** — `re.sub(r"\s+", " ", s).strip()`.
5. **Transliterate diacritics** — `unicodedata.normalize("NFKD", s)` → drop combining marks.
6. **Drop subtitle** — if `s` contains `:` or `—` (em-dash) or ` - ` (spaced hyphen), keep only the prefix before the first such marker.

**Worked example:**

| Step | Value |
|---|---|
| Input | `"ADACOR² — An Adaptive Holonic Control Architecture for Distributed Manufacturing Systems"` |
| 1. NFKC | `"ADACOR² — An Adaptive Holonic Control Architecture for Distributed Manufacturing Systems"` |
| 2. Casefold | `"adacor² — an adaptive holonic control architecture for distributed manufacturing systems"` |
| 3. Strip punctuation | `"adacor² — an adaptive holonic control architecture for distributed manufacturing systems"` (em-dash kept for step 6) |
| 4. Collapse whitespace | (no change) |
| 5. Transliterate diacritics | `"adacor2 — an adaptive holonic control architecture for distributed manufacturing systems"` (² → 2 via NFKD compatibility) |
| 6. Drop subtitle (at `—`) | `"adacor2"` |
| **Final `dedup_key`** | `"adacor2"` |

Two candidates with `dedup_key = "adacor2"` collide on the UNIQUE index and trigger the upsert path in ADR-0003.

### 2.3 Enumerations chartered in this ADR

- `evidence_class ∈ {R1, R2, R3, R4, R5}` where:
  - `R1` = deployed AND corroborated by two independent sources.
  - `R2` = deployed (one source) OR pilot.
  - `R3` = research prototype, no industrial trial.
  - `R4` = position paper / vision.
  - `R5` = tutorial, blog, or marketing-only.
- `ip_risk ∈ {high, medium, low, not_assessed}` — assigned in Sprint 2 step 5 patent scan.
- `licensing_model ∈ {OSS-permissive, OSS-copyleft, commercial-perpetual, commercial-subscription, dual, unknown}`.

### 2.4 Record-version lifecycle

```mermaid
stateDiagram-v2
    [*] --> v1_pilot : Sprint 0 pilot insert
    v1_pilot --> v1_1_longlist : Sprint 1 step 6 (schema upgrade)
    v1_1_longlist --> v2_enriched : Sprint 2 step 1 enrichment
    v2_enriched --> v3_reverified : Sprint 3 step 2 re-verification
    v3_reverified --> [*] : Final shortlist freeze

    v1_1_longlist --> v1_1_longlist : tier promote / demote (audit only)
    v2_enriched --> v2_enriched : patent_ids appended
    v3_reverified --> v3_reverified : drift refresh (ADR-0005)
```

### 2.5 JSON Schema artefact

The machine-readable schema is at `agent/contracts/candidate-record.v1.1.schema.json` (JSON Schema 2020-12). Tester validates every researcher payload against it before project-leader consumes the data.

---

## 3. Consequences

**Positive**

- All downstream verdict logic (buy-vs-build, ranking, patent-flag) has a single source of truth.
- `dedup_key` algorithm survives Unicode edge cases (ADACOR² vs ADACOR2) and subtitle drift ("MASON" vs "MASON: A Manufacturing's Semantics ONtology").
- `record_version` gives a free audit trail without a separate history table.

**Negative / costs**

- 36 fields is a lot to fill per candidate. Mitigation: most v1.1 fields default to `not_reported` / `unknown` / `null` and are only mandatory at shortlist time.
- JSON Schema validation adds ~50 ms per record to the tester pipeline — acceptable for ≤90 candidates.

---

## 4. Rejected alternatives

| Alternative | Rejected because |
|---|---|
| **Keep CandidateRecord v1 (14 fields)** | Cannot compute buy-vs-build verdict; cannot land patent scan output. |
| **Store evidence quotes in a separate `quotes` table** | Adds JOIN cost for negligible normalisation gain at n ≤ 90 rows. |
| **Use natural key (name+vendor+year) instead of `dedup_key`** | Fails on ADACOR vs ADACOR² and on title casing drift. |
| **Soft-delete via `deleted_at` column** | Survey is one-shot; hard delete (ON CONFLICT … DO UPDATE) is simpler. |
| **Open-ended `attributes` JSON column instead of fixed enums** | Defeats the purpose of a frozen schema; rubric scoring becomes ad-hoc. |

---

## 5. References

- ADR-0001 (tier ladder definitions).
- ADR-0003 (DB migration consumes this schema).
- ADR-0004 (ranking rubric reads `deployment_tier`, `evidence_class`, etc.).
- ADR-0005 (`url_archived`, `local_snapshot_sha256`).
- ADR-0007 (inter-agent JSON contracts reference this schema for nested payloads).

---

## Revision 2026-05-14 — Composite dedup_key (post Sprint 1 Step 4 gate failure)

### R1. Gate failure observed

The Sprint 1 Step 4 design-validation gate **FAILED**. Two distinct candidates collided on the (then) title-only `dedup_key = "mason"`:

| Candidate | Authors | Year | Original `name` | Old `dedup_key` |
|---|---|---|---|---|
| Already at `candidate_id=1` | Luke et al. | 2005 | `MASON: Multi-Agent Simulator Of Neighborhoods — Industrial` | `mason` |
| Attempted insert | Lemaignan et al. | 2006 | `MASON: A proposal for an Ontology of Manufacturing Domain` | `mason` |

Result: the Lemaignan-2006 row triggered the `ON CONFLICT(dedup_key) DO UPDATE` branch in ADR-0003 §2.4 and **overwrote** the Luke-2005 Multi-Agent Simulator entry with manufacturing-ontology content. Both papers were lost as independent rows. The subtitle-drop step (old §2.2 step 6) is the proximate cause: after `:` and `—` truncation, both titles collapse to the head token `mason`.

This is a P0 schema defect: two genuinely distinct works with the same head acronym are not duplicates.

### R2. New `dedup_key` formula (composite)

```
dedup_key = f"{name_norm}|{first_author_surname_norm}|{year}"
```

where each segment is computed as follows.

#### R2.1 `name_norm`

Use the existing title normalisation pipeline (re-documented canonically in §R3 below) — output is unchanged for the title axis.

#### R2.2 `first_author_surname_norm`

1. Read `vendor_or_authors`. Split on the first occurrence of any of `,`, `;`, ` and ` (in that priority order) — the prefix is the first author.
2. Detect order:
   - If the first-author prefix contains a comma (e.g. `Luke, Sean`), the **surname is the substring before the comma**.
   - Otherwise (e.g. `Sean Luke`), the **surname is the last whitespace-separated token**.
3. Apply: NFKC → casefold → NFKD+ASCII (drop combining marks) → strip Unicode `P*` punctuation plus `™®©` → collapse whitespace.

#### R2.3 `year`

Use the integer `year` field as a decimal string (`str(year)`). If `year` is missing or non-numeric, use the literal `na`.

#### R2.4 Segment separator

The literal pipe character `|`. Pipes must not appear inside any segment; the normalisation pipeline strips punctuation (category `P*`) which includes `|` (category `Po`), so the invariant holds.

### R3. Canonical step order (matches implementation)

The previously documented six-step order (§2.2) is **deprecated** — it does not match the order the programmer actually shipped. The canonical order is:

1. **NFKC** — `unicodedata.normalize("NFKC", s)`.
2. **Drop subtitle** — keep prefix before the first of `:`, `—` (em-dash) or ` - ` (spaced hyphen). Done *before* casefolding so that em-dash detection is not affected by combining-mark normalisation later.
3. **Casefold** — `s.casefold()`.
4. **NFKD + ASCII** — `unicodedata.normalize("NFKD", s)` then drop combining marks (category `Mn`). Yields ASCII for Latin diacritics; non-Latin scripts pass through.
5. **Strip punctuation** — drop characters in Unicode category `P*` plus `™®©`.
6. **Collapse whitespace** — `re.sub(r"\s+", " ", s).strip()`.

The deprecated §2.2 ordering remains in the document for historical reference but **must not** be used for new code. Any divergence between the deprecated order and the canonical order above is resolved in favour of this canonical order.

### R4. Worked examples

| Input | `name_norm` | `first_author_surname_norm` | `year` | Composite `dedup_key` |
|---|---|---|---|---|
| `MASON: Multi-Agent Simulator Of Neighborhoods — Industrial` by `Sean Luke, Claudio Cioffi-Revilla, ...`, 2005 | `mason` | `luke` | `2005` | `mason\|luke\|2005` |
| `MASON: A proposal for an Ontology of Manufacturing Domain` by `Lemaignan, S.; Siadat, A.; Dantan, J.-Y.; Semenenko, A.`, 2006 | `mason` | `lemaignan` | `2006` | `mason\|lemaignan\|2006` |
| `ADACOR² — An Adaptive Holonic Control Architecture for Distributed Manufacturing Systems` by `Leitão, P.`, 2008 | `adacor2` | `leitao` | `2008` | `adacor2\|leitao\|2008` |

The Luke-2005 vs Lemaignan-2006 collision that triggered the gate failure is now resolved: `mason|luke|2005` ≠ `mason|lemaignan|2006`.

### R5. Legitimate-collision handling

If two candidates still share an identical `(name_norm, first_author_surname_norm, year)` triple, they are *possible* duplicates but not always — e.g. a paper retracted and republished, or a vendor product re-released same year by the same lead. The contract:

1. **Do not auto-overwrite.** The upsert helper must detect the existing row first.
2. **Set `provisional = true`** on the incoming candidate.
3. **Flag for manual review** by appending a note `dedup-collision: <existing_id>` to the candidate's `notes` field.
4. Persist as a *separate* row with a suffix `#2` (and `#3`, `#4` …) appended to the composite `dedup_key` so the UNIQUE index still holds. The suffix is purely a tiebreaker; reviewers resolve by either merging or keeping both.

This pushes the false-positive cost back onto a human reviewer rather than silently dropping data.

### R6. Schema artefact change

`candidate-record.v1.1.schema.json` adds a `pattern` regex on the `dedup_key` field to enforce the composite shape:

```
^[a-z0-9 ]+\|[a-z0-9 ]+\|(\d{4}|na)$
```

(Collision-tiebreaker suffix `#N` is **not** allowed by this pattern; the upsert helper applies the suffix *after* validation, on the way to the DB.)
