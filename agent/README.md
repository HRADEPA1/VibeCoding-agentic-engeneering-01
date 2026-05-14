# Agent Team

A reusable supervisor/subagent orchestration framework built on the Claude Agent SDK. Drop this into any project to get a full AI agent team that plans, delegates, executes, and iterates — all driven from the command line.

---

## Architecture

```mermaid
flowchart TD
    User([User request])
    Supervisor["**Supervisor**\nclaude-opus-4-7\nDecomposes task · sequences agent calls · synthesises answer"]
    Answer([answer + summary → inline follow-up chat])

    User --> Supervisor

    subgraph Pool["Subagent pool — each in an isolated ClaudeSDKClient session\nNo direct subagent-to-subagent communication"]
        researcher
        project-leader
        architect
        programmer
        tester
        developer
        documenter
    end

    Supervisor -->|delegates one at a time| Pool
    Pool --> Answer
```

The supervisor uses **structured JSON output** to make every routing decision. It loops until the task is fully answered or `MAX_SUPERVISOR_TURNS` is reached.

---

## Quickstart

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Authenticate — Claude Code OAuth is used automatically when ANTHROPIC_API_KEY is unset.
#    If you prefer an API key, export it before running:
#    export ANTHROPIC_API_KEY=sk-ant-...

# Generate an implementation plan, then enter interactive refinement
python agent/agent_team.py "Add pagination to the REST API"

# Skip planning — run immediately
python agent/agent_team.py --execute "Fix the broken import in src/utils.py"

# Execute an existing plan file
python agent/agent_team.py --run-plan agent/plans/20260514_plan.md

# Run one agent directly
python agent/agent_team.py --agent researcher "Survey of vector database options"

# Limit the team to 3 agents (programmer, tester, researcher)
python agent/agent_team.py --team-size 3 "Add unit tests for the payment module"

# Use agile sprint style instead of upfront planning
python agent/agent_team.py --style agile "Build the user profile feature"

# Combine team size and style
python agent/agent_team.py --team-size 4 --style agile "Refactor the data pipeline"

# List available agents
python agent/agent_team.py --list-agents

# Browse research publications stored in SQLite
python agent/agent_team.py --list-publications
python agent/agent_team.py --list-publications "vector databases"
python agent/agent_team.py --open 7
```

---

## CLI Reference

| Flag | Description |
|------|-------------|
| `<task>` | Natural language task. Omit to read from stdin. |
| `--execute` | Skip planning; run the supervisor immediately. |
| `--run-plan <file>` | Execute an existing plan `.md` file. |
| `--agent <name>` | Bypass the supervisor; run one agent directly. |
| `--list-agents` | Print all loaded agents and exit. |
| `--verbose` / `-v` | Print each agent turn to stderr. |
| `--list-publications [TOPIC]` | List research findings from the SQLite DB, optionally filtered by topic. |
| `--limit N` | Max rows for `--list-publications` (default: 20). |
| `--open <ID>` | Open a publication by database ID in the browser. |
| `--team-size N` / `-n N` | Limit the active team to N agents (0 = all). Priority order: programmer, tester, researcher, architect, project-leader, developer, documenter. |
| `--style {classical,agile}` | Execution style. `classical` (default): full upfront plan → execute. `agile`: sprint backlog → iterative sprints. |

---

## Slash Commands

These run inside Claude Code sessions (`.claude/commands/`):

| Command | What it does |
|---------|-------------|
| `/research <topic>` | Parallel web + arXiv search; stores findings in `data/research.db` |
| `/review <path>` | Static analysis + parallel logic and architecture review |
| `/analyze <path>` | Code, data, or root-cause analysis |
| `/deploy-check` | Tests + security scan + env-config validation |
| `/document <path>` | Generate or update API docs and README |

---

## Agent Roster

| Agent | Model | Role |
|-------|-------|------|
| `researcher` | sonnet-4-6 | Web + academic research; returns structured findings |
| `project-leader` | opus-4-7 | Hypothesis tracking, sprint planning, go/no-go decisions |
| `architect` | opus-4-7 | ADRs, Mermaid diagrams, API contracts — no code |
| `programmer` | sonnet-4-6 | Implementation, bug fixes, refactoring |
| `tester` | sonnet-4-6 | PASS/FAIL/WARN test reports the programmer can act on |
| `developer` | sonnet-4-6 | Frontend feature implementation (Vue / React) |
| `documenter` | sonnet-4-6 | Keeps CLAUDE.md, JSDoc, and README accurate after changes |

Agent definitions live in `.claude/agents/`. Each file is a Markdown document with YAML frontmatter (`name`, `description`, `model`, `tools`).

---

## Adapting to a New Project

1. **Describe your project** — edit `.claude/agents/programmer.md` and `.claude/agents/tester.md` to reflect your stack (language, frameworks, test command, project structure).
2. **Set the model** — frontmatter `model:` field per agent. Use `opus-4-7` for planning/architecture; `sonnet-4-6` for implementation.
3. **Restrict tools** — frontmatter `tools:` controls what each agent can call (`Bash`, `Read`, `Write`, `WebSearch`, `WebFetch`).
4. **Add domain agents** — drop a new `.md` file into `.claude/agents/`. The supervisor picks it up automatically via `load_agents()`.
5. **Configure MCP servers** — edit `.claude/settings.json` to add/remove MCP servers (SQLite, Brave Search, GitHub, custom).

---

## Directory Layout

```
agent/
├── agent_team.py        # Supervisor + subagent runner (entry point)
├── adr/                 # Architecture Decision Records (agent-written)
├── logs/                # Session logs — one file per run
└── plans/               # Generated implementation plans

.claude/
├── agents/              # Agent definition files (*.md)
├── commands/            # Slash-command scripts for Claude Code
├── skills/              # Reusable skill definitions (e.g. github-workflow)
├── logs/                # Claude Code hook audit logs
├── settings.json        # MCP servers, permissions, hooks
└── settings.local.json  # Machine-local overrides (not committed)

data/
└── research.db          # SQLite database for research findings
```

---

## Token Budget

The supervisor applies these disciplines automatically:

- Subagents are instructed to return **JSON only** (no prose), capped at 5 results per source.
- Follow-up turns receive only the **compressed context** (answer + summary), not raw history.
- `autoCompact: true` in `settings.json` auto-compacts the conversation near the context limit.

See [Token Budget details in the MCP documentation](../resources/TOKEN_BUDGET.md) if available, or the inline comments in `agent_team.py`.

---

## Session Logs

Every run writes a timestamped log to `agent/logs/`:

```
agent/logs/20260514_143022_add_pagination.log
```

Each log captures every USER → AGENT exchange plus token usage per call.

---

## Requirements

All runtime dependencies are pinned in `requirements.txt` at the repository root:

```
claude-agent-sdk
anyio
```

Install with:

```bash
pip install -r requirements.txt
```

The `ANTHROPIC_API_KEY` environment variable is intentionally cleared at startup so Claude Code's stored OAuth session takes precedence. Set it explicitly only if you want to use a raw API key instead.
