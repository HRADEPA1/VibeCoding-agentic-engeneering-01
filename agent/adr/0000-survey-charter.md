# ADR-0000 — Survey Charter: Ontology-Driven Dynamic Planning & Scheduling

| Field | Value |
|---|---|
| **Date** | 2026-05-14 |
| **Status** | Accepted |
| **Owner** | `project-leader` |
| **Survey id** | `ontology-sched-2026-05` |
| **Source plan** | `agent/plans/20260514_210045_check_if_exist_any_solution_sover_for_dynamic_plan.md` (v4) |
| **Branch** | `research/ontology-scheduling-survey` |
| **Supersedes** | — |

This ADR freezes the falsifiable scope, decision rule, ranking weights, and cost ceiling for the 3-sprint survey. Any post-freeze change requires a superseding ADR.

---

## 1. Hypotheses (frozen — verbatim from v4 plan)

### H1 — Existence
> At least **one production-grade deployment** exists of an **ontology-driven dynamic scheduler** in discrete manufacturing (assembly vertical only — see §5), where:
> - **"Ontology"** = the domain is described by a **formal schema (T-Box)** to which **different instance data (A-Box)** can be applied — schema and data are explicitly separated.
> - **"Dynamic"** = the system **computes the next production steps from current state**, sourced from **IoT/MES signals** or **user-supplied simulation input**, and **replans within minutes** when state changes.
> - **"Production-grade"** = deployed at a named industrial site with corroborating evidence (peer-reviewed case study, customer talk, or analyst report).
>
> **Proceed action:** Scoped pilot procurement (backlog Sprint 4 or 6).
> **Riskiest assumption:** ontology depth (S2+ with explicit T-Box/A-Box separation) and minute-scale dynamic replanning co-exist in ≥1 deployed discrete-manufacturing system.
> **Falsifier:** Sprint 1–2 evidence sweep yields R1=0 with `record_version>=2` enrichment complete.

### H2 — Demand
> Weighted demand-signal score **≥5 per surviving vertical** (RFP=3, analyst=2, talk=2, community=1) **AND ≥1 named internal stakeholder** requested this capability in the last 12 months.
>
> **Proceed action:** Full 3-sprint commitment authorised (for surviving verticals).
> **Sprint 0 outcome:** `assembly=6 (qualified, proceed)`, `disassembly=2 (unqualified, drop)`, `metal_coating=0 (absent, drop)`. See `documentation/evidence/2026-05-15-sprint0-demand-verdict.md`.
> **Riskiest assumption:** the SIMULATED internal pull recorded in the demand-verdict file will be confirmed by a live human stakeholder during Sprint 1. If not, H2 collapses to refuted across all verticals → Pause.
> **Falsifier:** Live stakeholder interview (Sprint 1) returns no named owner with a 12-month budget intent.

### H3 — Commercial viability of the top R1 (PROVISIONAL — awaiting user ratification)
> Indicative **TCO ≤ €Y/yr**, **ttv_weeks ≤ Z**, **switching_cost ∈ {low, medium}**, **no fatal IP encumbrance**.
>
> **Conservative defaults set here (must be ratified by user before Sprint 2 evidence is scored against H3):**
> - **€Y = €250 000 / year** (TCO ceiling)
> - **Z = 26 weeks** (time-to-value ceiling)
> - **switching_cost band ceiling = medium**
> - **no fatal IP encumbrance** (i.e. `ip_risk ∈ {low, medium}`)
>
> **Proceed action:** Commit to vendor-partnership term sheet (backlog Sprint 6).
> **Riskiest assumption:** a top-ranked R1 candidate exists *and* clears commercial thresholds simultaneously.
> **Falsifier:** top R1 lands with `ip_risk=high` OR `switching_cost=high` OR `ttv_weeks > 26` OR `TCO > €250k`.
> **Flag:** This row is `PROVISIONAL`. Until ratified, no H3 verdict may be issued.

---

## 2. Decision rule (pre-committed; applied Sprint 3)

Let `R1` = count of `deployment_tier=R1` candidates with `record_version≥2`; `R2` = same for tier R2.

| Condition | Decision |
|---|---|
| `R1 ≥ 1` (with ≥2 independent sources) | **Proceed** to pilot spike (backlog Sprint 4) |
| `R1 = 1` with single-source evidence only | **Proceed with caution** (scoped pilot + vendor partnership) |
| `R1 = 0 AND R2 ≥ 3 AND demand strong` | **Pivot** to internal-build ADR |
| `R1 + R2 < 2 OR demand absent` | **Pause** programme |

**Kill-switch:** If after Sprint 2 close `R1 = 0 AND R2 < 3`, project-leader escalates to user before authorising Sprint 3 spend.

---

## 3. Ranking weights (frozen)

Linear weighted sum over normalised [0,1] axes:

| Axis | Weight |
|---|---|
| Deployment tier | **30** |
| Dynamism rigour | **20** |
| Industrial partner | **15** |
| Reproducibility | **15** |
| Benchmark presence | **10** |
| Recency | **10** |
| _Tie-break_: open-access bonus | **+0.02** |

Secondary tie-break order: higher `evidence_provenance` → `deployment_age_months ≥ 6` → OA bonus.

---

## 4. Cost ceiling (frozen)

| Bucket | Calls | Notes |
|---|---|---|
| **Total cap** | **200** | Hard ceiling across all 3 sprints + Sprint 0 |
| Sprint 0 (consumed) | ~15 | Demand probe + verdict |
| Sprint 1 (nominal 70) | **55 effective** | 70 − 15 already spent in S0 |
| Sprint 2 | 80 | |
| Sprint 3 | 50 | **Abandonable** if Sprint 2 verdict already decisive |

**70 % checkpoint cut-down (Sprint 2):** If, at the 70 % mark, fewer than 70 % of long-list entries have `record_version≥2` AND all R1/R2 mandatory fields populated, the long-list is cut from 30 → 20 before enrichment proceeds.

---

## 5. Scope (frozen — narrowed after Sprint 0)

| Aspect | In scope | Out of scope |
|---|---|---|
| Verticals | **Assembly only** | Disassembly (`weighted_score=2`, unqualified → white-space finding in Sprint 3); metal coating (`score=0` → white-space finding) |
| Industries | Discrete manufacturing | Process manufacturing, logistics, construction |
| Solver paradigms | CP/MILP/SAT/PDDL/HTN/MAS/RL/hybrid under an ontology layer | Pure ML schedulers with no schema layer |
| Ontology formalisms | OWL/RDF, SysML, AutomationML, IEC 62264/B2MML, ISA-95, AAS, OntoCAPE, MASON, ADACOR | Relational class hierarchies labelled "ontology" without T-Box/A-Box separation (= S1 only) |
| Publication-date cutoff | **≥ 2015** (post-OWL 2 stabilisation) | Pre-2015 cited as foundational only |

Disassembly and metal coating remain **reportable** in the final Sprint 3 deliverable as **white-space findings**, not evidence-collection targets.

---

## 6. Riskiest design assumption (single)

The **S1/S2/S3 ontology-strictness ladder** is a sound discriminator separating "real" ontology-driven systems from rebranded relational schemas. **Validation:** a 5–7-entry **tiered pilot** in Sprint 1 step 5, hand-coding strictness against the rubric and inspecting inter-coder agreement.

---

## 7. Sensitive-value handling

- Practitioner-outreach identity resolves from the env var **`OUTREACH_IDENTITY`** at runtime.
- Identity is **never committed**, **never embedded in prompts**, **never logged**.
- Refuse any task that would echo `OUTREACH_IDENTITY` or other secrets.

---

## 8. Decision authority

- **`project-leader`** is empowered to issue the final go/no-go verdict at Sprint 3 close.
- **Kill-switch escalation** to the user is required if `R1 = 0 AND R2 < 3` after Sprint 2.
- **H3 thresholds** in §1 are PROVISIONAL and require explicit user ratification before any H3 verdict.
- **Exec one-pager audience persona** (provisional): **Head of Operations**. Awaiting user confirmation.

---

## 9. Tool & MCP substitution table

Probed 2026-05-14. Endpoints not reachable from the sandbox are substituted as below.

| Tool / API | Reachable? | Substitution / decision tree |
|---|---|---|
| `research-mcp` (fetch_arxiv, summarize_paper, store_finding) | NO (server.js absent under `mcp-servers/`) | Direct `curl` against `https://export.arxiv.org/api/query` (reachable, HTTP 200); store findings via `sqlite3 data/research.db` |
| Semantic Scholar API | YES (HTTP 200) | Use directly |
| OpenAlex API | YES (HTTP 200) | Use directly; apply `is_oa=true` filter |
| CORE API | DEGRADED (HEAD blocked, GET 301) | WebFetch fallback; honour OAI-PMH redirect chain |
| IEEE Xplore | NO (HTTP 418) | WebFetch on individual paper URLs; if blocked, retrieve via OpenAlex DOI resolution |
| ACM DL | NO (HTTP 403) | WebFetch on paper URLs; OpenAlex/Semantic Scholar as primary discovery |
| CORDIS | YES (HTTP 200) | Use directly |
| Scopus | DEGRADED (HTTP 307 redirect; requires auth) | WebFetch on public project pages only; cite via OpenAlex DOI lookup |
| Web of Science | DEGRADED (HTTP 301 redirect; requires auth) | Same as Scopus |
| Wayback Save-Page-Now | YES (HTTP 200) | Use directly for every R1/R2 source URL |
| arXiv API | YES (HTTP 200) | Use directly |

**Universal fallback:** `WebFetch`. **Decision tree:** (a) try native API → (b) if HEAD/GET ≥400, fall back to WebFetch on the public URL → (c) if WebFetch fails or auth-walled, resolve via OpenAlex DOI → (d) record `evidence_provenance` accordingly and downgrade the candidate's `evidence_class` if no alternative source can be obtained.

---

## 10. Change log

| Date | Author | Change |
|---|---|---|
| 2026-05-14 | project-leader | Initial freeze (Accepted). H3 thresholds flagged PROVISIONAL. |

---

## 11. Pre-committed verdict / decision rule (appended 2026-05-14, ADR-0001..0007 batch)

The following Mermaid `flowchart TD` is the **frozen decision rule** for the Sprint 3 BUY / PARTNER / BUILD verdict. Pre-committed BEFORE Sprint 2 deep-dive begins; any change requires an ADR revision.

```mermaid
flowchart TD
    Start([Shortlist candidate<br/>Sprint 2 step 7]) --> R1{evidence_class<br/>= R1?}

    R1 -- No --> Caution[Caution tier:<br/>not eligible for BUY<br/>route to PARTNER/BUILD only]
    R1 -- Yes --> Prov{provisional<br/>= true?}

    Prov -- Yes --> Reverify[Sprint 3 re-verification<br/>required before verdict]
    Prov -- No --> Tier{deployment_tier<br/>= S3?}

    Reverify -- 2nd source confirms --> Tier
    Reverify -- still single-source --> Caution

    Tier -- Yes --> Score{bbp_score?}
    Tier -- No --> Tier2{deployment_tier<br/>= S2?}

    Tier2 -- Yes --> Score
    Tier2 -- No --> Build[BUILD<br/>S1 systems offer<br/>insufficient differentiation]

    Score -- ">= 7.5" --> Buy[BUY<br/>main_score also gates;<br/>require >= 0.65]
    Score -- "5.0 - 7.49" --> Partner[PARTNER<br/>consortium / co-development]
    Score -- "< 5.0" --> Build

    Caution --> PartnerOrBuild{bbp_score?}
    PartnerOrBuild -- ">= 5.0" --> Partner
    PartnerOrBuild -- "< 5.0" --> Build

    style Buy fill:#bbf7d0,stroke:#166534
    style Partner fill:#bfdbfe,stroke:#1e40af
    style Build fill:#fde68a,stroke:#92400e
    style Caution fill:#fecaca,stroke:#991b1b
```

**Hard gates summarised:**

1. `evidence_class != R1` → **never** BUY.
2. `provisional = true` → **must** re-verify before verdict; otherwise routed to caution tier.
3. `deployment_tier = S1` → **never** BUY (S1 lacks the ontology-native capability that the project requires; ADR-0001).
4. `bbp_score >= 7.5` AND `main_score >= 0.65` AND R1 (two sources, non-provisional) AND `deployment_tier ∈ {S2,S3}` → BUY.
5. Otherwise PARTNER (5.0 ≤ bbp_score < 7.5) or BUILD.

| Date | Author | Change |
|---|---|---|
| 2026-05-14 | architect | Appended verdict decision rule (Mermaid + hard gates). Pre-committed before Sprint 2. |
