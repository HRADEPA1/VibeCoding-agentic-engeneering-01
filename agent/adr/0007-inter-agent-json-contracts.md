# ADR-0007 — Inter-Agent JSON Contracts

- **Date:** 2026-05-14
- **Status:** Accepted
- **Sprint:** 1 (Step 2)
- **Owner:** architect
- **Companion artefacts:** Six `.schema.json` files under `agent/contracts/` (see §3).

---

## 1. Context

CLAUDE.md Token Budget rule 1 mandates **JSON-only stdout** from every subagent. Without per-payload schemas, the tester cannot validate handoffs and downstream agents (project-leader, programmer) end up parsing free-form output, which violates the rule and inflates token use.

Sprint 1 has six distinct agent-to-agent payloads:

1. researcher → tester / project-leader (pilot output, Sprint 1 step 5)
2. researcher → tester / project-leader (long-list output, Sprint 1 step 6)
3. researcher → project-leader (vendor scan, Sprint 1 step 7)
4. researcher → project-leader (enrichment, Sprint 2 step 1)
5. researcher → project-leader (patent scan, Sprint 2 step 5)
6. project-leader → architect / programmer (shortlist, Sprint 2 step 7)

Each is locked into a JSON Schema 2020-12 file. Tester runs `python3 -m jsonschema -i <stdout> <schema>` (or equivalent) before any downstream consumption.

---

## 2. Decision

### 2.1 Naming convention

`agent/contracts/<role>-<purpose>.schema.json`. All schemas use `$schema: "https://json-schema.org/draft/2020-12/schema"`.

### 2.2 Common envelope

Every payload wraps its data in a common envelope:

```json
{
  "agent": "researcher",
  "sprint": 1,
  "step": 5,
  "produced_at": "2026-05-14T22:00:00Z",
  "schema_id": "researcher-pilot-output.v1",
  "call_count": 12,
  "data": { ... }
}
```

The `data` object is schema-specific; the envelope is identical across all six schemas.

### 2.3 Handoff sequence

```mermaid
sequenceDiagram
    participant R as researcher
    participant T as tester
    participant PL as project-leader
    participant A as architect
    participant P as programmer

    R->>T: pilot-output.json (Sprint 1.5)
    T->>T: validate vs schema
    T->>PL: PASS report
    PL->>R: green-light long-list

    R->>T: longlist-output.json (Sprint 1.6)
    T->>T: validate
    T->>PL: PASS

    R->>T: vendor-scan.json (Sprint 1.7)
    T->>PL: PASS

    R->>T: enrichment.json (Sprint 2.1)
    T->>PL: PASS
    R->>T: patent-scan.json (Sprint 2.5)
    T->>PL: PASS

    PL->>A: shortlist.json (Sprint 2.7)
    A->>P: shortlist + ADRs for build phase
```

### 2.4 Schema files (written under `agent/contracts/`)

Six files. Each validates one payload. Programmer references them in tester invocations (Step 3 onwards).

| File | Used by | Sprint step |
|---|---|---|
| `researcher-pilot-output.schema.json` | researcher → tester | 1.5 |
| `researcher-longlist-output.schema.json` | researcher → tester | 1.6 |
| `researcher-vendor-scan.schema.json` | researcher → project-leader | 1.7 |
| `researcher-enrichment.schema.json` | researcher → project-leader | 2.1 |
| `researcher-patent-scan.schema.json` | researcher → project-leader | 2.5 |
| `project-leader-shortlist.schema.json` | project-leader → architect/programmer | 2.7 |

### 2.5 Validation gate

Tester is the gatekeeper. A subagent's stdout is **not consumed downstream until** `jsonschema` validation passes. On failure:

- Tester returns a `FAIL` report with `instance_path` and `validator` from the jsonschema error.
- Researcher re-runs with corrections (no exception path — must conform).
- Three consecutive FAILs escalate to project-leader.

---

## 3. Consequences

**Positive**

- Every handoff is machine-validated; no prose drift between agents.
- Token Budget rule 1 (JSON-only stdout) is mechanically enforced.
- Schemas double as documentation of what each step produces.

**Negative / costs**

- Authoring overhead: 6 schemas × ~30 fields = ~180 properties to define. Mitigated by reusing the CandidateRecord v1.1 schema by `$ref` for nested arrays.
- Strict validation can reject minor field-name typos that a human reviewer would accept; tester must surface schema errors clearly.

---

## 4. Rejected alternatives

| Alternative | Rejected because |
|---|---|
| **Free-form Markdown handoffs** | Violates Token Budget rule 1; not machine-checkable. |
| **TypeScript types** | No TS runtime in the agent harness; would require build step. |
| **Protocol Buffers** | Overkill for n ≤ 90 records and 6 payloads. |
| **One mega-schema for everything** | Couples unrelated payloads; a schema bug in one breaks all handoffs. |
| **Skip tester validation; trust the researcher's JSON** | Single point of failure; one malformed key fans out across the pipeline. |

---

## 5. References

- ADR-0002 (`candidate-record.v1.1.schema.json` is `$ref`-ed by long-list and shortlist schemas).
- ADR-0006 (`resolved_via` field appears in researcher payloads for provenance).
- CLAUDE.md Token Budget rule 1.

---

## Revision 2026-05-14 — Composite dedup_key contract

### R1. Trigger

ADR-0002 §R1 and ADR-0003 §R1 record the Sprint 1 Step 4 gate failure (Luke-2005 vs Lemaignan-2006 conflation on title-only `dedup_key='mason'`). The composite key formula in ADR-0002 §R2 fixes the schema. This revision binds the **inter-agent contract** between programmer (writer) and tester (validator) to that fix.

### R2. Tester assertions on upsert handoffs

For every CandidateRecord that the programmer (or any writer agent) pushes through `upsert_candidate.py`, the tester **MUST** assert all of the following before passing the row downstream:

1. **Action correctness.** When `(name_norm, first_author_surname_norm, year)` of the incoming record is **distinct** from every existing row, the upsert response `action` field MUST equal `"insert"`. A value of `"update"` is a contract violation.
2. **Composite shape.** The persisted `dedup_key` MUST contain exactly two `|` separators, yielding exactly three non-empty segments. Pseudocode:
   ```python
   segments = persisted.dedup_key.split("|")
   assert len(segments) == 3, "must have two pipes"
   assert all(seg.strip() for seg in segments), "no empty segments"
   ```
3. **Pattern match.** The persisted `dedup_key` MUST match `^[a-z0-9 ]+\|[a-z0-9 ]+\|(\d{4}|na)$` (mirrors the JSON Schema `pattern` enforced by `candidate-record.v1.1.schema.json`). Manual-review tiebreakers (`#2`, `#3`, …) are persisted *after* this validation step and so do not appear in the validated payload.
4. **Gate-replay regression.** Each tester run for the writer pipeline MUST execute a fixture that re-pushes the Luke-2005 and Lemaignan-2006 records back-to-back and asserts two rows survive with distinct composite keys.

### R3. Legitimate collisions on the composite key

When the (name_norm, first_author_surname_norm, year) triple legitimately matches an existing row — per ADR-0002 §R5 — the contract changes from "update" to "flag":

- The new candidate's `provisional` field MUST be set to `true`.
- The new candidate's `notes` field MUST contain a `dedup-collision: <existing_id>` marker.
- Writer MUST NOT overwrite the existing row; it persists the new record alongside the existing one with a `#N` tiebreaker suffix appended *post-schema-validation*.
- Tester surfaces the collision in its report so project-leader can route to manual review (ADR-0007 §2.5 escalation path).

### R4. Updated handoff sequence (writer side)

```mermaid
sequenceDiagram
    participant W as writer (researcher/programmer)
    participant H as upsert_candidate.py
    participant DB as data/research.db
    participant T as tester
    participant PL as project-leader

    W->>H: CandidateRecord JSON
    H->>H: compose_dedup_key(name, authors, year)
    H->>DB: SELECT id FROM survey_candidates WHERE dedup_key = :composite
    alt no match
        H->>DB: INSERT
        H-->>W: {action: "insert", row}
    else exact composite match (legitimate collision)
        H->>H: set provisional=true; append #N suffix; note dedup-collision
        H->>DB: INSERT (with suffixed key)
        H-->>W: {action: "insert_collision", row, collides_with}
    end
    W->>T: stdout {row, action}
    T->>T: assert action=='insert' or 'insert_collision'
    T->>T: assert dedup_key pattern (3 segments, regex match)
    T->>T: run gate-replay fixture
    T-->>PL: PASS / FAIL report
```

### R5. Schema change cross-reference

`agent/contracts/candidate-record.v1.1.schema.json` now carries:

```json
"dedup_key": {
  "type": "string",
  "minLength": 1,
  "maxLength": 300,
  "pattern": "^[a-z0-9 ]+\\|[a-z0-9 ]+\\|(\\d{4}|na)$"
}
```

The regex is intentionally strict — tiebreaker suffixes live in DB only, never in agent payloads.
