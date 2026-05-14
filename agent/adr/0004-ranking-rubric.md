# ADR-0004 — Ranking Rubric (Pre-committed for Sprint 2)

- **Date:** 2026-05-14
- **Status:** Accepted
- **Sprint:** 1 (Step 2) — pre-committed BEFORE Sprint 2 deep-dive begins.
- **Owner:** architect

---

## 1. Context

The ranker runs in Sprint 2 step 6, after enrichment and patent scan. To prevent rubric-shopping (post-hoc weight tuning to favour a preferred candidate), we **freeze the rubric now** with all weights, all per-criterion rubrics, the OA tie-break, the R1 gate, and the buy-vs-build sub-schema. Any subsequent change requires an explicit ADR-0004-revN companion.

The hypothesis log (H1, H2, H3) requires the rubric to:

1. Reward **deployment maturity** above all (H1: does it actually run in industry?).
2. Reward **dynamism** (H2: does it react to events within `rescheduling_latency_band`?).
3. Reward **industrial partnership and reproducibility** to filter R5 marketing prose.
4. Tolerate single-source R1 only with a `provisional` flag — vendor self-reports cannot win the gate alone.

---

## 2. Decision

### 2.1 Linear weighted ranker — main score

```
score = 0.30·Deployment + 0.20·Dynamism + 0.15·Partner + 0.15·Reproducibility
      + 0.10·Benchmark  + 0.10·Recency
      (+ 0.02 OA tie-break, applied only on ties to ≤ 0.005)
```

Maximum score = 1.00 (10/10 on every criterion). OA tie-break adds at most 0.02.

### 2.2 Per-criterion rubric (0-10 each)

| Criterion | 0 | 3 | 6 | 8 | 10 |
|---|---|---|---|---|---|
| **Deployment** (uses `deployment_tier` + `evidence_class`) | S1, R5 | S1, R3-R4 | S2, R3 | S2, R2 | S3 with R1 (two sources) |
| **Dynamism** (uses `rescheduling_latency_band` + `event_model_present`) | not_reported | >60min, no event model | 10-60min OR event model present | 1-10min, event model present | <1min, event model present, A-Box-triggered |
| **Partner** (uses `industrial_partner` + `dataset`) | none | named partner only in marketing | named partner with workshop paper | named partner with peer-reviewed paper | named OEM/Tier-1 partner with public benchmark |
| **Reproducibility** (uses `dataset` + `license` + `url_archived`) | proprietary, no archive | proprietary, archive present | code available, no dataset | OSS code + dataset, archive present | OSS code + public dataset + reproducibility kit (e.g. ReScience badge) |
| **Benchmark** (uses `dataset` + comparative results) | none | toy / synthetic | one published benchmark, single result | multi-benchmark, ablations | SOTA on a public assembly benchmark |
| **Recency** (uses `year`) | <2018 | 2018-2019 | 2020-2021 | 2022-2023 | 2024-2026 |

### 2.3 OA tie-break

If two candidates' main scores differ by ≤ 0.005, add `+0.02` to the candidate whose `license` is in `{Apache-2.0, MIT, BSD-2-Clause, BSD-3-Clause, MPL-2.0}` (open-access permissive). If both are OA or both are not, no tie-break is applied.

### 2.4 R1 gate (anti-vendor-self-report)

A candidate receives the **R1 evidence_class only if both** of the following hold:

- The deployment claim appears in **two independent sources** (vendor doc AND a third-party publication / news article / case study; OR two independent third-party sources).
- Neither source is a press release authored by the vendor's PR team for the other source.

If only **one source** asserts R1-level deployment:

- `evidence_class` is downgraded to `R2`.
- `provisional = true` is set.
- The candidate is **routed to the caution tier** in the ranker (eligible for shortlist only after Sprint 3 re-verification confirms a second source).

### 2.5 Buy-vs-build-vs-partner scoring schema

For each shortlist candidate, project-leader computes a separate verdict score using:

```
bbp_score = 0.25·CapEx + 0.25·OpEx + 0.20·TTV + 0.20·StrategicFit + 0.10·SwitchingCost
```

| Sub-criterion | 0-10 mapping |
|---|---|
| **CapEx** | Maps from `indicative_price_band`: free=10, <10k€=9, 10-100k€=7, 100k-1M€=4, >1M€=1, unknown=5. |
| **OpEx** | Estimated from `licensing_model` + named integrators: OSS-permissive=9, OSS-copyleft=7, dual=6, commercial-subscription=5, commercial-perpetual=4, unknown=5. |
| **TTV** (time-to-value) | Inverse of `ttv_weeks`: ≤4w=10, 5-8w=8, 9-16w=6, 17-26w=4, 27-52w=2, >52w or null=1. |
| **StrategicFit** | Project-leader's qualitative score (0-10) against the project's stated goals. Single-blind: rated before reading capex/opex. |
| **SwitchingCost** | Direct: low=10, medium=5, high=0. |

Verdict thresholds (provisional, refined in Sprint 2):

- `bbp_score ≥ 7.5` → **BUY** recommended.
- `5.0 ≤ bbp_score < 7.5` → **PARTNER** (consortium / co-development).
- `bbp_score < 5.0` → **BUILD** (in-house effort justified).

### 2.6 Pre-commit attestation

This rubric is **frozen as of 2026-05-14**. Any change before the Sprint 2 ranker run requires:

1. A new ADR (`0004-revN-…`) explaining the rationale.
2. A re-run of the pilot (Sprint 1 step 5) with the new weights to confirm no candidate flips tier without justification.

---

## 3. Consequences

**Positive**

- Rubric is auditable and rubric-shop-proof: any reviewer can recompute scores from the CandidateRecord v1.1 fields alone.
- R1 gate kills the most common false-positive (vendor self-report).
- Buy-vs-build schema is decoupled from the main ranker — strategic fit can be re-rated without disturbing technical rankings.

**Negative / costs**

- Six criteria + six sub-criteria = 12 numbers to fill per shortlist candidate; ~10 min/candidate of project-leader time.
- StrategicFit is qualitative; inter-rater reliability is unmeasured at this scale (n ≈ 12-18 shortlist).

---

## 4. Rejected alternatives

| Alternative | Rejected because |
|---|---|
| **AHP (Analytic Hierarchy Process)** with pairwise comparisons | O(n²) judgements at n=18 = 153 pairs; not justifiable for sprint-scale work. |
| **Equal weights across all criteria** | Fails to express the H1 priority (deployment > everything). |
| **ML-learned weights from a labelled training set** | We have no labelled training set; would invent ground truth. |
| **Vendor-only ranker (skip academic candidates)** | Cuts off S2/S3 academic systems with industrial trials — exactly the H2 sweet spot. |
| **Single combined score (rank + buy-vs-build merged)** | Confounds technical merit with commercial fit; a strong technical candidate that flunks BUY should still be a PARTNER candidate. |

---

## 5. References

- ADR-0001 (`deployment_tier`).
- ADR-0002 (`evidence_class`, `licensing_model`, `indicative_price_band`, `ttv_weeks`, `switching_cost`).
- ADR-0000 §6 (verdict logic feeds buy-vs-build).
- `documentation/hypotheses.md` H1, H2, H3.
