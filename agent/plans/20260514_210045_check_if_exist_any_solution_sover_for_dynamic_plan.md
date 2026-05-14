# Plan: Sprint Backlog: Ontology-Driven Dynamic Planning & Scheduling — Industry Solver Survey (v3)

**Task:** Produce a ranked, evidence-backed survey of existing solvers/frameworks for dynamic planning and scheduling in discrete manufacturing (assembly, disassembly, metal coating lines) where the domain is represented as an ontology (schema + data, applied to different instances), distinguishing real, deployed applications from purely hypothetical/academic proposals, framed against a falsifiable commercial hypothesis. **One real-world deployment is sufficient** to validate the framing.
**Complexity:** High
**Estimated sprints:** 3 (+ 1-day pre-Sprint-1 demand probe)
**Date:** 2026-05-14
**Revision:** v3 — incorporates user feedback (one R1 = sufficient; "dynamic" = minute-scale replanning on IoT/user-supplied state; "ontology" = schema + data separation; verticals = assembly/disassembly/metal coating; open-access and conference papers prioritised)

---

## Hypothesis (revised — user feedback §1, §2, §3)

> **H1:** At least **one production-grade deployment** exists of an **ontology-driven dynamic scheduler** in discrete manufacturing (assembly, disassembly, or metal coating), where:
> - **"Ontology"** = the domain (machines, tools, robots, locations, products, components, operations, relations) is described by a **formal schema (T-Box)** to which **different instance data (A-Box)** can be applied — schema and data are explicitly separated.
> - **"Dynamic"** = the system **computes the next production steps from the current state**, where state is sourced from **IoT/MES signals** or **user-supplied simulation input**, and **replans within minutes** when state changes.
> - **"Production-grade"** = deployed at a named industrial site with corroborating evidence (peer-reviewed case study, customer talk, or analyst report).

- **Current evidence on file:** None — this survey *is* the evidence-gathering act.
- **Confidence:** N/A (pre-evidence).
- **Riskiest assumption:** That ontology depth (S2+ with explicit schema/data separation) and minute-scale dynamic replanning co-exist in at least one deployed discrete-manufacturing system. If false, the ontology-driven framing must pivot to *"best dynamic scheduler, ontology optional"*.
- **Pre-committed decision rule (set in Sprint 1, applied in Sprint 3):**
  - **Proceed to pilot spike** (backlog Sprint 4) if **≥1 R1 entry** matches discrete-mfg with open or licensable artefacts **AND** demand-side shows **≥3 end-user signals**.
  - **Proceed with caution** (scoped pilot, vendor partnership) if **R1 = 1 with single-source evidence** OR **R1 = 0 AND R2 ≥ 2**.
  - **Pivot to internal-build ADR** if **R1 = 0 AND R2 ≥ 3 AND** demand-side strong.
  - **Pause programme** if **R1 + R2 < 2 OR** demand-side absent.

---

## Questions & Clarifications
- **Industry scope:** Confirmed — **discrete manufacturing only**, with primary focus on **assembly, disassembly, and metal coating lines**. Process/logistics/construction excluded except as adjacent cited works.
- **"Solver" definition:** All paradigms — (a) constraint/OR (CP-SAT, OptaPlanner, OR-Tools) under an ontology layer, (b) AI planners (PDDL/HTN) consuming ontologies, (c) MAS/agent-based, (d) hybrid neuro-symbolic — tagged by category.
- **Ontology formalism:** OWL/RDF, SysML, AutomationML, IEC 62264/B2MML, ISA-95, OntoCAPE, MASON, ADACOR, Asset Administration Shell. **Strictness rubric (S1/S2/S3) revised** to require explicit schema/data (T-Box/A-Box) separation for S2+.
- **"Dynamic" interpretation:** Confirmed — state-driven replanning, **minute-scale latency target** (not sub-minute); state may come from IoT/MES or user simulation input. Both reactive and rolling-horizon qualify.
- **Publication-type priority:** **Open-access first** (arXiv, OpenAlex OA filter, ResearchGate, institutional repositories, Zenodo); then paywalled journals. **Conference proceedings prioritised** (INDIN, ETFA, IEEE CASE, CIRP-CMS, IFAC-MIM, INCOM, IROS, ICRA where relevant).
- **Output format:** Markdown report + CSV + SQLite findings + executive one-pager + buy-vs-build-vs-partner matrix. *Confirm.*
- **Time horizon:** 2015–2026; seminal pre-2015 work (PROSA 1998, ADACOR 2005, MASON) cited as foundational only.
- **Ranking weights (revised):** Deployment 30 / Dynamism rigour 20 / Industrial partner 15 / Reproducibility 15 / Benchmark 10 / Recency 10. *Confirm before charter freeze.*
- **Branch convention:** `docs/ontology-scheduling-survey`. *Confirm.*

## Assumptions
- The user wants a decision-support artefact, not a prototype.
- The agent team has access to Brave Search, WebFetch, `research-mcp` (arXiv + `data/research.db`); access to **Semantic Scholar API**, **CORDIS**, **OpenAlex** (with `is_oa=true` filter), and **CORE** (open-access aggregator) must be confirmed or substituted with WebFetch in Sprint 1.
- "Thesis" in the prompt is read as "candidate solution/paper," not a single PhD thesis.
- Closed-source commercial tools are included as candidates but require **two independent sources** for any R1 placement.
- Ranking is 5-tier: **R1 Production-deployed → R2 Pilot/industrial trial → R3 Lab prototype with real data → R4 Simulation-only → R5 Conceptual/hypothetical**.
- Diagrams Mermaid only per CLAUDE.md. Subagent outputs JSON only per token-budget rules.
- **One** R1 entry is *sufficient* to validate H1 (user feedback); the decision rule still favours redundancy via the "proceed with caution" tier when only one R1 with single-source evidence exists.

---

## Schemas & Rubrics (locked before Sprint 1)

### `CandidateRecord v1.1` (JSON Schema, ADR-001) — revised fields in **bold**

```json
{
  "id": "sha1(normalised_title + first_author_surname + year)",
  "survey_id": "ontology-sched-2026-05",
  "title": "string",
  "year": "integer",
  "venue": "string",
  "venue_type": "journal|conference|workshop|preprint|whitepaper|thesis",
  "open_access": "boolean",
  "oa_url": "string|null",
  "authors": ["string"],
  "doi": "string|null",
  "url_primary": "string",
  "url_archived": "string (web.archive.org snapshot)",
  "formalism": "OWL|RDF|SysML|AutomationML|ISA-95|B2MML|AAS|other|none",
  "strictness": "S1|S2|S3",
  "schema_data_separation": "boolean (true iff T-Box and A-Box are explicitly distinguished)",
  "strict_ontology": "boolean (true iff S2 or S3 AND schema_data_separation)",
  "solver_type": "CP|MILP|SAT|PDDL|HTN|MAS|RL|hybrid|other",
  "industry": "discrete-mfg|process|logistics|robotic-cell|other",
  "vertical": "assembly|disassembly|metal-coating|machining|mixed|other",
  "state_source": "IoT|MES|user-simulation|hybrid|unspecified",
  "dynamism_kind": "reactive|rolling-horizon|both|none",
  "event_model_present": "boolean",
  "rescheduling_latency_seconds": "number|null",
  "rescheduling_latency_band": "sub-second|seconds|minutes|hours|offline|unknown",
  "deployment_tier": "R1|R2|R3|R4|R5",
  "deployment_age_months": "integer|null",
  "evidence_class": "E1|E2|E3|E4|E5|E6",
  "evidence_provenance": "peer_reviewed|vendor_self_reported|independent_analyst|deployment_witnessed",
  "named_site": "string|null",
  "industrial_partner": "string|null",
  "artefact_url": "string|null (GitHub, Zenodo, etc.)",
  "licensing_model": "OSS|per-seat|runtime|SaaS|unknown",
  "indicative_price_band": "string|null",
  "ttv_weeks": "integer|null",
  "integration_effort": "string|null",
  "switching_cost": "low|medium|high|unknown",
  "evidence_snippets": ["string (cap 5, each ≤500 chars)"],
  "score_breakdown": {"deployment": "number", "dynamism": "number", "partner": "number", "reproducibility": "number", "benchmark": "number", "recency": "number", "total": "number"},
  "retraction_check": "clean|retracted|unchecked",
  "record_version": "integer",
  "enriched_at": "ISO-8601 datetime",
  "executed_at": "ISO-8601 datetime (search snapshot)"
}
```

- **Primary key:** `id` = SHA1 of `(normalised_title, first_author_surname, year)`.
- **Storage:** New table `survey_candidates` in `data/research.db`, FK `findings.candidate_id` for evidence rows. Schema migration committed in Sprint 1.
- **Versioning:** Each enrichment pass increments `record_version`; raw + enriched states retained.

### Evidence-class matrix

| Class | Examples | Max tier |
|-------|----------|----------|
| `E1` Peer-reviewed case study with named site | IEEE TII, CIRP Annals, INDIN, ETFA | R1 or R2 |
| `E2` Vendor whitepaper with named customer | Siemens, ABB PDFs | R2 max (R1 only with corroborating E1/E3) |
| `E3` Independent press / analyst | ARC, Gartner, trade press | R2 (corroborating only) |
| `E4` Public GitHub with documented industrial use | README, issues | R2/R3 |
| `E5` Abstract/preprint only | arXiv pre-peer-review | R3/R4 |
| `E6` Author self-claim without external corroboration | Conference slide | R4 max |

### Ontology strictness spectrum (revised — schema/data separation required for S2+)

| Level | Criterion | `strict_ontology` |
|-------|-----------|-------------------|
| `S3` Full formal ontology | OWL-DL/OWL-2 + reasoner; AutomationML with AML schema; AAS sub-models; PDDL types mapped to OWL — **with explicit T-Box (schema) / A-Box (instance data) separation, allowing different data to be applied to the same schema** | true |
| `S2` Semi-formal | ISA-95/B2MML, IEC 62264 without reasoning; UML/OCL — **with explicit schema/instance separation** | true |
| `S1` Informal | ER schema, relational class hierarchy, "ontology" in title only, or schema/data conflated | false |

### Dynamism rigour rubric (revised — minute-scale acceptable per user feedback)

| Band | Definition | Score contribution |
|------|-----------|-------------------|
| `sub-second` | Closed-loop control-grade rescheduling | 1.0 |
| `seconds` | Reactive replanning on cell controller | 0.9 |
| `minutes` | **Replans on state change, target horizon ≤ user expectation** | **0.8 (acceptable per user definition)** |
| `hours` | Shift-level rolling-horizon | 0.4 |
| `offline` | Batch overnight | 0.1 |
| `unknown` | Not measured / not reported | 0.0 |

Requires `event_model_present=true` AND `state_source ∈ {IoT, MES, user-simulation, hybrid}` for max score.

### Ranking algorithm (ADR-002)

- **Scoring function:** Linear weighted sum (Deployment 30 / Dynamism rigour 20 / Industrial partner 15 / Reproducibility 15 / Benchmark 10 / Recency 10); each axis normalised to [0,1].
- **Tie-break:** higher `evidence_provenance`; then more recent `deployment_age_months ≥ 6`; then open-access bonus +0.02 (user-feedback prioritisation).
- **Partial evidence:** unknown values scored as 0 (penalty, not imputation).
- **Provisional flag:** `deployment_age_months < 6` → entry marked `provisional=true`, max R-tier capped at R2.
- **Vendor R1 gate:** R1 requires two independent sources (E1 + E3, or E1 + deployment_witnessed); vendor-self-reported alone never qualifies for R1.

---

## Sprint 0 — Demand-side probe (1 day, before Sprint 1)

1. **researcher** — 1-day end-user-pull probe in the three target verticals (assembly, disassembly, metal coating): hunt for ≥3 demand signals (RFPs/RFIs mentioning ontology + scheduling; end-user conference talks at MESA, ARC Forum, Hannover Messe, CIRP-CMS; Gartner/IDC/ARC analyst notes; r/PLC, r/manufacturing sentiment threads; LinkedIn posts by named MES/APS leads at automotive/aerospace assembly, e-waste/EOL-vehicle disassembly, and coating-line operators). Tag `demand_signal_type ∈ {RFP, talk, analyst, community}`. → _JSON `{signal_count, signals: [...], verdict: strong|weak|absent}`._
2. **project-leader** — Gate decision: if `demand_signal_type` count <2 across all three verticals, narrow scope to whichever vertical has confirmed pull **before** the 3-sprint commitment.

**Definition of Done:** Demand verdict logged in `documentation/hypotheses.md` against H1; scope confirmed or narrowed to specific verticals.

---

## Sprint 1 — Scope, taxonomy, schema, and pilot validation

**Goal:** Lock charter, schemas, rubrics, ADRs; produce a deduplicated long-list of **≥30 candidates** validated against a 3-entry pilot run, with open-access entries prioritised.

1. **project-leader** — Freeze charter (`agent/adr/ADR-000-survey-charter.md`): hypothesis H1, riskiest assumption, decision rule, rubric weights, exclusion criteria, cost ceiling (≤200 Brave+arXiv calls), branch name, verticals scope (assembly/disassembly/metal coating). Append H1 to `documentation/hypotheses.md`. → _JSON `{charter_path, hypothesis_id, decision_rule}`._
2. **architect** — Author ADR-001 (taxonomy + `CandidateRecord v1.1` JSON Schema + dedup canonical key + DB migration) and ADR-002 (ranking algorithm). Diagrams (Mermaid only):
   - `flowchart TD` taxonomy (formalism × paradigm × vertical × dynamism band)
   - `sequenceDiagram` of agent handoffs across Sprints 1–3
   - ER diagram for `survey_candidates` ↔ `findings`
   - Data-flow diagram for evidence URL fetch → archive → re-verify
   - **Alternatives considered**: keyword search vs snowball-only vs citation-graph traversal (OpenAlex/Semantic Scholar) — document rejected paths.
   → _JSON `{adr_paths, schema_path, migration_path, diagrams}`._
3. **researcher (pilot)** — Run schema + scoring against 3 known-good entries (MASON, ADACOR-derivative deployment paper, an OptaPlanner industrial case). Fail-fast if schema is wrong before scaling. → _JSON `{pilot_results, schema_validation, scoring_validation}`._
4. **researcher** — Execute parallel searches with **≥14 query bundles** (`compact=true`, max 5 results each → ~70 raw hits headroom for ≥30 deduped). **Open-access filter applied first; second pass without filter** (user feedback):

   *Open-access pass (OpenAlex `is_oa=true`, arXiv, CORE, Zenodo, institutional repositories):*
   - "ontology-based scheduling assembly line"
   - "ontology disassembly planning manufacturing"
   - "metal coating line scheduling ontology semantic"
   - "OWL job-shop dynamic rescheduling"
   - "MASON ADACOR PROSA industry case"
   - "PDDL ontology manufacturing deployment"
   - "AutomationML scheduling solver"
   - "ISA-95 ontology MES dynamic"
   - "knowledge graph scheduling discrete manufacturing"
   - "digital twin ontology rescheduling assembly"
   - "Asset Administration Shell scheduling AAS"
   - "ontology rescheduling disturbance event IoT real-time"
   - "semantic web MES APS integration"
   - **Disassembly-specific:** "EOL vehicle disassembly scheduling ontology", "WEEE disassembly planning semantic", "remanufacturing scheduling knowledge graph"
   - **Coating-specific:** "coating line scheduling ontology", "painting line PDDL scheduling", "surface treatment line MES semantic"

   *Conference-source pass (user feedback — conference proceedings prioritised):*
   - `site:ieeexplore.ieee.org INDIN ontology scheduling`
   - `site:ieeexplore.ieee.org ETFA ontology scheduling`
   - `site:ieeexplore.ieee.org CASE ontology scheduling`
   - `site:cirp.net CMS ontology scheduling`
   - `site:ifac-papersonline.net ontology scheduling manufacturing` (IFAC-MIM, INCOM)

   *Counter-evidence pass:*
   - "ontology scheduling abandoned", "semantic MES failure", "PDDL manufacturing pilot discontinued"

   *Language passes:*
   - `site:fraunhofer.de ontologie scheduling`, `site:dfki.de`, `site:jst.go.jp ontology scheduling manufacturing`

   *Database passes:* Semantic Scholar API, IEEE Xplore (INDIN/ETFA/TII/CASE), ACM DL, CORDIS EU Horizon projects (look for Factories-of-the-Future, ManuFUTURE), NIST MSID, OpenAlex OA, CORE, Scopus where available.

   - **LLM pre-filter:** classify each abstract for `strict_ontology ∈ {true, false, unclear}` AND `vertical ∈ {assembly, disassembly, metal-coating, machining, mixed, other}` before persistence; drop `strict_ontology=false` unless flagged as counter-evidence.
   - **Snowball:** forward-citation traversal on 5 seminal papers (PROSA, ADACOR, MASON, OWL-S scheduling, ROSPlan), filter citing papers for "industry", "deployment", "pilot", "case study"; tag `source_type=snowball`.
   - **Snapshot:** `executed_at` ISO-8601 per query.
   → _JSON `{total_hits, deduped_count, pre_filter_drop, snowball_adds, oa_fraction, db_rows_written}`._

5. **researcher** — Targeted commercial scan: DELMIA, Siemens Opcenter APS, Tecnomatix Plant Simulation, SAP DM, ABB RobotStudio, KUKA.Sim, FlexSim, OptaPlanner, OR-Tools, PTC ThingWorx+Kepware (OPC-UA), Rockwell FactoryTalk Optix (ISA-95), Infor CloudSuite (B2MML), AVEVA MES (AutomationML), **Eclipse BaSyx / AAS (open-source — likely R1 candidate)**. Capture `licensing_model`, `indicative_price_band`, `ttv_weeks`, `switching_cost` per record. Focus on vendors with known assembly/disassembly/coating-line case studies. → _JSON list._
6. **project-leader** — Issue an **interim stakeholder memo** (`documentation/reports/2026-05-21-interim-survey-memo.md`) after the long-list lands, so scope can be re-cut early if signals are weak.

**Definition of Done:**
- ADR-000, ADR-001, ADR-002 committed on `docs/ontology-scheduling-survey`.
- DB migration applied; `survey_candidates` table populated.
- ≥30 deduped candidates with consistent v1.1 schema; pilot run green.
- **≥50% of long-list is open-access** (target — user feedback prioritisation).
- **≥40% of long-list is conference-sourced** (target — user feedback).
- Demand-side gate (Sprint 0) verdict referenced in charter.
- Interim memo distributed.

---

## Sprint 2 — Deep evidence extraction, triangulation, and tier classification

**Goal:** Convert the long-list into a scored short-list (~15) with multi-source evidence per R1/R2 entry.

1. **researcher** — Full-text enrichment (`summarize_paper` if live, else WebFetch + manual abstract). **Open-access full texts first, paywalled abstract-only second.** Batch ceiling: 10 papers × 3 batches = 30 enriched records minimum. Extract: formalism, strictness (S1/S2/S3), **schema_data_separation (T-Box/A-Box)**, solver, vertical, **state_source (IoT/MES/user-simulation)**, industrial partner, event model, **rescheduling_latency_band**, dataset, evidence quote + URL, deployment age, licensing, TTV. Archive every URL via `web.archive.org` Save Page Now; store both `url_primary` and `url_archived`. → _JSON array of enriched records, `record_version=2`._
2. **researcher** — Commercial deep-dive on the Sprint 1 vendor list (incl. Eclipse BaSyx, ThingWorx, FactoryTalk). Flag which expose an ontology/semantic layer publicly vs proprietary. Capture customer-side conference talks or analyst reports to enable two-source R1 corroboration. Hunt specifically for assembly/disassembly/coating-line case studies. → _JSON list 5–10 entries._
3. **researcher** — **Practitioner triangulation:** structured LinkedIn outreach to 2–3 named deployment leads from candidate R1 entries; short ARC Peer Insights / Gartner Peer Insights / r/PLC scrape for end-user sentiment. Outcome: ≥1 independent signal per candidate R1 entry. → _JSON `{contacts_attempted, signals_obtained}`._
4. **researcher** — Retraction check on every peer-reviewed candidate via Retraction Watch / CrossRef. Set `retraction_check` field. Drop or flag retracted entries.
5. **researcher** + **project-leader** — **Inter-rater check:** both agents independently tier the same 5 entries; reconcile any disagreement before bulk scoring. Log Cohen's κ or simple agreement %.
6. **project-leader** — Apply ADR-002 ranking against enriched records; produce ranked short-list (≥15) with score breakdowns. Enforce vendor R1 gate (two independent sources). Identify `evidence_gaps`. If enrichment <70% complete at Sprint-2 70% point, **cut long-list to 20** rather than ship half-evidenced top-15. Update `documentation/hypotheses.md` with intermediate confidence on H1. → _JSON `{ranked_list, score_breakdown, evidence_gaps, hypothesis_update}`._

**Definition of Done:**
- Every short-listed entry has ≥1 verifiable + archived evidence URL, a tier with justification, evidence class, strictness level, **schema/data separation flag**, **state-source classification**, and **rescheduling-latency band**.
- R1 entries each carry ≥2 independent sources; no vendor-self-reported R1. Single-source R1 entries are marked `provisional=true` and routed to the "proceed with caution" rule.
- Retraction check complete on every peer-reviewed entry.
- Inter-rater reconciliation logged.
- Commercial coverage represented (Eclipse BaSyx + ≥4 proprietary vendors).
- All three verticals (assembly, disassembly, metal coating) represented in the short-list **or** documented as absent gaps.
- Hypotheses doc updated.

---

## Sprint 3 — Synthesis, ranked report, gap analysis, and commercial deliverables

**Goal:** Ship a decision-grade artefact: ranked report, executive one-pager, buy-vs-build-vs-partner matrix, machine-readable export.

1. **architect** — Comparative analysis: cluster ranked entries by paradigm (CP/OR + ontology, PDDL/HTN + ontology, MAS + ontology, hybrid neuro-symbolic) and by vertical. Diagrams (Mermaid):
   - `graph TB` capability coverage (dynamism band × scalability × ontology depth × deployment maturity)
   - `flowchart LR` PRISMA-equivalent selection funnel (with OA / conference breakdown)
   - Competitive positioning view (build-vs-buy-vs-partner)
   - Vertical-coverage heat-map (assembly × disassembly × metal-coating × paradigm)
   → _Analysis section + 4 Mermaid diagrams._
2. **researcher** — Independent URL re-verification on every R1/R2 entry **before** the go/no-go is written. Refresh archived snapshots if drift detected. → _JSON `{verified, drifted, broken}`._
3. **documenter** — Assemble `reports/2026-05-14-ontology-dynamic-scheduling-survey.md` with:
   - Executive summary
   - Hypothesis H1 (revised definitions) and pre-committed decision rule
   - Taxonomy diagram
   - PRISMA selection funnel with OA / conference counts
   - Ranked table (R1→R5) with score breakdowns and evidence class
   - **Vertical coverage table** (assembly × disassembly × metal coating)
   - Per-entry one-pagers for top 10 (problem framing, ontology with schema/data separation, solver, vertical, state source, latency band, deployment tier, citation, license, TTV)
   - **Buy-vs-build-vs-partner matrix**
   - **Competitive positioning view** (complement vs competitor if we build)
   - Gap analysis ("where ontology meets minute-scale dynamic scheduling in real assembly/disassembly/coating factories — and where it doesn't yet"): ≥3 named unsolved problems
   - Recommendations
   - Appendix: query strings + `executed_at` snapshots
   - Export ranked table as `reports/ranked-candidates.csv`.
4. **documenter** — Produce **separate executive one-pager** `reports/exec-one-pager.md` (≤1 page, no jargon, decision-rule front-and-centre).
5. **documenter** — Produce **vendor briefing pack** `reports/vendor-briefing-pack.md` with top-5 deployment case studies, costs, integration risk.
6. **project-leader** — Final review: verify each R1/R2 claim against archived evidence; apply decision rule; write the **go/no-go verdict** as a per-decision file under `documentation/evidence/2026-05-14-ontology-scheduling-go-no-go.md`; update `documentation/business-case.md`; close out H1 in `documentation/hypotheses.md` with final confidence. → _JSON `{review_status, blocking_issues, verdict, hypothesis_status}`._
7. **documenter** — Update `agent/README.md` index with links to all deliverables.

**Definition of Done:**
- Markdown report + CSV + exec one-pager + buy/build/partner matrix + vendor briefing pack all committed and linked from `agent/README.md`.
- Top-10 one-pagers complete with license + TTV + switching cost + state-source + latency band + vertical.
- Vertical coverage table populated; any vertical with zero R1/R2 explicitly flagged.
- Gap analysis names ≥3 unsolved problems suitable for follow-up.
- Go/no-go verdict cites ≥1 R1 (or ≥2 R2) entries by name, applies the pre-committed decision rule, and lives in `documentation/evidence/`.
- `documentation/hypotheses.md` and `documentation/business-case.md` updated.
- Reproducibility appendix present (query strings + `executed_at` per query).

---

## Risks & Dependencies

- **Single-R1 fragility:** the user accepts one R1 as sufficient, but a single-source R1 placement is brittle. *Mitigation:* "proceed with caution" decision-rule tier when only one R1 with single-source evidence exists; provisional flag.
- **Vertical-specific evidence sparsity:** disassembly and metal coating are narrower fields than general scheduling and may yield few hits. *Mitigation:* dedicated query bundles for each vertical; if a vertical is empty, report this as a *finding* (white-space opportunity), not a failure.
- **Evidence asymmetry:** Commercial tools rarely publish ontology internals; academic tools rarely report deployments. *Mitigation:* `evidence_class` + `evidence_provenance` columns; two-source R1 gate; vendor self-report ceilinged at R2.
- **Terminology drift on "ontology":** *Mitigation:* upstream LLM pre-filter; S1/S2/S3 strictness with explicit **schema/data separation** requirement for S2+; `strict_ontology=true` requires both.
- **Paywall on key journals.** *Mitigation:* user-prioritised OA-first sweep; arXiv preprints, author homepages, ResearchGate, Zenodo, CORE; institutional repositories; conference proceedings (which are often free even when journal versions aren't).
- **Dynamic ≠ real-time:** Some papers claim "dynamic" but only do offline rescheduling. *Mitigation:* explicit `state_source` + `event_model_present` + `rescheduling_latency_band` required for R1/R2; minute-band acceptable per user feedback.
- **Evidence-link decay:** *Mitigation:* archive every evidence URL via `web.archive.org` at capture; researcher re-verification pass in Sprint 3.
- **Brave/arXiv rate limits + 200-call cost ceiling.** *Mitigation:* `compact=true`, dedup at point of write, snowball before broad re-querying.
- **Scope creep into adjacent domains.** *Mitigation:* charter explicit exclusion (process / chemical / logistics / construction out of scope).
- **Language/geography bias.** *Mitigation:* Fraunhofer/DFKI/JST targeted fetches; flag remaining gaps in report.
- **Vendor confirmation bias.** *Mitigation:* two-source R1 gate; counter-evidence query bundle.
- **Demand-side absence:** *Mitigation:* Sprint 0 demand probe gates the 3-sprint commitment.
- **Null-result outcome:** if every entry lands R3–R5, the report pivots to *"ontology depth and minute-scale dynamism do not yet co-exist in production for assembly/disassembly/coating — recommend X"* rather than ship a thin top-10.
- **Schedule risk on 3-sprint scope.** *Mitigation:* 70% checkpoint cut-down (long-list 30 → short-list 20); pilot in Sprint 1.
- **MCP tool availability:** `research-mcp.summarize_paper`, Semantic Scholar API, OpenAlex, CORE access not yet confirmed. *Mitigation:* Sprint 1 verifies; WebFetch fallback documented.
- **Inter-rater drift:** *Mitigation:* Sprint 2 inter-rater reconciliation on 5 entries.
- **Hard-constraint conflict on branching:** *Mitigation:* confirm `docs/ontology-scheduling-survey` in the charter.

## Notes

- **Key revisions in v3 (user feedback):**
  1. Hypothesis success threshold relaxed from ≥2 R1 to **≥1 R1**; "proceed with caution" tier added for single-source R1.
  2. **"Dynamic"** explicitly bound to **state-driven replanning from IoT/MES or user simulation**, with **minute-scale latency** acceptable (sub-second no longer required for R1).
  3. **"Ontology"** explicitly requires **schema/data (T-Box/A-Box) separation** — captured as `schema_data_separation` field; needed for S2+.
  4. **Verticals locked:** assembly, disassembly, metal coating — dedicated query bundles in Sprint 1 step 4.
  5. **Open-access first, conference papers prioritised** — OA filter applied to first search pass; INDIN/ETFA/CASE/CIRP-CMS/IFAC-MIM/INCOM dedicated site searches; OA bonus +0.02 in tie-break.
  6. New schema fields: `venue_type`, `open_access`, `oa_url`, `vertical`, `state_source`, `rescheduling_latency_band`, `schema_data_separation`.
- **Alternatives considered (captured in ADR-001):**
  - *Snowball-only sampling* — rejected as primary, adopted as complementary track.
  - *Citation-graph traversal* via OpenAlex/Semantic Scholar — folded in as snowball overlay.
  - *3-sprint waterfall* (chosen) vs *single-sprint rapid scan* — rejected: cannot support buy/build decision with two-source R1 evidence.
- **Smallest validating experiment:** Sprint 1 step 3 (3-entry pilot) tests schema + scoring before scaling.
- **Cost ceiling:** ≤200 Brave+arXiv calls total across all sprints.
- **Reproducibility:** all query strings + `executed_at` snapshots + ranking weights versioned; future agent can re-run.

## Backlog (future sprints)

- **Sprint 4 — Reference implementation spike** (triggered by "Proceed" decision): pick top R1/R2 candidate with available artefact, reproduce its scheduling example on a 5-machine assembly cell **and** a coating-line toy model, measure rescheduling latency on simulated IoT state changes. (programmer + tester)
- **Sprint 5 — Ontology gap-map ADR** (triggered by "Pivot to internal build"): draft a minimum viable manufacturing ontology bridging ISA-95 + AutomationML + a PDDL action model, with explicit T-Box/A-Box separation and assembly/disassembly/coating instance data examples. (architect)
- **Continuous:** Monthly `/research` refresh into `data/research.db`; re-rank if any new R1/R2 entry appears; re-issue exec one-pager quarterly.