# Hypothesis Log — Ontology-Driven Dynamic Planning & Scheduling Survey

**Survey id:** `ontology-sched-2026-05`
**Charter:** `agent/plans/20260514_222157_process_the_plan_agentplans20260514_210045_check_i.md` (v4)
**Created:** 2026-05-14 (Sprint 0 — Step 2)
**Owner:** `project-leader`
**Row schema:** `{id, statement, status, confidence: L|M|H, evidence_count_R1, evidence_count_R2, last_updated, next_review, owner}`
**Status enum:** `open | supported | refuted | pivoted`
**Decision-rule reminder:** >=1 R1 -> Proceed; single-source R1 -> Caution; R1=0 & R2>=3 & demand strong -> Pivot to internal build; R1+R2 < 2 OR demand absent -> Pause.

---

## H1 — Existence

| Field | Value |
|---|---|
| `id` | H1 |
| `statement` | At least one production-grade ontology-driven dynamic scheduler exists for the **assembly** vertical of discrete manufacturing (scope narrowed post-Sprint-0; see `agent/adr/0000-survey-charter.md` §5), evidenced by >=1 R1 deployment with two independent sources. |
| `status` | open |
| `confidence` | L |
| `evidence_count_R1` | 0 |
| `evidence_count_R2` | 0 |
| `last_updated` | 2026-05-14 |
| `next_review` | 2026-05-21 |
| `owner` | project-leader |
| `proceed_action` | Scoped pilot procurement (Backlog Sprint 4 or 6). |
| `riskiest_assumption` | Ontology depth (S2+ with explicit T-Box/A-Box separation) and minute-scale dynamic replanning co-exist in >=1 deployed discrete-manufacturing system. |
| `falsifier` | Sprint 1-2 evidence sweep yields R1=0 with `record_version>=2` enrichment complete. |

## H2 — Demand

| Field | Value |
|---|---|
| `id` | H2 |
| `statement` | Weighted demand signal score >=5 per surviving vertical (RFP=3, analyst=2, talk=2, community=1) AND >=1 named internal stakeholder requested this capability in the last 12 months. |
| `status` | open (provisionally supported for `assembly` only; refuted for `disassembly` and `metal_coating`) |
| `confidence` | L |
| `evidence_count_R1` | 0 |
| `evidence_count_R2` | 0 |
| `last_updated` | 2026-05-14 |
| `next_review` | 2026-05-21 |
| `owner` | project-leader |
| `proceed_action` | Full 3-sprint commitment authorised (for surviving verticals). |
| `current_per_vertical_score` | assembly=6 (qualified), disassembly=2 (unqualified), metal_coating=0 (absent). |
| `internal_stakeholder_signal` | **SIMULATED** for sandbox run — see `documentation/evidence/2026-05-15-sprint0-demand-verdict.md`. Two simulated personas (Head of Manufacturing Engineering, CTO) recorded warm-pull demand for an **assembly**-line capability; no internal pull for disassembly or coating. Treated as provisional warm signal; must be re-verified by a live interview before Sprint 2 closes. |
| `riskiest_assumption` | The simulated internal pull will be confirmed by a live human stakeholder; absence would collapse H2 to refuted across all verticals and trigger Pause. |
| `falsifier` | Live stakeholder interview (Sprint 1) returns no named owner with a budget intent in 12 months. |

## H3 — Commercial viability of the top R1

| Field | Value |
|---|---|
| `id` | H3 |
| `statement` | Indicative TCO <= EUR 250k/yr, `ttv_weeks` <= 26, `switching_cost` band in {low, medium}, no fatal IP encumbrance. **Thresholds set PROVISIONALLY in `agent/adr/0000-survey-charter.md` §1 — awaiting user ratification.** |
| `status` | open |
| `confidence` | L |
| `evidence_count_R1` | 0 |
| `evidence_count_R2` | 0 |
| `last_updated` | 2026-05-14 |
| `next_review` | 2026-05-21 |
| `owner` | project-leader |
| `proceed_action` | Commit to vendor partnership term sheet (Backlog Sprint 6). |
| `riskiest_assumption` | A top-ranked R1 candidate exists *and* clears commercial thresholds simultaneously; many academic R1s have no licensable artefact. |
| `falsifier` | Top R1 lands with `ip_risk=high` OR `switching_cost=high` OR `ttv_weeks > Z` OR `TCO > EUR Y`. |
| `pre-condition` | Numeric thresholds EUR Y and Z must be chartered in ADR-0000 *before* Sprint 2 evidence arrives. |

---

## Sprint 0 verdict (per-vertical gate)

| Vertical | Weighted score | Qualified signal (RFP or named-customer talk) | Gate result |
|---|---|---|---|
| assembly | 6 | YES (ACCURATE / IFIP APMS 2024 talk with Continental + Airbus Atlantic; UniMaaS Horizon RFP w/ Adient) | **PROCEED** |
| disassembly | 2 | NO (only community-tier signals; Aston paper + Frontiers WEEE DSS — no RFP, no named-customer talk) | **DROP** (report as white-space finding) |
| metal_coating | 0 | NO (no signals at all) | **DROP** (report as white-space finding) |

**Overall scope decision:** Narrow survey to **assembly only**. Disassembly and metal coating remain in-scope of the final report as documented **white-space findings**, not as evidence-collection targets.

**Overall verdict:** `proceed_to_sprint_1` with narrowed scope. Sprints 1-3 proceed, but query bundles, pilot entries, vendor scan, and short-list scoring are re-weighted to the assembly vertical.

---

## Change log

| Date | Author | Change |
|---|---|---|
| 2026-05-14 | project-leader | Initial creation; H1/H2/H3 logged as `open`, confidence L. Sprint 0 demand verdict applied: assembly -> proceed; disassembly, metal_coating -> drop. |
| 2026-05-14 | project-leader | Charter ADR-0000 frozen. H1 statement scope narrowed to assembly only; H3 thresholds populated provisionally (TCO EUR 250k, ttv 26w) pending user ratification. |
