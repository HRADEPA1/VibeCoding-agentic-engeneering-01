# ADR-0001 — Candidate Taxonomy & S1/S2/S3 Strictness Ladder

- **Date:** 2026-05-14
- **Status:** Accepted
- **Sprint:** 1 (Step 2)
- **Owner:** architect
- **Scope reminder:** ASSEMBLY ONLY (per Sprint 0). Disassembly and metal_coating cited as white-space findings only.

---

## 1. Context

The survey hypothesis (H1, see `documentation/hypotheses.md`) asks whether *ontology-driven dynamic scheduling* exists as a deployable capability for assembly. The literature uses "ontology" loosely — from glossary-level vocabularies in vendor white-papers up to fully reified A-Box state consumed by a planner at runtime. Without a discriminating ladder we will conflate marketing prose with genuine ontology-native systems and inflate the long-list, distorting the ranking rubric (ADR-0004) and the buy-vs-build verdict (ADR-0000 §6).

Sprint 0 confirmed two failure modes in prior surveys:

1. **False positives** — papers using OWL terminology to *describe* a scheduler, with no T-Box/A-Box separation, ranked alongside true ontology-native systems.
2. **False negatives** — strong CP/MAS systems with *implicit* ontologies (e.g. PROSA holonic types) excluded because they do not advertise OWL.

We need a **strictness ladder** that (a) is enforceable from a candidate's documentation, (b) distinguishes lexical use from semantic use, and (c) maps cleanly onto the `deployment_tier` enumeration in CandidateRecord v1.1 (ADR-0002).

---

## 2. Decision

Adopt a three-tier strictness ladder — **S1 / S2 / S3** — applied per candidate at long-list time and re-asserted at shortlist time. The tier is the value of the `deployment_tier` field in CandidateRecord v1.1.

### 2.1 Tier definitions

| Tier | Name | Discriminating criteria (ALL must hold) | Falsifiers |
|---|---|---|---|
| **S1** | Ontology-described scheduling | (i) Uses ontology vocabulary (OWL, RDF, "ontology", "knowledge graph") in documentation. (ii) NO formal T-Box published or referenced. (iii) Scheduling logic written against native data structures (lists, dicts, relational rows), not A-Box assertions. | If a `.owl/.ttl` artefact exists AND is loaded into the planner → upgrade to S2. |
| **S2** | Ontology-driven scheduling | (i) Explicit T-Box published (`.owl`, `.ttl`, SHACL, or equivalent JSON-LD context). (ii) Schema/data separation enforced (`schema_data_separation = true` REQUIRED). (iii) Reasoning hooks present — at minimum subsumption or SHACL validation invoked during scheduling pre/post-processing. (iv) Planner *consumes* the schema (e.g. constraint generation from class restrictions) but A-Box updates do NOT trigger replanning at runtime. | If A-Box deltas trigger replanning loop within the running planner → upgrade to S3. If no T-Box artefact is retrievable → downgrade to S1. |
| **S3** | Ontology-native scheduling | (i) All S2 criteria. (ii) Planner consumes A-Box assertions at runtime (not only at compile/load). (iii) Replanning is triggered by **ontology-state events** (e.g. SPARQL Update, RDF stream, SHACL violation) with documented latency. (iv) `state_source` is one of {OPC-UA, MQTT/IoT, MES_API, ERP_API} mapped through an ontology adapter — not direct DB polling. | If replanning is only batch / nightly / human-triggered → downgrade to S2. |

### 2.2 Discriminating evidence required (per tier)

| Tier | Minimum evidence to assert | Where to look |
|---|---|---|
| S1 | A primary doc using "ontology" terminology. | Vendor site, paper abstract. |
| S2 | A retrievable T-Box artefact + a code/architecture diagram showing it being loaded. | GitHub repo, supplementary material, Zenodo deposit. |
| S3 | An event log, sequence diagram, or runtime trace showing A-Box delta → replan within `rescheduling_latency_band`. | Industrial case study, deployed-system paper, vendor demo video. |

### 2.3 Concrete examples (preliminary, to be confirmed in Sprint 1 step 5 pilot)

| System | Expected tier | Justification |
|---|---|---|
| **PROSA** (holonic manufacturing reference architecture) | S1 (provisional) | Uses ontological terminology for holon classes; no published OWL T-Box; scheduling logic in agent-internal data structures. |
| **ADACOR** (adaptive holonic control) | S1 → S2 if ADACOR² extension cited | ADACOR² adds an explicit ontology layer; original ADACOR is S1. |
| **MASON** (Manufacturing's Semantics ONtology) | S2 | Formal OWL T-Box exists and has been used by downstream schedulers; runtime A-Box consumption rarely demonstrated. |
| **ROSPlan** | S2 | PDDL is the formal schema; KB node maintains world state; replanning triggered by problem-update calls but typically not by streaming events. |
| **OWL-S scheduling pipelines** (academic) | S2 → S3 in specific deployments | Process model in OWL-S; whether the planner reacts to A-Box deltas at runtime depends on the implementation. |
| **OptaPlanner / Timefold** | S1 | Domain model is Java/Kotlin POJOs; "knowledge" is configuration, not an ontology. |
| **IBM ILOG CPLEX CP Optimizer** | S1 | OPL is a modelling language, not an ontology; no T-Box/A-Box split. |
| **Siemens Opcenter APS** | S1 | Vendor uses "knowledge model" rhetorically; no published T-Box. |

> **Scope note:** PROSA, ADACOR, MASON examples are evaluated *as applied to assembly*. Their use in disassembly literature is recorded as a white-space finding only (Sprint 0 scope ruling).

### 2.4 Taxonomy diagram

```mermaid
flowchart TD
    Start([Candidate enters long-list]) --> Q1{Uses ontology<br/>terminology?}
    Q1 -- No --> Out[Excluded:<br/>not on-topic]
    Q1 -- Yes --> Q2{Retrievable<br/>T-Box artefact?}
    Q2 -- No --> S1[S1: Ontology-described<br/>scheduling]
    Q2 -- Yes --> Q3{schema_data_separation<br/>= true?}
    Q3 -- No --> S1
    Q3 -- Yes --> Q4{A-Box consumed<br/>at runtime?}
    Q4 -- No --> S2[S2: Ontology-driven<br/>scheduling]
    Q4 -- Yes --> Q5{Replanning triggered<br/>by ontology-state event?}
    Q5 -- No --> S2
    Q5 -- Yes --> S3[S3: Ontology-native<br/>scheduling]

    style S1 fill:#fde68a,stroke:#92400e
    style S2 fill:#bfdbfe,stroke:#1e40af
    style S3 fill:#bbf7d0,stroke:#166534
    style Out fill:#fecaca,stroke:#991b1b
```

### 2.5 Enumerations chartered in this ADR

- `deployment_tier ∈ {S1, S2, S3}` — set per candidate at long-list time, re-asserted at shortlist.
- `rescheduling_latency_band ∈ {<1min, 1-10min, 10-60min, >60min, not_reported}` — required for S3 assertion; for S1/S2 may be `not_reported`.
- `state_source ∈ {OPC-UA, MQTT/IoT, MES_API, ERP_API, simulation, manual, not_reported}` — for S3 must be one of the first four (mapped through an ontology adapter).

---

## 3. Consequences

**Positive**

- Eliminates lexical-only matches from long-list ranking, restoring signal-to-noise for H1.
- Ladder is enforceable from public documentation alone (no source-code audit required).
- Maps 1:1 onto a single CandidateRecord field (`deployment_tier`), so SQL queries stay simple.

**Negative / costs**

- Some borderline systems (e.g. ADACOR²) require a vendor-version disambiguation step at long-list time — adds ~5 min per candidate.
- S3 examples are expected to be sparse (Sprint 0 prediction: ≤3 in the long-list); shortlist diversity may suffer if S3 quota is rigid.

**Risk mitigations**

- Borderline cases default to the *lower* tier and carry `provisional = true` until Sprint 2 enrichment.
- A "promote/demote" audit trail is kept via `record_version` increments (ADR-0002 §2.4).

---

## 4. Rejected alternatives

| Alternative | Rejected because |
|---|---|
| **Binary "uses ontology yes/no"** | Conflates PROSA with MASON; destroys the very signal H1 depends on. |
| **5-tier ladder (S1-S5)** matching FAIR-style maturity | Over-engineers for a 90-candidate long-list; inter-tier disagreement will dominate the scoring noise. |
| **Tier inferred automatically from keyword density** | Rewards verbose marketing prose; produces inverse-correlation with actual ontology depth. |
| **Tier assigned only at shortlist** (skip at long-list) | Forces ranker to score 90 candidates with mixed semantics; rubric weights become uninterpretable. |
| **Use FAIR vocabulary maturity model directly** | FAIR is data-publication oriented, not runtime-consumption oriented; misses the A-Box-at-runtime distinction central to S3. |

---

## 5. References

- ADR-0000 §6 (verdict logic and decision rule).
- ADR-0002 (CandidateRecord v1.1 schema).
- ADR-0004 (ranking rubric — `Deployment` weight uses `deployment_tier`).
- `documentation/hypotheses.md` — H1, H2.
