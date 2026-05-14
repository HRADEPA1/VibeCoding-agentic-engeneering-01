# Agent Workflows

All agents are spawned via the **Task tool** from the main Claude orchestrator. Each runs in an isolated context and returns a structured result.

---

## Team Configuration

### Team Size

Use `--team-size N` (or `-n N`) to cap the active roster to N agents. Agents are selected in priority order:

```
programmer → tester → researcher → architect → project-leader → developer → documenter
```

Any loaded agent not in that list is appended after the prioritised entries. `0` (default) means all agents are active.

```bash
# Full team (default)
python agent/agent_team.py "Add pagination to the REST API"

# Minimal team — programmer + tester only
python agent/agent_team.py --team-size 2 "Fix the failing unit test"

# Core team of 4
python agent/agent_team.py --team-size 4 "Design and implement the auth module"
```

### Execution Style

Use `--style classical` (default) or `--style agile` to change how the supervisor plans and executes work.

```mermaid
flowchart LR
    subgraph Classical["--style classical"]
        direction TB
        C1[Analyse task] --> C2[Generate full plan]
        C2 --> C3[Enrich plan with\nproject-leader · researcher · architect]
        C3 --> C4[Execute plan\nstep by step]
        C4 --> C5[Interactive refinement]
    end

    subgraph Agile["--style agile"]
        direction TB
        A1[Analyse task] --> A2[Sprint backlog]
        A2 --> A3[Sprint 1\n2–4 agent calls]
        A3 --> A4[Sprint review\nadjust priorities]
        A4 --> A5{Done?}
        A5 -->|no| A3
        A5 -->|yes| A6[Final answer]
    end

    style Classical fill:#1e3a5f,color:#fff
    style Agile fill:#1a472a,color:#fff
```

| | Classical | Agile |
|---|---|---|
| Planning | Full upfront plan + enrichment | Sprint backlog only |
| Execution | All steps in sequence | Short iterative sprints |
| Best for | Well-defined tasks, architecture work | Exploratory tasks, evolving requirements |

---

## Agent Roster

Agents are defined in `.claude/agents/` and loaded by the supervisor via `load_agents()`.

| Agent | Model | Role | Output |
|-------|-------|------|--------|
| `researcher` | sonnet-4-6 | Web + academic research; structured findings | Ranked findings + citations |
| `project-leader` | opus-4-7 | Hypothesis tracking, sprint planning, go/no-go decisions | Prioritised backlog / decision |
| `architect` | opus-4-7 | ADRs, Mermaid diagrams, API contracts — no code | ADR + diagram |
| `programmer` | sonnet-4-6 | Implementation, bug fixes, refactoring | Changed files summary |
| `tester` | sonnet-4-6 | Unit tests, REST API checks, and Playwright/Chrome UI tests | PASS/FAIL/WARN report |
| `developer` | sonnet-4-6 | Frontend feature implementation | Changed files summary |
| `documenter` | sonnet-4-6 | Keeps CLAUDE.md, JSDoc, and README accurate | Updated docs |

### Slash-Command → Agent Mapping

Slash commands (`.claude/commands/`) orchestrate agents for common workflows:

| Command | Agents Involved |
|---------|----------------|
| `/research <topic>` | researcher → stores findings via sqlite MCP |
| `/review <path>` | programmer (static) + architect (logic/design) |
| `/analyze <path>` | programmer or researcher depending on input type |
| `/document <path>` | documenter |
| `/deploy-check` | tester + programmer (security scan) + researcher (env validation) |

---

## Research Pipeline (`/research`)

```mermaid
sequenceDiagram
    actor User
    participant SUP as Supervisor
    participant RES as researcher
    participant RM as research-mcp
    participant SQ as sqlite MCP
    participant LOG as agent.log

    User->>SUP: /research <topic>
    SUP->>LOG: RESEARCH_START topic=<topic>

    par Parallel fetch
        SUP->>RES: brave_web_search × 3 queries
        SUP->>RES: fetch_arxiv query=<topic>
        RES->>RM: fetch_arxiv(query, max=20)
        RM-->>RES: papers[]
        RES->>RM: summarize_paper(paper) × N
        RM-->>RES: summaries[]
    end

    RES-->>SUP: web_results[] + academic_results[]

    SUP->>SUP: Merge + deduplicate + rank
    SUP->>SQ: INSERT INTO findings × N

    SUP->>LOG: RESEARCH_COMPLETE results=N duration=Xs
    SUP-->>User: Research Report (Markdown)
```

---

## Code Review Pipeline (`/review`)

```mermaid
sequenceDiagram
    actor User
    participant SUP as Supervisor
    participant STATIC as Static Analysis (sync)
    participant PROG as programmer
    participant ARCH as architect
    participant LOG as agent.log

    User->>SUP: /review <path>
    SUP->>STATIC: lint + type-check + security-scan
    alt Critical errors found
        STATIC-->>SUP: FAIL
        SUP-->>User: ❌ Blocked (static analysis)
    else Clean
        STATIC-->>SUP: OK

        par Parallel review
            SUP->>PROG: logic/correctness/edge-cases
            SUP->>ARCH: SOLID/DRY/naming/complexity
        end

        PROG-->>SUP: issues[] (JSON)
        ARCH-->>SUP: issues[] (JSON)

        SUP->>SUP: Merge, group by severity
        SUP->>LOG: REVIEW_<VERDICT> target=<path> critical=N warnings=N
        SUP-->>User: Review Report (Markdown)
    end
```

---

## Deploy-Check Pipeline (`/deploy-check`)

```mermaid
sequenceDiagram
    actor User
    participant SUP as Supervisor
    participant TEST as tester
    participant PROG as programmer
    participant RES as researcher
    participant LOG as deploy-history.log

    User->>SUP: /deploy-check

    par 3 parallel gates
        SUP->>TEST: run unit tests + REST API checks + Playwright/Chrome UI tests
        SUP->>PROG: npm audit + secret scan + .gitignore check
        SUP->>RES: validate env vars + config files + health checks
    end

    TEST-->>SUP: PASS/FAIL (coverage%)
    PROG-->>SUP: PASS/FAIL (CVE list)
    RES-->>SUP: PASS/FAIL (issues list)

    SUP->>SUP: Aggregate all results

    alt All PASS
        SUP->>LOG: DEPLOY_PASS branch=X commit=Y
        SUP-->>User: ✅ READY TO DEPLOY
    else Any FAIL
        SUP->>LOG: DEPLOY_FAIL failed=<checks>
        SUP-->>User: ❌ BLOCKED — fix required
    end
```

---

## Analyze Pipeline (`/analyze`)

```mermaid
flowchart TD
    IN[$ARGUMENTS] --> DETECT{Auto-detect input type}

    DETECT -->|*.csv / *.json / *.parquet| DATA[Data Analysis Mode]
    DETECT -->|directory / *.py / *.js / *.ts| CODE[Code Analysis Mode]
    DETECT -->|natural language question| ROOT[Root-Cause Mode]

    CODE --> CA[Spawn: code-intelligence subagent]
    CA --> CA1[Structure analysis]
    CA --> CA2[Complexity metrics]
    CA --> CA3[Git hotspots]
    CA --> CA4[Dependency health]

    DATA --> DA1[Profile dataset — pandas describe]
    DA1 --> DA[Spawn: data-analysis subagent]
    DA --> DA2[Distribution + outliers]
    DA --> DA3[Correlation analysis]
    DA --> DA4[Anomaly detection]

    ROOT --> RA[Spawn: root-cause subagent]
    RA --> RA1[Reproduce issue]
    RA --> RA2[Trace execution]
    RA --> RA3[Form + validate hypothesis]
    RA --> RA4[Propose fix]

    CA4 & DA4 & RA4 --> OUT[Structured JSON + Markdown summary]

    style CODE fill:#1a472a,color:#fff
    style DATA fill:#1e3a5f,color:#fff
    style ROOT fill:#4a235a,color:#fff
```
