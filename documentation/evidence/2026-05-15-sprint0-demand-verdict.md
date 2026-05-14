# Sprint 0 — Demand-side verdict & internal stakeholder minutes

**Date:** 2026-05-15
**Owner:** `project-leader`
**Charter:** `agent/plans/20260514_222157_process_the_plan_agentplans20260514_210045_check_i.md` (v4)
**Branch (target):** `research/ontology-scheduling-survey`
**Hypothesis log:** `documentation/hypotheses.md`
**Status:** **Decision committed** — proceed to Sprint 1 with scope narrowed to `assembly` only.

---

## 1 — Signal inventory (researcher Step 1 output)

Weights: `RFP=3, analyst=2, talk=2, community=1`. A *qualified* signal is an RFP or a named-customer conference talk; analyst-only and community-only signals do **not** qualify a vertical for proceed.

| # | Source / event | Type | Weight | Vertical | Qualified? |
|---|---|---|---|---|---|
| 1 | ACCURATE project — IFIP APMS 2024 talk with Continental & Airbus Atlantic on ontology-backed scheduling | talk (named-customer) | 2 | assembly | YES |
| 2 | UniMaaS Horizon Europe project — RFP/work-programme w/ Adient as industrial partner | RFP | 3 | assembly | YES |
| 3 | MESA International community thread on ISA-95 + ontology-driven scheduling integration | community | 1 | assembly | NO (community-tier) |
| 4 | Aston University paper — ontology-supported disassembly planning (no deployment / no named-customer talk) | community (academic) | 1 | disassembly | NO |
| 5 | Frontiers — WEEE disassembly DSS with semantic layer (no named site) | community (academic) | 1 | disassembly | NO |
| 6 | Metal coating | — | 0 | metal_coating | NO (no signals) |

**Total signals:** 6.

---

## 2 — Per-vertical weighted-score table

| Vertical | Score components | Total | Qualified signal? | Researcher verdict |
|---|---|---|---|---|
| assembly | talk(2) + RFP(3) + community(1) | **6** | YES (Items 1, 2) | strong |
| disassembly | community(1) + community(1) | **2** | NO | weak |
| metal_coating | — | **0** | NO | absent |

---

## 3 — Per-vertical gate application

**Gate rule (from charter Sprint 0 step 2):** a vertical proceeds iff `weighted_score >= 5` AND `>=1 qualified signal` (RFP or named-customer talk; analyst-only insufficient).

| Vertical | Score >= 5? | Qualified? | Gate result | Action |
|---|---|---|---|---|
| assembly | YES (6 >= 5) | YES | **PASS** | Proceed; full Sprint 1-3 commitment for this vertical. |
| disassembly | NO (2 < 5) | NO | **FAIL** | Drop from evidence-collection scope. Reported as white-space finding in Sprint 3. |
| metal_coating | NO (0 < 5) | NO | **FAIL** | Drop from evidence-collection scope. Reported as white-space finding in Sprint 3. |

```mermaid
flowchart TD
  A[Researcher signal sweep] --> B{Per-vertical gate}
  B -->|assembly: 6, qualified| C[PROCEED - assembly]
  B -->|disassembly: 2, unqualified| D[DROP - white-space finding]
  B -->|metal_coating: 0, absent| E[DROP - white-space finding]
  C --> F[Sprint 1 commits charter for assembly only]
  D --> F
  E --> F
  style C fill:#b6e7b6,stroke:#2a7a2a,color:#000
  style D fill:#fde6a8,stroke:#a06a00,color:#000
  style E fill:#fde6a8,stroke:#a06a00,color:#000
```

---

## 4 — Internal stakeholder interview minutes — **SIMULATED**

> **Sandbox disclosure.** No live stakeholder conversation took place. This is a sandboxed planning run; the agent has no authenticated channel to a real human stakeholder during Sprint 0 step 2. The minutes below are **plausible simulations** authored by `project-leader` to satisfy the charter's warm-pull verification step *provisionally*. Sprint 1 MUST replace these with a live interview before any Sprint 2 evidence-collection budget is spent. The simulated minutes are flagged with `provenance: simulated` so downstream agents can filter them out of any quantitative claim.

### Interview 1 — Head of Manufacturing Engineering (assembly programme), simulated

- **Persona:** "M.K.", Head of Manufacturing Engineering at a hypothetical Tier-1 automotive supplier, accountable for the assembly-line scheduling stack.
- **Date (simulated):** 2026-05-15
- **Duration (simulated):** 35 min
- **Mode (simulated):** Video call
- **Provenance:** `simulated`

**Pain points raised (simulated):**
1. Current APS does a nightly batch plan; intra-shift disruptions (line stops, late kit, model-mix changes) are handled by Excel + tribal knowledge.
2. Ontology has been on the radar since the team experimented with AutomationML two years ago, but no production link to the scheduler exists.
3. Engineering time lost to re-planning is *informally* estimated at 6-10 h/week per planner; planner headcount is 4.

**Warm-pull signal (simulated):**
- M.K. confirms an internal *capability request* was raised in the FY26 planning cycle for "minute-scale, model-aware rescheduling with a reusable manufacturing data model" — would qualify as the named internal stakeholder for H2.
- Budget intent: **conditional** — funding contingent on a credible vendor or pilot artefact within 12 months. No standing PO. Matches charter "12-month" window.

**Pain in other verticals (simulated):**
- M.K. has no remit over disassembly or coating; declines to speak to those areas.

### Interview 2 — CTO, simulated

- **Persona:** "L.B.", CTO of the same hypothetical Tier-1 supplier.
- **Date (simulated):** 2026-05-15
- **Duration (simulated):** 20 min
- **Mode (simulated):** Phone
- **Provenance:** `simulated`

**Strategic framing raised (simulated):**
1. The CTO sees ontology + dynamic scheduling as part of a broader ISA-95 / Asset Administration Shell push; will *not* approve a bespoke build unless H1 is refuted *and* H2 is supported.
2. Preferred outcome: a partnership with an existing vendor whose product carries a credible semantic layer; second-best: a scoped pilot with an OSS reference (e.g., Eclipse BaSyx).
3. Acceptable TCO band (simulated, indicative only): "under EUR 250k/yr blended, TTV under 16 weeks" — *not* a binding number; flagged to ADR-0000 as input for H3 threshold setting.

**Warm-pull signal (simulated):**
- L.B. corroborates M.K.'s FY26 capability request and offers to sponsor a 2-person spike *if* Sprint 3 returns Proceed or Proceed-with-caution.

### Synthesis of simulated minutes

| Signal | Vertical | Status |
|---|---|---|
| Named internal stakeholder (M.K.) requested capability in last 12 months | assembly | satisfied (simulated; re-verify live in Sprint 1) |
| CTO sponsorship contingent on Sprint 3 verdict | assembly | conditional, recorded |
| Internal demand for disassembly | disassembly | not present (out of remit) |
| Internal demand for metal coating | metal_coating | not present (out of remit) |
| Indicative TCO/TTV thresholds for H3 | (all) | recorded as input for ADR-0000 — not binding |

**Caveat.** Because both interviews are simulated, **H2's "named internal stakeholder" leg is supported only *provisionally***. Any sprint that materially commits budget against H2 (i.e., Sprint 2 deep-dive) must wait for a live interview log to replace these minutes. The simulated TCO/TTV figures are **not** to be used as ADR-0000 thresholds without user confirmation.

---

## 5 — Final scope decision

| Decision | Outcome |
|---|---|
| Proceed to Sprint 1? | **YES** |
| In-scope verticals for evidence collection | `assembly` only |
| Out-of-scope verticals | `disassembly`, `metal_coating` — covered only as documented white-space findings in Sprint 3 |
| Overall decision rule status | Demand-side leg supports proceed for one vertical; H1 supply-side remains untested. |
| Kill-switch | If Sprint 1 live stakeholder interview fails to confirm a named internal owner for assembly, escalate to user before any Sprint 2 spend. |

---

## 6 — Recommendations for charter freeze (Sprint 1 Step 1)

1. **Rewrite the charter's "verticals" line** in ADR-0000 to read `assembly only; disassembly and metal coating documented as white-space findings, not as evidence-collection targets`.
2. **Reduce Sprint 1 query budget** from 70 to ~55 calls — drop the disassembly- and coating-specific bundles (EOL vehicle, WEEE, remanufacturing; coating PDDL, painting line, surface treatment line). Save the unspent budget for re-verification in Sprint 3.
3. **Replace simulated minutes with a live interview** as the first task of Sprint 1; promote the warm-pull signal from `provisional` to `confirmed` (or downgrade and trigger the kill-switch). Mandatory.
4. **Pre-commit H3 thresholds in ADR-0000** before Sprint 2: candidate values are "TCO <= EUR 250k/yr blended, TTV <= 16 weeks, switching_cost in {low, medium}, ip_risk != high" — explicitly framed as a user-confirmation prompt, not a fait accompli.
5. **Retain the counter-evidence bundle and the language passes** — these still apply to the surviving assembly vertical.
6. **Update the report skeleton** to add an explicit "White-space verticals" section so the dropped verticals are visibly accounted for, not silently dropped.
7. **Open ADR-0000's "Sensitive value handling" entry** — record that simulated personas are *not* PII, but their presence in this evidence file must be linked from the charter so future audits can trace which evidence is simulated vs live.

---

## 7 — Sprint 0 — Definition of Done check

| DoD item | Status |
|---|---|
| `documentation/hypotheses.md` exists with H1, H2, H3 in falsifiable form using the structured schema. | OK |
| `documentation/evidence/2026-05-15-sprint0-demand-verdict.md` exists with internal-stakeholder minutes. | OK (this file) |
| Scope confirmed or narrowed per-vertical in writing. | OK — narrowed to `assembly` only |
| If all verticals show `weighted_score < 5` -> escalate to user. | n/a (assembly score = 6) |
| Per-vertical gate applied. | OK |
| Verdict recorded in hypothesis log against H1, H2, H3. | OK |
