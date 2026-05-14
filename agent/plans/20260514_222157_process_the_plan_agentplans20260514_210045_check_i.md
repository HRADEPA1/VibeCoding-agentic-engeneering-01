# Sprint Backlog: Ontology-Driven Dynamic Planning & Scheduling — Solver Survey (v4, post-review)

**Goal:** Deliver a ranked, evidence-backed survey identifying whether ≥1 production-grade ontology-driven dynamic scheduler exists for discrete manufacturing (assembly, disassembly, metal coating), with a pre-committed go/no-go verdict on H1 — plus companion hypotheses H2 (demand) and H3 (commercial viability).
**Estimated sprints:** 4 (Sprint 0 demand probe + Sprints 1–3 execution)
**Date:** 2026-05-14
**Source plan:** `agent/plans/20260514_210045_check_if_exist_any_solution_sover_for_dynamic_plan.md` (v3) + reviews from `project-leader`, `researcher`, `architect`
**Branch:** `research/ontology-scheduling-survey` *(renamed from `docs/…` per architect review — CLAUDE.md branch policy)*

---

## Hypotheses (falsifiable form — chartered in Sprint 0 step 2)

- **H1 (Existence):** *At least one production-grade ontology-driven dynamic scheduler exists for assembly, disassembly, or metal coating, evidenced by ≥1 R1 deployment with two independent sources.*
  → "Proceed" action: **scoped pilot procurement** (Backlog Sprint 4 or 6).
- **H2 (Demand):** *Weighted demand signal score ≥5 per surviving vertical (RFP=3, analyst=2, talk=2, community=1) **and** ≥1 named internal stakeholder requested this capability in the last 12 months.*
  → "Proceed" action: full 3-sprint commitment authorised.
- **H3 (Commercial viability of the top R1):** *Indicative TCO ≤ €Y/yr (set in ADR-0000), `ttv_weeks` ≤ Z (set in ADR-0000), `switching_cost` band ∈ {low, medium}, no fatal IP encumbrance.*
  → "Proceed" action: commit to vendor partnership term sheet (Backlog Sprint 6).

The numeric thresholds €Y, Z, and the switching-cost band ceiling are **pre-committed in ADR-0000 before Sprint 2 evidence arrives** (per project-leader review point 2).

---

## Questions & Clarifications
- **TCO / TTV / switching-cost thresholds for H3** — the user must set €Y (annual TCO ceiling), Z (`ttv_weeks` ceiling), and the maximum acceptable switching-cost band **before charter freeze**. Without these, "Proceed" is undefined.
- **Output deliverable suite** — confirm v3 stack: Markdown report + CSV + SQLite findings + executive one-pager + buy-vs-build-vs-partner matrix. **Vendor briefing pack deferred to backlog Sprint 6** (per project-leader review point 10) unless Sprint 2 70% checkpoint indicates a likely "Proceed" verdict.
- **Ranking weights** — confirm Deployment 30 / Dynamism 20 / Partner 15 / Reproducibility 15 / Benchmark 10 / Recency 10 (+0.02 OA tie-break bonus).
- **Branch name** — confirm `research/ontology-scheduling-survey`.
- **MCP availability** — `research-mcp.summarize_paper`, Semantic Scholar API, OpenAlex (`is_oa=true`), CORE, IEEE Xplore API, ACM DL, Scopus, Web of Science, CORDIS have not been verified on this machine. The repo contains no `.claude/settings.json` and `data/` is empty. Sprint 1 step 0 must verify or document WebFetch substitutions per ADR-0006.
- **Cost ceiling** — confirm ≤200 combined Brave + arXiv + WebFetch calls across all sprints. Per-sprint allocation revised to **70 / 80 / 50** (was 80/80/40) to fund Sprint 3 re-verification.
- **Practitioner outreach (Sprint 2 step 3)** — confirm LinkedIn / ARC Peer Insights outreach permitted; which mailbox/identity to use *(architect review: identity resolves via env var, never embedded)*; or downgrade to public-scrape only.
- **Decision authority** — confirm `project-leader` is empowered to issue the final go/no-go verdict, or whether a human checkpoint is required.
- **Exec one-pager audience persona** — CFO, Head of Ops, or CTO? Content must differ; specify in ADR-0000.
- **Publication date cutoff** — confirm **2015** (post-OWL 2 stabilisation) or **2018** (post-IIoT mainstream) — required for `strict_ontology` filter applied in Sprint 1.

## Assumptions
- Repo state is bootstrap: no `documentation/`, no `reports/`, empty `data/` and `agent/adr/`. Sprint 1 must create the directory scaffolding and the SQLite DB.
- Subagent outputs are JSON only (CLAUDE.md §Token Budget rule 1); only `documenter` deliverables are prose.
- All diagrams Mermaid (CLAUDE.md hard constraint).
- The user accepts **one R1** as sufficient to validate H1; single-source R1 → "proceed with caution" tier per decision rule.
- "Dynamic" = state-driven replanning on IoT/MES/user-simulation input with **minute-scale** latency acceptable.
- "Ontology" requires explicit **T-Box / A-Box separation** (`schema_data_separation=true` for S2+).
- The **S1/S2/S3 strictness ladder is the riskiest design assumption** (per architect review). Sprint 1 pilot expanded to 5–7 entries spanning the three tiers to empirically test the discriminator before scaling.
- Verticals locked: **assembly, disassembly, metal coating**; process/logistics/construction excluded.
- One real-world deployment validates the framing; null-result outcome is reported as a *finding* (white-space opportunity), not a sprint failure.
- 70%-checkpoint cut-down rule: if **<70% of long-list entries have `record_version ≥ 2` and all R1/R2 mandatory fields populated** at 70% of Sprint 2 elapsed time, long-list collapses 30 → 20.
- Sunk-cost protection: Sprint 3's 50-call budget is **abandonable** if Sprint 2 evidence is already decisive (per project-leader review point 9).

---

## Sprint 0 — Demand-side probe & falsifiable hypotheses (1-day gate, before Sprint 1)
**Goal:** Decide whether the 3-sprint commitment is warranted, narrow scope per vertical, and lock H1/H2/H3 in falsifiable form.

1. **researcher** — Hunt for end-user demand signals across **assembly, disassembly, metal coating**: RFPs/RFIs mentioning ontology + scheduling; named-customer talks at MESA / ARC Forum / Hannover Messe / CIRP-CMS / IFIP APMS; analyst notes (Gartner, IDC, ARC); r/PLC, r/manufacturing, LinkedIn posts by named MES/APS leads. Tag each with `demand_signal_type ∈ {RFP=3, analyst=2, talk=2, community=1}`, vertical, and source URL. → _JSON `{signal_count, signals: [...], per_vertical_weighted_score, verdict: strong|weak|absent}`._
2. **project-leader** — Conduct **1–2 internal stakeholder interviews** (warm-pull signal — per project-leader review point 3) to verify internal demand. Apply the per-vertical gate: **a vertical proceeds iff `weighted_score ≥ 5` AND ≥1 qualified signal (RFP or named-customer talk; analyst alone insufficient) per researcher review point 7**. Write **H1/H2/H3 in falsifiable form** (see top of this document) including the "Proceed action" each verdict triggers. Log in `documentation/hypotheses.md` (creates the file) using the structured schema below. Write `documentation/evidence/2026-05-15-sprint0-demand-verdict.md` with signal inventory + per-vertical verdict + internal-interview minutes. → _JSON `{verdict_per_vertical, scope_change, hypothesis_log_path, evidence_path}`._

**`hypotheses.md` row schema (mandatory):**
`{id, statement, status, confidence: L|M|H, evidence_count_R1, evidence_count_R2, last_updated, next_review, owner}`

**Definition of Done:**
- `documentation/hypotheses.md` exists with H1, H2, H3 in falsifiable form using the structured schema.
- `documentation/evidence/2026-05-15-sprint0-demand-verdict.md` exists with internal-stakeholder minutes.
- Scope confirmed (all three verticals) or narrowed per-vertical in writing.
- If **all** verticals show `weighted_score < 5`, **Sprints 1–3 do not proceed**; escalate to the user.

---

## Sprint 1 — Charter, ADRs, schema validation, taxonomy, long-list (pilot-validated)
**Goal:** Lock the charter, ADRs (now split — see below), JSON schema, DB migration with rollback, JSON contract harness; produce a deduplicated long-list of **≥30 candidates** validated against a 5–7-entry tiered pilot.

1. **project-leader** — Verify MCP/tool availability (`research-mcp`, Semantic Scholar, OpenAlex, CORE, IEEE Xplore, ACM DL, CORDIS, Scopus, Web of Science, Wayback `web.archive.org/save/`); document any substitutions per **ADR-0006 MCP fallback tree**. Create branch `research/ontology-scheduling-survey`. Freeze charter at `agent/adr/0000-survey-charter.md`: H1/H2/H3 text, riskiest design assumption (S1/S2/S3 discriminator), decision rule (≥1 R1 → proceed; single-source R1 → caution; R1=0 & R2≥3 → pivot; <2 total → pause), rubric weights, **TCO/TTV/switching-cost numeric thresholds for H3**, exec one-pager audience persona, cost ceiling (200 calls, 70/80/50 split), publication-date cutoff (2015 or 2018), verticals, exclusions, sensitive-value handling (practitioner-outreach identity via env var only). → _JSON `{charter_path, tools_verified, tools_substituted, branch_status}`._

2. **architect** — Author the **expanded ADR set** (per architect review):
   - `0001-candidate-taxonomy.md` — taxonomy + S1/S2/S3 strictness ladder, definitions, examples per tier
   - `0002-candidate-record-schema.md` — full enumeration of `CandidateRecord v1.1` fields (≥25 fields), dedup key normalisation (Unicode NFKC, casefold, strip punctuation, collapse whitespace, transliterate diacritics, drop subtitle after `:`/`—`), JSON Schema file at `agent/contracts/candidate-record.v1.1.schema.json`
   - `0003-db-migration-and-rollback.md` — `survey_candidates` table, `findings.candidate_id` FK (cardinality many-findings-to-one-candidate, ON DELETE SET NULL), audit columns (`created_at`, `updated_at`, `created_by_agent`, `record_version`), `UNIQUE(dedup_key)` constraint, upsert pattern `INSERT … ON CONFLICT(dedup_key) DO UPDATE`, indices on (`vertical`, `deployment_tier`, `strict_ontology`), **paired rollback `down.sql`**
   - `0004-ranking-rubric.md` — linear weighted ranking, tie-breaks, vendor R1 gate, provisional flag, OA bonus, **buy-vs-build-vs-partner scoring schema** (capex, opex, TTV, strategic-fit, switching-cost — pre-committed before Sprint 2 deep-dive per project-leader review point 7)
   - `0005-evidence-archival.md` — Wayback Save-Page-Now retry/back-off policy + soft-archive fallback (raw HTML pinned in `data/snapshots/` keyed by SHA-256), drift detection, re-verification protocol
   - `0006-mcp-fallback-tree.md` — decision tree (WebFetch vs Semantic Scholar vs CORE vs OpenAlex vs IEEE Xplore vs ACM DL vs CORDIS)
   - `0007-inter-agent-json-contracts.md` — JSON Schema files under `agent/contracts/*.schema.json` for every inter-agent payload; `tester` validates each subagent's stdout against its schema before downstream agents consume it.

   **Enumerations chartered now (researcher review points 4 & 7):**
   - `rescheduling_latency_band ∈ {<1min, 1–10min, 10–60min, >60min, not_reported}`
   - `state_source ∈ {OPC-UA, MQTT/IoT, MES_API, ERP_API, simulation, manual, not_reported}`
   - `deployment_tier ∈ {S1, S2, S3}` with definitions in ADR-0001
   - `ip_risk ∈ {high, medium, low, not_assessed}`
   - `licensing_model ∈ {OSS-permissive, OSS-copyleft, commercial-perpetual, commercial-subscription, dual, unknown}`

   **Mermaid diagrams (Sprint 1 set):**
   - `flowchart TD` — taxonomy
   - `sequenceDiagram` — agent handoff
   - ER diagram — `survey_candidates ↔ findings`
   - `flowchart LR` — evidence fetch/archive/re-verify
   - `stateDiagram-v2` — `record_version` transitions (v1 pilot → v1.1 long-list → v2 enriched → v3 re-verified)
   - `flowchart LR` — MCP fallback tree
   - `flowchart TD` — pre-committed decision rule (verdict logic)

   Document rejected alternatives (snowball-only, citation-graph-only, single-sprint rapid scan). → _JSON `{adr_paths, schema_path, migration_path, rollback_path, diagrams_count, contracts_dir}`._

3. **programmer** — Apply the SQLite migration to `data/research.db` (with paired `down.sql`): create `survey_candidates`, add `candidate_id` FK on `findings` (NULL-able with backfill assertion that `findings` is empty), audit columns, `UNIQUE(dedup_key)`, indices on (`vertical`, `deployment_tier`, `strict_ontology`). Implement upsert helper. Commit migration + rollback under `agent/migrations/`. Run **one round-trip test:** insert a synthetic record, recompute dedup key from another agent, assert byte-equality. → _JSON `{tables_created, indices_created, migration_sha, rollback_sha, roundtrip_pass}`._

4. **architect — design-validating mini-experiment (gate before step 5):** Hand-populate a single full `CandidateRecord v1.1` for **MASON (specific DOI required to disambiguate from George Mason ABM toolkit — per researcher review point 3)** and validate against the JSON Schema. A second agent independently re-derives the dedup key byte-for-byte. If either fails, halt and revise ADR-0002. → _JSON `{schema_validation, dedup_key_match}`._

5. **researcher (pilot, expanded to 5–7 entries)** — Run the schema on a **tiered pilot set** that empirically tests the S1/S2/S3 discriminator:
   - **1 true-positive** R1 expected (deployed semantic MES case study with explicit T-Box/A-Box)
   - **1 true-negative** `strict_ontology=false` expected (OptaPlanner industrial case — has *no* native ontology layer; documents the filter false-positive guard)
   - **1 borderline** R2 expected (ADACOR-derivative paper — must explicitly verify `schema_data_separation=true`; original ADACOR predates OWL)
   - **2–4 additional** spread across S1/S2/S3 to test ladder discrimination
   Surface any schema/scoring defects to `architect` before scaling. → _JSON `{pilot_records, schema_violations, scoring_violations, ladder_discriminates: bool}`._

6. **researcher** — Execute ≥18 query bundles across **two passes**:
   - **Pass A — OA-first:** OpenAlex (`is_oa=true`), arXiv, CORE, Zenodo, institutional repos, CORDIS EU project deliverables.
   - **Pass B — conference/journal/IP-prioritised:** IEEE Xplore (INDIN/ETFA/CASE), ACM Digital Library, `site:cirp.net CMS`, `site:ifac-papersonline.net`, IFIP APMS, FOIS, IROS/ICRA, DL Workshop, Scopus, Web of Science.

   **New query bundles (researcher review point 2):**
   - "Asset Administration Shell" + scheduling
   - "RAMI 4.0" + planning
   - "digital twin" + scheduling + ontology
   - "PDDL4J" OR "Fast Downward" OR "SHOP2" + ontology
   - "ISA-95" + OWL; "AutomationML" + scheduling
   - SOA + manufacturing + scheduling + semantic
   - "FIPA" + "multi-agent" + scheduling + ontology
   - Vertical-specific: disassembly (EOL vehicle, WEEE, remanufacturing); metal coating (painting line, surface treatment, coating PDDL)
   - Counter-evidence: "ontology scheduling abandoned", "semantic MES failure"
   - Language: Fraunhofer, DFKI, JST (non-English sources accepted only when English abstract available; DeepL fallback for abstracts only)

   Target key journals: *Journal of Manufacturing Systems*, *IJPR*, *Computers & Industrial Engineering*, *Journal of Intelligent Manufacturing*, *Expert Systems with Applications*.

   LLM-pre-filter each abstract on `strict_ontology` AND `vertical` before persisting; **log `{model_id, prompt_sha, temperature}` to a `prefilter_log` table per call** (architect review reproducibility). Snowball forward-citations on PROSA, ADACOR, MASON, OWL-S scheduling, ROSPlan (filter for "industry/deployment/pilot/case study"). Stamp `executed_at` per query. Use `compact=true`. Apply pre-filter publication-date cutoff (2015 or 2018 per charter). → _JSON `{total_hits, deduped_count, pre_filter_drop, snowball_adds, oa_fraction, conference_fraction, db_rows_written, calls_consumed, prefilter_log_rows}`._

7. **researcher** — Commercial scan (expanded — researcher review point 9): DELMIA, Siemens Opcenter APS, **Preactor (Siemens)**, Tecnomatix Plant Simulation, SAP DM, ABB RobotStudio, KUKA.Sim, FlexSim, OptaPlanner, OR-Tools, ThingWorx+Kepware, FactoryTalk Optix, Infor CloudSuite, AVEVA MES, **Eclipse BaSyx / AAS**, **Asprova (Japan)**, **PlanetTogether Galaxy APS**, **Aspentech AspenPlus/PIMS**, **IOSO Technology**, **proALPHA**, **Infor LN**. Capture `licensing_model`, `indicative_price_band`, `ttv_weeks`, `switching_cost`, named assembly/disassembly/coating customers. → _JSON list of vendor records._

8. **project-leader** — Issue interim stakeholder memo `documentation/reports/2026-05-21-interim-survey-memo.md` summarising long-list shape and OA/conference fractions; send the **first weekly Friday status note** (per project-leader review point 6). If interim memo triggers a recut, write `documentation/evidence/2026-05-21-scope-recut.md`. → _JSON `{memo_path, key_signals, recut_recommendation, weekly_note_path}`._

**Definition of Done:**
- ADR-0000 through ADR-0007 committed on `research/ontology-scheduling-survey`.
- `data/research.db` migrated **with rollback**; `survey_candidates` populated; round-trip test green.
- JSON contracts present in `agent/contracts/`; `tester` validates handoffs.
- ≥30 deduped v1.1 candidates; **≥50% OA**, **≥40% conference-sourced**.
- Pilot (5–7 entries spanning S1/S2/S3) green; S1/S2/S3 ladder empirically discriminates.
- Sprint 0 verdict referenced in charter; interim memo distributed; weekly note sent.
- Evidence file present for any scope recut.
- ≤70 of the 200-call budget consumed.

---

## Sprint 2 — Deep evidence extraction, triangulation, IP scan, tier classification
**Goal:** Convert the long-list into a scored short-list (≥15) with multi-source evidence, patent landscape, and commercial scoring for every R1/R2 entry.

1. **researcher** — Full-text enrichment (OA full text first, paywalled abstract second). Batch ≤10 papers × 3 batches = 30 enriched records minimum. Extract formalism, S1/S2/S3, **`schema_data_separation`**, solver type, **`vertical`**, **`state_source`** (enumerated), industrial partner, event model, **`rescheduling_latency_band`** (enumerated), dataset, evidence quotes (≤5, ≤500 chars), deployment age, license, TTV, switching cost. Archive every URL via Save-Page-Now (with retry/back-off + soft-archive fallback per ADR-0005); store `url_primary` + `url_archived` + optional `local_snapshot_sha256`. Increment `record_version=2`. → _JSON array._

2. **researcher** — Commercial deep-dive on the Sprint 1 vendor list (especially **Eclipse BaSyx**, ThingWorx, FactoryTalk, Asprova, PlanetTogether). Distinguish public semantic layers from proprietary ones. Hunt for customer-side conference talks or analyst write-ups to enable two-source R1 corroboration. Prioritise assembly/disassembly/coating case studies. → _JSON 5–10 vendor enrichments with buy-vs-build-vs-partner score per ADR-0004 rubric._

3. **researcher** — Practitioner triangulation: outreach to 2–3 named deployment leads (subject to Sprint 0 clarification; identity from env var only); scrape ARC Peer Insights / Gartner Peer Insights / r/PLC for end-user sentiment. Target ≥1 independent signal per candidate R1 entry. → _JSON `{contacts_attempted, signals_obtained, public_only_fallback}`._

4. **researcher** — Integrity checks (expanded per researcher review point 10):
   - Retraction check via Retraction Watch + CrossRef → populate `retraction_check`
   - **PubPeer** post-publication scan
   - **Correction notices** (non-retraction) → populate `correction_status`
   - **Predatory journal check** (Beall's-list-equivalent / MDPI-flag) → populate `journal_quality`
   Drop/flag affected entries.

5. **researcher** — **Patent landscape scan (new — researcher review point 5)** on top-5 candidates via Espacenet + Google Patents + USPTO. Flag assignee, filing date, claim scope, jurisdictions. → _JSON `{candidate_id, patent_ids, assignee, ip_risk: high|medium|low}`._

6. **researcher + project-leader** — Inter-rater check on **n=10 entries** (researcher review point 4 + architect review): both independently tier; reconcile disagreements; report Cohen's κ. **Pre-committed thresholds: κ ≥ 0.8 target / ≥ 0.6 minimum acceptable; if κ < 0.6 → criteria revision branch (revise ADR-0001 definitions and re-rate).** Write `documentation/evidence/2026-06-04-inter-rater-reconciliation.md`. → _JSON `{kappa, reconciled_entries, criteria_revision_triggered}`._

7. **project-leader** — Apply ADR-0004 ranking + buy-vs-build-vs-partner scoring; produce ranked short-list (≥15) with score breakdowns. Enforce vendor R1 gate (two independent sources, no vendor-self-reported R1). Mark single-source R1 as `provisional=true`. Apply H3 commercial pre-conditions (TCO/TTV/switching-cost thresholds from ADR-0000) — flag any top candidate that violates them. **70% checkpoint:** if **<70% of long-list entries have `record_version ≥ 2` and all R1/R2 mandatory fields populated** → cut long-list to 20. **Kill-switch briefing (per project-leader review point 6):** if R1=0 and R2<3, schedule a call with the user *before* Sprint 3 begins. Update `documentation/hypotheses.md` with intermediate H1/H2/H3 confidence using the structured schema. Write `documentation/evidence/2026-05-28-shortlist-tier-decisions.md`. → _JSON `{ranked_list, score_breakdown, evidence_gaps, hypothesis_update, cutdown_applied, kill_switch_triggered}`._

8. **project-leader** — Send weekly Friday status note (cumulative Sprint 2 progress).

**Definition of Done:**
- Every short-listed entry: ≥1 verifiable+archived evidence URL, tier with justification, evidence class, strictness, `schema_data_separation`, `state_source`, `rescheduling_latency_band` (all enumerated).
- Every R1 entry: ≥2 independent sources OR `provisional=true` and routed to "caution" tier.
- Retraction + PubPeer + correction + predatory-journal checks complete on peer-reviewed entries.
- **Patent landscape complete on top-5; any `ip_risk=high` triggers ADR amendment.**
- Inter-rater agreement logged with κ value; criteria revision branch resolved if triggered.
- Commercial coverage: Eclipse BaSyx + ≥4 proprietary vendors + Asprova/PlanetTogether represented.
- All three verticals represented in short-list OR explicitly flagged as gaps.
- Buy-vs-build-vs-partner matrix populated as evidence arrives.
- `documentation/hypotheses.md` updated with structured schema rows.
- Evidence files committed: `2026-05-28-shortlist-tier-decisions.md`, `2026-06-04-inter-rater-reconciliation.md`.
- Kill-switch call held if R1=0 and R2<3.
- ≤150 of the 200-call budget consumed.

---

## Sprint 3 — Synthesis, ranked report, gap analysis, commercial deliverables (50-call cap, abandonable)
**Goal:** Ship a decision-grade artefact suite and the pre-committed go/no-go verdict. **Sprint 3 budget is explicitly abandonable** if Sprint 2 evidence is already decisive (per project-leader review point 9 sunk-cost mitigation).

1. **architect** — Cluster ranked entries by paradigm (CP/OR + ontology, PDDL/HTN + ontology, MAS + ontology, hybrid neuro-symbolic) and by vertical. **Mermaid diagrams (Sprint 3 set):**
   - `graph TB` — capability coverage (dynamism × scalability × ontology depth × deployment maturity)
   - `flowchart LR` — PRISMA-equivalent selection funnel with OA/conference breakdown
   - Competitive positioning + buy-vs-build-vs-partner *(merged per project-leader review point 10)*
   - Vertical heat-map (assembly × disassembly × metal-coating × paradigm)
   - `sequenceDiagram` — inter-rater reconciliation protocol (back-fill from Sprint 2)
   → _Analysis section + 5 diagrams._

2. **researcher** — Independent URL re-verification on every R1/R2 entry **before** the verdict is written; refresh archived snapshots if drift detected. Budget: ~30 calls (≥15 entries × ≥2 URLs). → _JSON `{verified, drifted, broken, refreshed}`._

3. **documenter** — Assemble `reports/2026-05-14-ontology-dynamic-scheduling-survey.md`: executive summary; H1/H2/H3 with revised definitions and decision rule; taxonomy diagram; PRISMA funnel (OA/conference counts); ranked R1→R5 table with score breakdowns; **vertical coverage table**; top-10 per-entry one-pagers (problem framing, ontology with schema/data separation, solver, vertical, state source, latency band, tier, citation, license, TTV, switching cost, **patent/IP risk**); **buy-vs-build-vs-partner matrix** (merged with competitive positioning); gap analysis naming ≥3 unsolved problems; recommendations; reproducibility appendix (query strings + `executed_at` + `prefilter_log` slice). Export `reports/ranked-candidates.csv`.

4. **documenter** — Produce `reports/exec-one-pager.md` (≤1 page, audience persona per ADR-0000, decision-rule front-and-centre, no jargon).

5. **project-leader** — Final review: verify each R1/R2 claim against archived evidence; apply the pre-committed decision rule **AND H3 commercial thresholds**; write `documentation/evidence/2026-05-14-ontology-scheduling-go-no-go.md`; update `documentation/business-case.md`; close out H1/H2/H3 in `documentation/hypotheses.md` with final confidence using the structured schema. Send the closing Friday status note. → _JSON `{review_status, blocking_issues, verdict, hypothesis_status}`._

6. **documenter** — Update `agent/README.md` index with links to all deliverables.

**Vendor briefing pack (`reports/vendor-briefing-pack.md`) is DEFERRED to backlog Sprint 6** (triggered by Proceed-with-caution verdict) per project-leader review point 10.

**Definition of Done:**
- Markdown report + CSV + exec one-pager + buy/build/partner matrix committed and linked from `agent/README.md`.
- Top-10 one-pagers contain license + TTV + switching cost + state-source + latency band + vertical + **patent/IP risk**.
- Vertical coverage table populated; any vertical with zero R1/R2 explicitly flagged as a white-space finding.
- Gap analysis names ≥3 unsolved problems.
- Go/no-go verdict cites ≥1 R1 (or ≥2 R2) entries by name, applies the pre-committed decision rule + H3 commercial thresholds, and lives under `documentation/evidence/`.
- `documentation/hypotheses.md` (structured schema) and `documentation/business-case.md` updated.
- Reproducibility appendix present (includes `prefilter_log` slice); total Brave+arXiv+WebFetch calls ≤200 across all sprints.

---

## Risks & Dependencies

### Research-process risks
- **Single-R1 fragility** — `provisional=true` + Sprint 3 re-verification + caution tier.
- **Vertical evidence sparsity** (disassembly, coating) — dedicated query bundles; empty verticals reported as white-space findings.
- **Evidence asymmetry** (commercial closed, academic non-deployed) — two-source R1 gate; vendor self-report capped at R2.
- **Terminology drift on "ontology"** — LLM pre-filter; S2+ requires `schema_data_separation=true`.
- **Paywall on key journals** — OA-first sweep; conference proceedings; author homepages; Zenodo; ResearchGate; institutional repos.
- **"Dynamic" mis-claim (offline rescheduling)** — `state_source` + `event_model_present` + `rescheduling_latency_band` required for R1/R2 with enumerated values.
- **Evidence-link decay** — Save-Page-Now + retry/back-off + local soft-archive (ADR-0005) + Sprint 3 re-verification.
- **Brave/arXiv rate limits + 200-call ceiling** — `compact=true`; dedup at write; snowball before re-querying; per-sprint caps (**70 / 80 / 50** revised).
- **Scope creep into adjacent domains** — explicit charter exclusion.
- **Language/geography bias** — Fraunhofer/DFKI/JST targeted fetches; DeepL fallback for abstract-level only.
- **Vendor confirmation bias** — two-source R1 gate + counter-evidence query bundle.
- **Demand absence (Sprint 0 = absent)** — hard gate; escalate to user.
- **Null-result outcome** — report pivots to "ontology depth × minute-scale dynamism do not yet co-exist in production for these verticals — recommend X".
- **Schedule risk** — 70% checkpoint cut-down (30 → 20) with numerical trigger; pilot in Sprint 1.
- **MCP availability** — Sprint 1 step 1 verifies; ADR-0006 fallback tree.
- **Inter-rater drift** — n=10 reconciliation with κ ≥ 0.6 minimum + criteria-revision branch.
- **Repo bootstrap gap** — Sprint 1 creates `documentation/`, `reports/`, `agent/adr/`, `data/research.db`.
- **Practitioner-outreach permissions** unconfirmed — public-only triangulation fallback; identity via env var only.
- **Patent encumbrance** on top R1 — Sprint 2 step 5 IP scan; `ip_risk=high` triggers ADR amendment.

### Commercial-class risks *(new — project-leader review point 9)*
- **Build-vs-buy bias** — researchers favour novel academic over boring commercial wins. *Mitigation:* rubric weights deployment 30; rotate roles for inter-rater check.
- **Sunk-cost in Sprint 3** — *Mitigation:* Sprint 3's 50-call budget is explicitly abandonable; verdict can be issued early.
- **Stakeholder-availability risk** — verdict ships without sign-off if human checkpoint unresolved. *Mitigation:* Sprint 0 step 2 resolves decision authority; kill-switch call in Sprint 2 if R1=0.
- **Commercial-threshold drift** — TCO/TTV/switching-cost set post-hoc to fit findings. *Mitigation:* numeric thresholds chartered in ADR-0000 **before** Sprint 2 evidence arrives.

### Design risk *(elevated — architect review)*
- **S1/S2/S3 strictness ladder may collapse on real data** — the *riskiest design assumption*. *Mitigation:* expanded 5–7-entry tiered pilot in Sprint 1 step 5 empirically tests ladder discrimination before scaling.

---

## Backlog (future sprints — with trigger conditions, owner, deadline, budget cap)

| Sprint | Trigger | Owner | Decision deadline | Budget cap |
|--------|---------|-------|-------------------|------------|
| **Sprint 4 — Reference implementation spike** | "Proceed" verdict from Sprint 3 | `programmer` + `tester` (`project-leader` triggers) | T+5 days after Sprint 3 close | 80 calls + 1 sprint (5 working days) |
| **Sprint 5 — Ontology gap-map ADR** | "Pivot to internal build" verdict | `architect` (`project-leader` triggers) | T+5 days after Sprint 3 close | 40 calls + 0.5 sprint |
| **Sprint 6 — Vendor partnership term-sheet & briefing pack** | "Proceed with caution" verdict | `project-leader` + `architect` | T+5 days after Sprint 3 close | 30 calls + 0.5 sprint |
| **Continuous monthly refresh** | Calendar | `researcher` (`project-leader` reviews) | First Monday each month | 20 calls/month |

- **Sprint 4 detail:** reproduce the top R1/R2 candidate's scheduling example on a 5-machine assembly cell **and** a coating-line toy model; measure rescheduling latency on simulated IoT state changes.
- **Sprint 5 detail:** minimum-viable manufacturing ontology bridging ISA-95 + AutomationML + a PDDL action model, with explicit T-Box/A-Box separation and assembly/disassembly/coating instance data examples.
- **Sprint 6 detail:** scoped pilot term sheet with the single R1 vendor (data-access, ontology-extension, IP terms); ships the previously-deferred `reports/vendor-briefing-pack.md`.
- **Continuous detail:** `/research` refresh into `data/research.db`; re-rank if any new R1/R2 appears; re-issue exec one-pager quarterly.

---

## Notes
- ADR numbering consolidated to a single 4-digit scheme `0000–0007` (architect review collision fix).
- All inter-agent JSON payloads validated by `tester` against `agent/contracts/*.schema.json` before consumption (ADR-0007).
- Persistence interface mandated: researcher writes via `research-mcp.store_finding` if available, else direct Bash sqlite with explicit transactions (ADR-0003) — Write tool is **not** an acceptable path (no atomicity).
- Practitioner-outreach identity resolves from env var (`OUTREACH_IDENTITY`); never committed; never embedded in prompts (ADR-0000 sensitive value entry).
- Sunk-cost protection: any sprint can be terminated early by `project-leader` if the verdict is already decisive — the call-budget is a ceiling, not a target.
- Weekly Friday status notes are 5-line cumulative summaries posted to `documentation/reports/status/YYYY-MM-DD-friday.md`.