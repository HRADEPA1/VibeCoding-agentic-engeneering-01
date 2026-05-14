# ADR-0006 — Source-Discovery MCP Fallback Tree

- **Date:** 2026-05-14
- **Status:** Accepted
- **Sprint:** 1 (Step 2)
- **Owner:** architect

---

## 1. Context

Sprint 0 verified that **research-mcp is NOT available** this engagement. We must operate with built-in tools (`WebSearch`, `WebFetch`, `Bash` for `curl`) plus the public APIs that respond cleanly:

| Tool | Status (per ADR-0000 §9) | Notes |
|---|---|---|
| Semantic Scholar API | OK (HTTP 200) | First choice for paper discovery. |
| OpenAlex API | OK (HTTP 200) | Use `is_oa=true` filter for OA full text. |
| arXiv API | OK (HTTP 200) | Direct `curl http://export.arxiv.org/api/query?...` |
| CORDIS | OK | Direct API for EU project lookup. |
| Wayback SPN | OK | Universal archival sink (ADR-0005). |
| CORE | DEGRADED (HEAD blocked) | WebFetch on full URL only. |
| IEEE Xplore | BLOCKED (HTTP 418) | WebFetch on individual paper URLs; resolve via OpenAlex DOI. |
| ACM DL | BLOCKED (HTTP 403) | WebFetch on paper URLs; OpenAlex/SS as primary discovery. |
| Scopus / WoS | DEGRADED (auth required) | WebFetch on public project pages only. |

The fallback tree below resolves "which tool first for which query type" — eliminates ad-hoc routing decisions during Sprint 1 execution.

---

## 2. Decision

### 2.1 Per query-type routing

| Query type | Primary | Secondary | Tertiary | Last-resort |
|---|---|---|---|---|
| **arXiv DOI / paper ID lookup** | `curl http://export.arxiv.org/api/query?id_list=<id>` | Semantic Scholar `/graph/v1/paper/arXiv:<id>` | OpenAlex `/works/doi:10.48550/arXiv.<id>` | WebFetch `arxiv.org/abs/<id>` |
| **OA full text (any venue)** | OpenAlex `/works?filter=is_oa:true,...` | Semantic Scholar `/graph/v1/paper/search?openAccessPdf` | CORE WebFetch | arXiv if preprint exists |
| **Paywalled abstract (paper title only)** | Semantic Scholar `/graph/v1/paper/search?query=<title>` | OpenAlex `/works?search=<title>` | WebFetch on Google Scholar result | (give up; record `evidence_class=R5` if no alt) |
| **IEEE Xplore paper** | OpenAlex DOI resolution | Semantic Scholar by title | WebFetch `ieeexplore.ieee.org/document/<id>` | (degrade evidence_class) |
| **ACM DL paper** | OpenAlex DOI resolution | Semantic Scholar by title | WebFetch `dl.acm.org/doi/<doi>` | (degrade evidence_class) |
| **Vendor case study / white paper** | WebFetch on vendor URL directly | Wayback `web.archive.org/web/*/url` | Google Scholar via WebFetch | (record as R5) |
| **EU funded project (CORDIS)** | CORDIS direct API | OpenAlex `/works?filter=grants.funder:cordis` | WebFetch on `cordis.europa.eu/project/id/<id>` | (skip) |
| **Patent search (Sprint 2 step 5)** | WebFetch `worldwide.espacenet.com` | WebFetch `patents.google.com/?q=<query>` | WebFetch USPTO PAIR | (record `ip_risk=not_assessed`) |
| **Archival of any URL** | Wayback `web.archive.org/save/<url>` (3 retries — ADR-0005) | Soft-archive (curl + SHA-256) | — | (record incident in notes) |

### 2.2 Decision tree (visual)

```mermaid
flowchart LR
    Q[Query] --> T{Query type?}

    T -- arXiv ID --> A1[curl arxiv.org/api/query]
    A1 -- 200 --> OUT([Result])
    A1 -- fail --> A2[Semantic Scholar]
    A2 -- 200 --> OUT
    A2 -- fail --> A3[OpenAlex DOI]
    A3 -- 200 --> OUT
    A3 -- fail --> A4[WebFetch arxiv.org/abs]
    A4 --> OUT

    T -- OA full text --> O1[OpenAlex is_oa=true]
    O1 -- 200 --> OUT
    O1 -- fail --> O2[Semantic Scholar openAccessPdf]
    O2 -- 200 --> OUT
    O2 -- fail --> O3[CORE WebFetch]
    O3 --> OUT

    T -- IEEE/ACM --> P1[OpenAlex DOI resolve]
    P1 -- 200 --> OUT
    P1 -- fail --> P2[Semantic Scholar by title]
    P2 -- 200 --> OUT
    P2 -- fail --> P3[WebFetch paywalled URL]
    P3 --> OUT

    T -- Vendor doc --> V1[WebFetch vendor URL]
    V1 -- 200 --> OUT
    V1 -- fail --> V2[Wayback existing snapshot]
    V2 --> OUT

    T -- CORDIS --> C1[CORDIS API]
    C1 --> OUT

    T -- Patent --> Pat1[Espacenet WebFetch]
    Pat1 -- 200 --> OUT
    Pat1 -- fail --> Pat2[Google Patents]
    Pat2 --> OUT

    T -- Archive --> Ar1[Wayback SPN x3]
    Ar1 -- 200 --> OUT
    Ar1 -- fail --> Ar2[Soft-archive sha256]
    Ar2 --> OUT

    style OUT fill:#bbf7d0
```

### 2.3 Rate-limit and call-budget notes

- Semantic Scholar: 100 req/5min unauthenticated. Sprint 1 budget allows ≤55 calls — well within.
- OpenAlex: 100k/day; no concern.
- arXiv: "be nice", target ≤1 req/3s. Sleep between batched calls.
- Wayback SPN: 30/min soft cap; combined with the 165 s back-off in ADR-0005 we stay within.

### 2.4 Evidence provenance recording

For every successful fetch, store the resolution path in `notes` of the CandidateRecord:

```
"resolved_via": "openalex_doi -> WebFetch ieeexplore (200) -> wayback (200)"
```

This makes the fallback tree auditable per candidate.

---

## 3. Consequences

**Positive**

- Eliminates per-query "where do I look first?" deliberation; routing is deterministic.
- Sprint 1 call-budget stays predictable (≤4 calls per candidate worst-case for paper lookup).
- Provenance string in `notes` makes the path reproducible.

**Negative / costs**

- IEEE/ACM paywalled abstracts may genuinely fail (no fallback works). Acceptable: such candidates degrade to `R5` and drop out of shortlist via the rubric.
- Espacenet rate limits are not well documented; patent scan in Sprint 2 may need throttling.

---

## 4. Rejected alternatives

| Alternative | Rejected because |
|---|---|
| **Always use WebFetch first (skip APIs)** | Slower (~3-5x), wastes call budget, gives unstructured HTML. |
| **Only use APIs (skip WebFetch fallback)** | Loses ~30% of paywalled venues entirely. |
| **Pay for Scopus / WoS API access** | Out of scope for this engagement; not in Sprint 0 charter. |
| **Manual researcher per query** | Defeats automation goal; not in CLAUDE.md. |
| **Use Google Scholar as primary** | No stable API; rate-limits aggressively; would burn the call budget on a single search. |

---

## 5. References

- ADR-0000 §9 (tool readiness matrix).
- ADR-0005 (Wayback usage detail).
- ADR-0007 (researcher subagent JSON contracts include the `resolved_via` provenance string).
