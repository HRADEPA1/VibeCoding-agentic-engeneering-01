#!/usr/bin/env python3
"""
agent_team.py — Supervisor/subagent orchestration for an AI agent team.

Pattern: A supervisor agent coordinates specialised subagents via an explicit
control loop.  The supervisor decides which subagent to call (or to finish),
constructs a self-contained task, collects the result, and repeats until the
original request is fully answered.

Key characteristics
-------------------
- Hierarchical: supervisor leads; subagents report back only to the supervisor.
- Isolated sessions: each subagent runs in its own ClaudeSDKClient context.
- No direct subagent-to-subagent communication.
- Structured output (JSON schema) drives every supervisor decision.

Usage
-----
    # Default: generate plan → interactive refinement loop (Ctrl-C to exit)
    python agent/agent_team.py "Research OPC-UA security best practices"
    python agent/agent_team.py --list-agents

    # Skip planning and execute immediately
    python agent/agent_team.py --execute "Fix the MQTT reconnect bug"

    # Run a single subagent directly
    python agent/agent_team.py --agent researcher "OPC-UA threat model"

Requirements
------------
    pip install claude-agent-sdk anyio
"""

from __future__ import annotations

import argparse
import os
import re
import select
import sqlite3
import sys
import textwrap
import webbrowser
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

# When ANTHROPIC_API_KEY is set to an invalid/expired value it overrides
# Claude Code's stored session credentials in every subprocess the SDK spawns,
# causing "Invalid API key" failures.  Remove it so subprocesses fall back to
# the OAuth session that Claude Code manages internally.
os.environ.pop("ANTHROPIC_API_KEY", None)

import json as _json

import anyio
from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ResultMessage,
    TextBlock,
    query,
)

# ── Configuration ──────────────────────────────────────────────────────────────

REPO_ROOT  = Path(__file__).resolve().parent.parent
AGENTS_DIR = REPO_ROOT / ".claude" / "agents"
PLANS_DIR  = Path(__file__).resolve().parent / "plans"
LOGS_DIR   = Path(__file__).resolve().parent / "logs"
DB_PATH    = REPO_ROOT / "data" / "research.db"

DEFAULT_MODEL    = "claude-sonnet-4-6"
SUPERVISOR_MODEL = "claude-opus-4-7"

# Approximate context-window sizes (tokens) per model — used for limit warnings.
_MODEL_CONTEXT: dict[str, int] = {
    "claude-opus-4-7":   200_000,
    "claude-sonnet-4-6": 200_000,
    "claude-haiku-4-5":  200_000,
}

MAX_SUPERVISOR_TURNS = 20

# Per-result char cap in supervisor history — prevents O(n²) token growth across turns.
_MAX_RESULT_HISTORY_CHARS = 4_000

# Default agent priority order used when --team-size limits the roster.
# Earlier entries are included first; agents not in this list are appended last.
TEAM_PRIORITY: list[str] = [
    "programmer",
    "tester",
    "researcher",
    "architect",
    "project-leader",
    "developer",
    "documenter",
]

# Maps frontmatter tool names → local names → Claude Code tool names
_TOOL_ALIAS: dict[str, str] = {
    "Bash":      "bash",
    "Read":      "read_file",
    "Write":     "write_file",
    "WebSearch": "web_search",
    "WebFetch":  "web_fetch",
}

_TOOL_NAME_TO_CC: dict[str, list[str]] = {
    "bash":       ["Bash"],
    "read_file":  ["Read"],
    "write_file": ["Write", "Edit"],
    "web_search": ["WebSearch"],
    "web_fetch":  ["WebFetch"],
}

# ── Agent definition ───────────────────────────────────────────────────────────

@dataclass
class AgentDef:
    name:        str
    description: str
    model:       str
    tools:       list[str]
    system:      str


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Split YAML-style frontmatter from body text."""
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    meta: dict[str, str] = {}
    for line in parts[1].strip().splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
    return meta, parts[2].strip()


def _resolve_tool_names(raw: str) -> list[str]:
    """Convert a comma-separated frontmatter tools string to local tool names."""
    names    = [t.strip() for t in raw.split(",") if t.strip()]
    resolved = [_TOOL_ALIAS.get(n, n) for n in names]
    return resolved or list(_TOOL_ALIAS.values())


def load_agents() -> dict[str, AgentDef]:
    """Read every .md file in AGENTS_DIR and return a name → AgentDef map."""
    agents: dict[str, AgentDef] = {}
    for path in sorted(AGENTS_DIR.glob("*.md")):
        meta, body = _parse_frontmatter(path.read_text())
        name  = meta.get("name", path.stem)
        tools = _resolve_tool_names(meta.get("tools", ""))
        agents[name] = AgentDef(
            name        = name,
            description = meta.get("description", ""),
            model       = meta.get("model", DEFAULT_MODEL),
            tools       = tools,
            system      = body,
        )
    return agents


def filter_agents_by_size(agents: dict[str, AgentDef], size: int) -> dict[str, AgentDef]:
    """Return a subset of *agents* limited to *size* members.

    Agents are selected in TEAM_PRIORITY order; any loaded agent not listed in
    TEAM_PRIORITY is appended after the prioritised entries.  If size <= 0 or
    size >= len(agents), the full roster is returned unchanged.
    """
    if size <= 0 or size >= len(agents):
        return agents
    ordered  = [n for n in TEAM_PRIORITY if n in agents]
    ordered += [n for n in agents if n not in ordered]
    selected = ordered[:size]
    return {n: agents[n] for n in selected}


def _cc_tools_for_agent(agent: AgentDef) -> list[str]:
    """Return the Claude Code tool names the agent is allowed to use."""
    cc_tools: list[str] = []
    for local_name in agent.tools:
        cc_tools.extend(_TOOL_NAME_TO_CC.get(local_name, []))
    return cc_tools


# ── Supervisor structured-output schema ────────────────────────────────────────

_SUPERVISOR_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "action": {
            "type": "string",
            "enum": ["delegate", "finish"],
            "description": "'delegate' to assign work to a subagent, 'finish' to return the final answer",
        },
        "delegate_to": {
            "type": "string",
            "description": "Name of the subagent to delegate to (required when action is 'delegate')",
        },
        "task": {
            "type": "string",
            "description": "Full, self-contained task for the subagent (required when action is 'delegate')",
        },
        "answer": {
            "type": "string",
            "description": "Final answer for the user (required when action is 'finish')",
        },
        "summary": {
            "type": "string",
            "description": "One-paragraph summary of agents called and outputs combined (required when action is 'finish')",
        },
    },
    "required": ["action"],
    "additionalProperties": False,
}

_SUPERVISOR_SYSTEM = """\
You are the **Supervisor** for an AI agent team assembled to tackle complex engineering and research tasks.

Your job is to decompose the user's request into a sequence of subagent tasks,
dispatch them one at a time, and synthesise the results into a final answer.

## Agent roster

{roster}

## Slash-command shortcuts (delegate to the matching agent)

| Command | Agent | Purpose |
|---------|-------|---------|
| `/research <topic>` | researcher | Parallel web + arXiv search, store findings in SQLite |
| `/review <path>` | reviewer | Static analysis + logic + architecture review |
| `/analyze <path>` | analyzer | Code, data, or root-cause analysis |
| `/deploy-check` | security + env | Tests, secrets scan, env-var validation |
| `/document <path>` | documenter | Generate/update docs and README |

Research findings are stored in `./data/research.db` → table `findings`.
Users can browse stored publications with `--list-publications` and open them with `--open <ID>`.

## Token budget discipline

- Request **JSON-only** responses from subagents (no prose outside the JSON block).
- Cap result sets: 5 web sources, 5 papers, 30 issues maximum per subagent call.
- Pass only the **compressed context** (answer + summary) to follow-up turns — never raw history.
- Choose `finish` as soon as the request is fully addressed; do not make unnecessary extra calls.

## Workflow

{workflow_rules}
""".strip()

_WORKFLOW_RULES_CLASSICAL = """\
1. **Decompose first** — think through all the steps before calling the first agent.
2. **Self-contained tasks** — every task you send to a subagent must include all
   context it needs; subagents have no memory of other steps or conversations.
3. **Route by role** — match each step to the agent whose description best fits.
   Do not ask the programmer to do research, or the researcher to write code.
4. **Chain results** — pass relevant findings from one subagent into the task
   you send to the next one.
5. **Minimal calls** — choose 'finish' as soon as the request is fully addressed.
   Unnecessary extra calls waste time and money.
6. **Evidence gate** — for any architectural decision, require the researcher or
   project-leader to validate the hypothesis before the programmer commits effort.
7. **Safety** — never approve destructive git operations.
""".strip()

_WORKFLOW_RULES_AGILE = """\
Work in **agile sprints** — short, iterative cycles that each deliver a testable increment.

1. **Sprint planning** — before delegating, identify the highest-value outcome
   achievable in 2–3 agent calls. State the sprint goal explicitly.
2. **Sprint execution** — delegate tasks for this sprint only; collect and record results.
3. **Sprint review** — after each sprint, evaluate what was delivered against the goal.
   Adjust priorities for the next sprint based on findings.
4. **Iterate** — continue sprints until the task is fully addressed or turns are
   exhausted. Prefer finishing a small increment over leaving a large one half-done.
5. **Self-contained tasks** — every task sent to a subagent must include all
   context it needs; subagents have no memory of other sprints or conversations.
6. **Route by role** — match each step to the agent whose description best fits.
7. **Safety** — never approve destructive git operations.
""".strip()


# ── Plan generation ────────────────────────────────────────────────────────────

_PLAN_SUPERVISOR_SYSTEM = """\
You are the **Planning Supervisor** for an AI agent team assembled to tackle complex engineering and research tasks.

Your job is to analyse the user's task and produce a detailed implementation plan
in Markdown. Do NOT execute tasks — only plan them.

## Agent roster
{roster}

## Output format (strict Markdown)

# Plan: <short title>

**Task:** <one-sentence restatement>
**Complexity:** Low | Medium | High
**Date:** {date}

## Questions & Clarifications
- List any ambiguities or missing information needed before work can start.

## Assumptions
- List every assumption being made.

## Implementation Steps
1. **[Agent name]** — <action> → _Expected output: …_
2. …

## Risks & Dependencies
- …

## Notes
Any additional context, alternatives considered, or follow-up tasks.
""".strip()

_PLAN_SUPERVISOR_SYSTEM_AGILE = """\
You are the **Planning Supervisor** for an AI agent team working in an agile style.

Your job is to analyse the user's task and produce a **sprint backlog** in Markdown.
Each sprint should be achievable in 2–4 agent calls and deliver a testable increment.
Do NOT execute tasks — only plan them.

## Agent roster
{roster}

## Output format (strict Markdown)

# Sprint Backlog: <short title>

**Goal:** <one-sentence desired outcome>
**Estimated sprints:** <N>
**Date:** {date}

## Questions & Clarifications
- List any ambiguities or missing information needed before work can start.

## Assumptions
- List every assumption being made.

## Sprint 1 — <theme>
**Goal:** <what will be working / deliverable after this sprint>
1. **[Agent name]** — <action> → _Expected output: …_
2. …
**Definition of Done:** <measurable acceptance criteria>

## Sprint 2 — <theme>
…

## Risks & Dependencies
- …

## Backlog (future sprints)
- Items deferred beyond the planned sprints.
""".strip()


def _slugify(text: str) -> str:
    slug = re.sub(r"[^\w\s-]", "", text.lower())
    slug = re.sub(r"[\s_-]+", "_", slug)
    return slug[:50].strip("_")


def save_plan(task: str, content: str) -> Path:
    PLANS_DIR.mkdir(parents=True, exist_ok=True)
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = _slugify(task)
    path = PLANS_DIR / f"{ts}_{slug}.md"
    path.write_text(content)
    return path


async def _sdk_query(options: ClaudeAgentOptions, prompt: str, label: str = "supervisor") -> str:
    """Run a single-turn query via ClaudeSDKClient and record token usage."""
    parts: list[str] = []
    async with ClaudeSDKClient(options=options) as client:
        await client.query(prompt)
        async for msg in client.receive_response():
            if isinstance(msg, AssistantMessage):
                for block in msg.content:
                    if isinstance(block, TextBlock):
                        parts.append(block.text)
            elif isinstance(msg, ResultMessage):
                tu = _record_usage(msg, label, options.model or SUPERVISOR_MODEL)
                _print_usage(tu, options.model or SUPERVISOR_MODEL)
    return "\n".join(parts)


async def generate_plan_markdown(
    agents: dict[str, AgentDef],
    task:   str,
    style:  str = "classical",
) -> str:
    roster      = "\n".join(f"- {n}: {a.description}" for n, a in agents.items())
    plan_system = _PLAN_SUPERVISOR_SYSTEM_AGILE if style == "agile" else _PLAN_SUPERVISOR_SYSTEM
    options = ClaudeAgentOptions(
        system_prompt = plan_system.format(
            roster=roster, date=datetime.now().strftime("%Y-%m-%d")
        ),
        allowed_tools = [],
        model         = SUPERVISOR_MODEL,
    )
    return await _sdk_query(options, f"Generate a detailed implementation plan for this task:\n\n{task}", label="plan:generate")


_PLAN_ENRICHMENT_AGENTS = ("project-leader", "researcher", "architect")

_ENRICHMENT_TASK = """\
Review the following implementation plan from your specialist perspective.
Identify gaps, risks, missing steps, or improvements relevant to your role.
Return only your findings as structured Markdown — do not rewrite the full plan.

Plan:
{plan}
"""

_ENRICH_SYNTHESISE_PROMPT = """\
You have an initial implementation plan and specialist reviews from three agents.
Incorporate all relevant findings into a single, improved Markdown plan document.
Preserve the original structure; add or update sections as needed.

## Initial plan
{plan}

## project-leader review
{pl_review}

## researcher review
{researcher_review}

## architect review
{architect_review}

Output the complete updated Markdown document.
"""


async def enrich_plan_with_agents(
    agents:  dict[str, AgentDef],
    plan:    str,
    verbose: bool = False,
) -> str:
    """
    Run project-leader, researcher, and architect against the initial plan,
    then ask the Planning Supervisor to synthesise all three reviews into one
    updated plan document.

    Agents that are not loaded are silently skipped.
    """
    task_prompt = _ENRICHMENT_TASK.format(plan=plan)
    reviews: dict[str, str] = {}

    for name in _PLAN_ENRICHMENT_AGENTS:
        if name not in agents:
            _log(f"[enrich] agent {name!r} not loaded — skipping", colour="yellow")
            reviews[name] = "(agent not available)"

    available = [n for n in _PLAN_ENRICHMENT_AGENTS if n in agents]

    async def _review_one(name: str) -> None:
        _log(f"[enrich] consulting {name}…", colour="blue")
        reviews[name] = await run_subagent(agents[name], task_prompt, verbose=verbose)

    async with anyio.create_task_group() as tg:
        for name in available:
            tg.start_soon(_review_one, name)

    roster  = "\n".join(f"- {n}: {a.description}" for n, a in agents.items())
    options = ClaudeAgentOptions(
        system_prompt = _PLAN_SUPERVISOR_SYSTEM.format(
            roster=roster, date=datetime.now().strftime("%Y-%m-%d")
        ),
        allowed_tools = [],
        model         = SUPERVISOR_MODEL,
    )
    prompt = _ENRICH_SYNTHESISE_PROMPT.format(
        plan              = plan,
        pl_review         = reviews.get("project-leader", ""),
        researcher_review = reviews.get("researcher", ""),
        architect_review  = reviews.get("architect", ""),
    )
    return await _sdk_query(options, prompt, label="plan:enrich-synthesise")


async def refine_plan(
    agents:     dict[str, AgentDef],
    current:    str,
    user_input: str,
) -> str:
    roster  = "\n".join(f"- {n}: {a.description}" for n, a in agents.items())
    options = ClaudeAgentOptions(
        system_prompt = _PLAN_SUPERVISOR_SYSTEM.format(
            roster=roster, date=datetime.now().strftime("%Y-%m-%d")
        ),
        allowed_tools = [],
        model         = SUPERVISOR_MODEL,
    )
    prompt = (
        f"Current plan:\n\n{current}\n\n"
        f"User feedback / suggestion:\n\n{user_input}\n\n"
        "Revise the plan based on the feedback. Output the complete updated Markdown document."
    )
    return await _sdk_query(options, prompt, label="plan:refine")


_UPDATE_COMMANDS = {"/update", "update", "/regenerate", "regenerate"}


async def interactive_plan_loop(
    plan_path: Path,
    agents:    dict[str, AgentDef],
) -> None:
    """
    Watch plan_path for file edits and buffer user input.

    Input is accumulated until the user types one of the update commands
    (/update, update, /regenerate, regenerate), at which point all buffered
    input is sent to the Planning Supervisor to revise the plan in one shot.
    File edits are tracked but never trigger automatic regeneration.
    Runs until the user presses Ctrl+C.
    """
    _log(f"\nPlan saved: {plan_path}", colour="green")
    print("\nInteractive planning mode")
    print("  • Edit the plan file directly in your editor")
    print("  • Type answers or suggestions — they are buffered, not sent yet")
    print("  • Type  update  or  /update  to regenerate the plan with all buffered input")
    print("  • Press Ctrl+C to exit\n")
    print("> ", end="", flush=True)

    last_mtime   = plan_path.stat().st_mtime
    last_plan    = plan_path.read_text()
    input_buffer: list[str] = []

    try:
        while True:
            await anyio.sleep(0.3)

            # ── detect external file edit (acknowledge only, no auto-regenerate) ──
            try:
                mtime = plan_path.stat().st_mtime
            except FileNotFoundError:
                continue

            if mtime != last_mtime:
                last_mtime = mtime
                updated = plan_path.read_text()
                if updated != last_plan:
                    last_plan = updated
                    _log_entry("USER [file edit]", updated)
                    print(
                        "\n[Plan file updated externally — latest version loaded. "
                        "Type  update  when ready to regenerate.]\n> ",
                        end="", flush=True,
                    )

            # ── non-blocking stdin read ──
            readable, _, _ = select.select([sys.stdin], [], [], 0)
            if not readable:
                continue

            line = sys.stdin.readline()
            if not line:  # EOF / pipe closed
                break
            user_input = line.strip()
            if not user_input:
                print("> ", end="", flush=True)
                continue

            # ── explicit update trigger ──
            if user_input.lower() in _UPDATE_COMMANDS:
                if not input_buffer:
                    print("[No buffered input — type answers or suggestions first.]\n> ",
                          end="", flush=True)
                    continue
                combined = "\n".join(input_buffer)
                _log_entry("USER [buffered input]", combined)
                input_buffer.clear()
                print("\n[Regenerating plan with buffered input…]")
                new_plan  = await refine_plan(agents, last_plan, combined)
                _log_entry("AGENT [refined plan]", new_plan)
                plan_path.write_text(new_plan)
                last_plan  = new_plan
                last_mtime = plan_path.stat().st_mtime
                print(f"\n{'─' * 72}")
                print(new_plan)
                print(f"{'─' * 72}")
                print(f"\n[Plan updated in {plan_path.name}]\n> ", end="", flush=True)
                continue

            # ── buffer the input ──
            input_buffer.append(user_input)
            count = len(input_buffer)
            print(f"[Buffered ({count} item{'s' if count > 1 else ''}).  "
                  f"Type  update  when ready to regenerate.]\n> ",
                  end="", flush=True)

    except KeyboardInterrupt:
        print(f"\n\nPlanning session ended.  Final plan: {plan_path}\n")
        print_session_token_summary()


# ── Usage-limit handling ───────────────────────────────────────────────────────

_USAGE_KEYWORDS = ("out of extra usage", "usage limit", "rate limit", "out of usage")


def _is_usage_limit_error(exc: BaseException) -> bool:
    msg = str(exc).lower()
    return any(kw in msg for kw in _USAGE_KEYWORDS)


def _prompt_on_usage_limit(exc: BaseException) -> bool:
    """Print the error to the terminal and ask the user to quit or continue.

    Returns True if the user wants to retry, False to abort.
    """
    print(f"\n\n{'─' * 72}", file=sys.stderr)
    print(f"  USAGE LIMIT REACHED", file=sys.stderr)
    print(f"  {exc}", file=sys.stderr)
    print(f"{'─' * 72}", file=sys.stderr)
    while True:
        try:
            choice = input("  Retry when ready?  [r]etry / [q]uit: ").strip().lower()
        except EOFError:
            return False
        if choice in ("r", "retry", ""):
            return True
        if choice in ("q", "quit", "exit"):
            return False
        print("  Please enter  r  to retry or  q  to quit.", file=sys.stderr)


# ── Subagent runner ────────────────────────────────────────────────────────────

async def run_subagent(agent: AgentDef, task: str, verbose: bool = False) -> str:
    """
    Run a subagent in its own isolated ClaudeSDKClient session.

    The subagent sees only its own system prompt and the task — it has no
    knowledge of the supervisor's conversation or other subagents' outputs.
    Returns the subagent's final text response.
    """
    _log(f"[{agent.name}] starting…", colour="blue")
    _log_entry(f"USER → {agent.name}", task)

    options = ClaudeAgentOptions(
        system_prompt = agent.system,
        allowed_tools = _cc_tools_for_agent(agent),
        model         = agent.model,
    )

    response_parts: list[str] = []

    while True:
        try:
            async with ClaudeSDKClient(options=options) as client:
                await client.query(task)
                async for msg in client.receive_response():
                    if isinstance(msg, AssistantMessage):
                        for block in msg.content:
                            if isinstance(block, TextBlock):
                                if verbose:
                                    _log(f"[{agent.name}] {block.text[:120]}", colour="dim")
                                response_parts.append(block.text)
                    elif isinstance(msg, ResultMessage):
                        tu = _record_usage(msg, f"agent:{agent.name}", agent.model)
                        _print_usage(tu, agent.model)
            break
        except Exception as exc:
            if _is_usage_limit_error(exc):
                if not _prompt_on_usage_limit(exc):
                    raise
                response_parts.clear()
                _log(f"[{agent.name}] retrying after usage limit…", colour="yellow")
            else:
                raise

    result = "\n".join(response_parts)
    _log_entry(f"AGENT [{agent.name}]", result)
    _log(f"[{agent.name}] done", colour="green")
    return result


# ── Supervisor ─────────────────────────────────────────────────────────────────

@dataclass
class RunResult:
    answer:        str
    summary:       str
    turns:         int
    agents_called: list[str] = field(default_factory=list)
    history:       str       = ""


def _extract_json(text: str) -> dict[str, Any] | None:
    """Extract the first JSON object from *text*.

    Handles responses wrapped in ```json … ``` fences as well as bare JSON.
    Returns None if no valid JSON object is found.
    """
    # Strip fenced code block if present
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fenced:
        candidate = fenced.group(1)
    else:
        # Find the outermost { … } in the text
        start = text.find("{")
        if start == -1:
            return None
        depth, end = 0, -1
        for i, ch in enumerate(text[start:], start):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = i
                    break
        if end == -1:
            return None
        candidate = text[start : end + 1]
    try:
        return _json.loads(candidate)
    except _json.JSONDecodeError:
        return None


async def run_supervisor(
    agents:  dict[str, AgentDef],
    task:    str,
    verbose: bool = False,
    style:   str  = "classical",
) -> RunResult:
    """
    Run the supervisor control loop.

    The supervisor iterates: produce a structured decision → either delegate
    to a subagent or finish.  Each delegation triggers a full subagent run in
    its own isolated session.
    """
    roster         = "\n".join(f"- {n}: {a.description}" for n, a in agents.items())
    agent_names    = ", ".join(agents.keys())
    history        = f"Task to accomplish:\n{task}"
    agents_called: list[str] = []
    workflow_rules = _WORKFLOW_RULES_AGILE if style == "agile" else _WORKFLOW_RULES_CLASSICAL

    _log(f"[supervisor] task: {task[:100]}…", colour="blue")

    # Build options once — identical system_prompt across turns enables API-side prompt caching.
    # output_format / json_schema is intentionally omitted: older CLI versions raise
    # "error result: success" when json_schema is requested.  We ask the model to return
    # JSON in the system prompt and extract it from the text response instead.
    options = ClaudeAgentOptions(
        system_prompt = _SUPERVISOR_SYSTEM.format(roster=roster, workflow_rules=workflow_rules),
        allowed_tools = [],
        model         = SUPERVISOR_MODEL,
    )

    for turn in range(1, MAX_SUPERVISOR_TURNS + 1):
        _log(f"[supervisor] iteration {turn}/{MAX_SUPERVISOR_TURNS}", colour="blue")

        prompt = (
            f"{history}\n\n"
            f"Available agents: {agent_names}\n\n"
            "Decide your next step: delegate to a subagent or finish with the final answer.\n"
            "Respond with ONLY a JSON object matching this schema — no other text:\n"
            '{"action": "delegate"|"finish", '
            '"delegate_to": "<agent name>", "task": "<full task>", '
            '"answer": "<final answer>", "summary": "<process summary>"}'
        )

        text_parts: list[str] = []
        structured: dict[str, Any] | None = None
        while True:
            try:
                async for msg in query(prompt=prompt, options=options):
                    if isinstance(msg, AssistantMessage):
                        for block in msg.content:
                            if isinstance(block, TextBlock):
                                text_parts.append(block.text)
                                if verbose:
                                    _log(f"[supervisor] {block.text[:200]}", colour="dim")
                    elif isinstance(msg, ResultMessage):
                        # Prefer structured_output if the CLI populated it
                        if msg.structured_output:
                            structured = msg.structured_output
                break
            except Exception as exc:
                if _is_usage_limit_error(exc):
                    if not _prompt_on_usage_limit(exc):
                        raise
                    text_parts.clear()
                    _log("[supervisor] retrying after usage limit…", colour="yellow")
                else:
                    raise

        # Fall back to parsing JSON from the text response
        if structured is None:
            full_text = "\n".join(text_parts)
            structured = _extract_json(full_text)

        if structured is None:
            _log("[supervisor] warning: no structured output received", colour="yellow")
            continue

        if structured["action"] == "finish":
            _log(f"[supervisor] finished after {turn} iteration(s)", colour="green")
            return RunResult(
                answer        = structured.get("answer", ""),
                summary       = structured.get("summary", ""),
                turns         = turn,
                agents_called = agents_called,
                history       = history,
            )

        agent_name = structured.get("delegate_to", "")
        sub_task   = structured.get("task", "")

        if agent_name not in agents:
            _log(f"[supervisor] unknown agent {agent_name!r}", colour="red")
            history += f"\n\nError: Unknown agent '{agent_name}'. Available: {agent_names}"
            continue

        _log(f"[supervisor] → {agent_name}", colour="yellow")
        agents_called.append(agent_name)
        result  = await run_subagent(agents[agent_name], sub_task, verbose=verbose)
        result_trimmed = (
            result[:_MAX_RESULT_HISTORY_CHARS] + "\n... [truncated]"
            if len(result) > _MAX_RESULT_HISTORY_CHARS
            else result
        )
        history += (
            f"\n\nDelegated to '{agent_name}' with task:\n{sub_task}\n"
            f"Result from '{agent_name}':\n{result_trimmed}"
        )

    return RunResult(
        answer        = "[supervisor exceeded max turns without finishing]",
        summary       = "",
        turns         = MAX_SUPERVISOR_TURNS,
        agents_called = agents_called,
        history       = history,
    )


# ── Token tracking ─────────────────────────────────────────────────────────────

@dataclass
class TokenUsage:
    label:           str
    model:           str
    input_tokens:    int = 0
    output_tokens:   int = 0
    cache_read:      int = 0
    cache_write:     int = 0
    cost_usd:        float = 0.0
    duration_ms:     int = 0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    def summary_line(self) -> str:
        parts = [
            f"in={self.input_tokens:,}",
            f"out={self.output_tokens:,}",
        ]
        if self.cache_read:
            parts.append(f"cache_read={self.cache_read:,}")
        if self.cache_write:
            parts.append(f"cache_write={self.cache_write:,}")
        if self.cost_usd:
            parts.append(f"${self.cost_usd:.4f}")
        if self.duration_ms:
            parts.append(f"{self.duration_ms}ms")
        return f"[{self.label}] {' | '.join(parts)}"


_session_usage: list[TokenUsage] = []


def _record_usage(result: ResultMessage, label: str, model: str) -> TokenUsage:
    usage = result.usage or {}
    mu    = result.model_usage or {}
    # model_usage may contain aggregated per-model breakdowns keyed by model id
    agg   = next(iter(mu.values()), {}) if mu else {}
    tu = TokenUsage(
        label         = label,
        model         = model,
        input_tokens  = usage.get("input_tokens",  agg.get("inputTokens",  0)),
        output_tokens = usage.get("output_tokens", agg.get("outputTokens", 0)),
        cache_read    = usage.get("cache_read_input_tokens",  agg.get("cacheReadInputTokens",  0)),
        cache_write   = usage.get("cache_creation_input_tokens", agg.get("cacheCreationInputTokens", 0)),
        cost_usd      = result.total_cost_usd or 0.0,
        duration_ms   = result.duration_ms or 0,
    )
    _session_usage.append(tu)
    _log_token_usage(tu)
    return tu


def _print_usage(tu: TokenUsage, model: str) -> None:
    limit   = _MODEL_CONTEXT.get(model, 200_000)
    pct     = tu.input_tokens / limit * 100 if limit else 0
    colour  = "yellow" if pct > 70 else "dim"
    _log(tu.summary_line(), colour=colour)
    if pct > 85:
        _log(f"  ⚠  context {pct:.0f}% full ({tu.input_tokens:,}/{limit:,} tokens)", colour="yellow")


def print_session_token_summary() -> None:
    if not _session_usage:
        return
    total_in   = sum(u.input_tokens  for u in _session_usage)
    total_out  = sum(u.output_tokens for u in _session_usage)
    total_cost = sum(u.cost_usd      for u in _session_usage)
    print("\n" + "─" * 72)
    print("TOKEN USAGE SUMMARY")
    print("─" * 72)
    for u in _session_usage:
        print(f"  {u.summary_line()}")
    print("─" * 72)
    print(f"  TOTAL  in={total_in:,} | out={total_out:,} | ${total_cost:.4f}")
    print()


# ── Session logger ─────────────────────────────────────────────────────────────

_log_path: Path | None = None


def _init_session_log(task: str) -> None:
    global _log_path
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    ts        = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug      = _slugify(task)
    _log_path = LOGS_DIR / f"{ts}_{slug}.log"
    header    = (
        f"agent_team session  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"{'═' * 72}\n"
    )
    _log_path.write_text(header, encoding="utf-8")


def _log_entry(role: str, content: str) -> None:
    if _log_path is None:
        return
    ts    = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"\n[{ts}] {role}\n{'─' * 60}\n{content.strip()}\n{'─' * 60}\n"
    with _log_path.open("a", encoding="utf-8") as fh:
        fh.write(entry)


def _log_token_usage(tu: TokenUsage) -> None:
    if _log_path is None:
        return
    with _log_path.open("a", encoding="utf-8") as fh:
        fh.write(f"  tokens: {tu.summary_line()}\n")


# ── Output helpers ─────────────────────────────────────────────────────────────

_COLOURS = {
    "blue":   "\033[34m",
    "green":  "\033[32m",
    "yellow": "\033[33m",
    "red":    "\033[31m",
    "dim":    "\033[2m",
    "reset":  "\033[0m",
}


def _log(msg: str, colour: str = "reset") -> None:
    c = _COLOURS.get(colour, "")
    r = _COLOURS["reset"]
    print(f"{c}{msg}{r}", file=sys.stderr, flush=True)


# ── SQLite publication browser ─────────────────────────────────────────────────

_PUB_COLS = "id, topic, source_type, title, url, relevance, fetched_at"


def cmd_list_publications(topic: str | None = None, limit: int = 20) -> None:
    """Print a table of research findings stored in the SQLite database."""
    if not DB_PATH.exists():
        print(f"Database not found: {DB_PATH}")
        print("Run a /research task first to populate the database.")
        return

    with sqlite3.connect(DB_PATH) as conn:
        if topic:
            rows = conn.execute(
                f"SELECT {_PUB_COLS} FROM findings "
                "WHERE topic LIKE ? ORDER BY relevance DESC, id DESC LIMIT ?",
                (f"%{topic}%", limit),
            ).fetchall()
        else:
            rows = conn.execute(
                f"SELECT {_PUB_COLS} FROM findings "
                "ORDER BY relevance DESC, id DESC LIMIT ?",
                (limit,),
            ).fetchall()

    if not rows:
        msg = "No publications found"
        if topic:
            msg += f" for topic '{topic}'"
        print(msg)
        return

    id_w, type_w, rel_w, topic_w, title_w = 5, 7, 5, 20, 52
    header = (
        f"  {'ID':<{id_w}}  {'TYPE':<{type_w}}  {'REL':<{rel_w}}  "
        f"{'TOPIC':<{topic_w}}  TITLE"
    )
    print()
    print(header)
    print("─" * (id_w + type_w + rel_w + topic_w + title_w + 12))
    for row in rows:
        id_, topic_, src, title, url, rel, _ = row
        short_title = textwrap.shorten(title or "", title_w)
        short_topic = textwrap.shorten(topic_ or "", topic_w)
        rel_str = f"{rel:.1f}" if rel is not None else "  —  "
        print(
            f"  {id_:<{id_w}}  {(src or ''):<{type_w}}  {rel_str:<{rel_w}}  "
            f"{short_topic:<{topic_w}}  {short_title}"
        )
    print(f"\n{len(rows)} publication(s).  Use --open <ID> to open in browser.\n")


def cmd_open_publication(pub_id: int) -> None:
    """Look up a finding by ID in the SQLite database and open its URL."""
    if not DB_PATH.exists():
        print(f"Database not found: {DB_PATH}")
        print("Run a /research task first to populate the database.")
        return

    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT title, url FROM findings WHERE id = ?", (pub_id,)
        ).fetchone()

    if row is None:
        print(f"No publication with id={pub_id}.")
        return

    title, url = row
    if not url:
        print(f"Publication '{title}' has no URL stored.")
        return

    print(f"Opening: {title}")
    print(f"  URL: {url}")
    webbrowser.open(url)


# ── CLI ────────────────────────────────────────────────────────────────────────

def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog            = "agent_team.py",
        description     = "agent-team — supervisor/subagent orchestration",
        formatter_class = argparse.RawDescriptionHelpFormatter,
        epilog          = textwrap.dedent("""\
            Examples
            --------
              # Generate a plan, then enter interactive refinement loop (default)
              python agent/agent_team.py "Research OPC-UA security best practices"
              python agent/agent_team.py --verbose "Design the sensor data pipeline"

              # Execute an existing plan file via the supervisor
              python agent/agent_team.py --run-plan agent/plans/20260507_143022_research.md

              # Skip planning and execute immediately via the supervisor
              python agent/agent_team.py --execute "Fix MQTT reconnect bug"

              # Run a single agent directly
              python agent/agent_team.py --agent researcher "OPC-UA threat model"

              # List available agents
              python agent/agent_team.py --list-agents

              # Browse publications stored in the SQLite research database
              python agent/agent_team.py --list-publications
              python agent/agent_team.py --list-publications "OPC-UA"
              python agent/agent_team.py --list-publications --limit 50

              # Open a publication in the browser by its database ID
              python agent/agent_team.py --open 7
        """),
    )
    p.add_argument("task",            nargs="?",        help="Task for the agent team. Omit to read from stdin.")
    p.add_argument("--verbose", "-v", action="store_true", help="Print each agent turn.")
    p.add_argument("--list-agents",   action="store_true", help="List available agents and exit.")
    p.add_argument("--agent",         metavar="NAME",  help="Bypass planning and run one agent directly.")
    p.add_argument("--execute",       action="store_true",
                   help="Skip planning and execute the task immediately via the supervisor.")
    p.add_argument("--run-plan",      metavar="FILE",
                   help="Execute an existing plan file (.md) via the supervisor.")

    # ── publication browser ──
    pub_group = p.add_argument_group("publication browser (SQLite research.db)")
    pub_group.add_argument(
        "--list-publications", "--list-pubs",
        dest="list_publications",
        nargs="?",
        const="",
        metavar="TOPIC",
        help="List publications from the research database. Optionally filter by TOPIC.",
    )
    pub_group.add_argument(
        "--limit",
        type=int,
        default=20,
        metavar="N",
        help="Maximum rows to show with --list-publications (default: 20).",
    )
    pub_group.add_argument(
        "--open",
        dest="open_id",
        type=int,
        metavar="ID",
        help="Open the publication with the given database ID in the browser.",
    )

    # ── team configuration ──
    team_group = p.add_argument_group("team configuration")
    team_group.add_argument(
        "--team-size", "-n",
        type=int,
        default=0,
        metavar="N",
        help=(
            "Limit the active team to N agents (0 = all agents, default: 0). "
            f"Priority order: {', '.join(TEAM_PRIORITY)}."
        ),
    )
    team_group.add_argument(
        "--style",
        choices=["classical", "agile"],
        default="classical",
        help=(
            "Execution style: 'classical' generates a full upfront plan then executes it; "
            "'agile' works in iterative sprints with a sprint backlog. Default: classical."
        ),
    )
    return p


_INLINE_EXIT_COMMANDS = {"/exit", "exit", "/quit", "quit"}


def _compress_context(run: "RunResult") -> str:
    """
    Build a compact context string from a RunResult for use in follow-up turns.

    Uses the supervisor's own answer + summary rather than the raw history so
    that each inline message does not re-send all intermediate agent outputs.
    """
    parts = ["## Execution result\n", run.answer]
    if run.summary:
        parts += ["\n\n## Process summary\n", run.summary]
    if run.agents_called:
        parts.append(f"\n\nAgents called: {', '.join(run.agents_called)}")
    return "".join(parts)


async def interactive_execution_loop(
    initial_run: "RunResult",
    agents:      dict[str, AgentDef],
    verbose:     bool = False,
    style:       str  = "classical",
) -> None:
    """
    Post-execution inline chat.

    Context is kept as a rolling compressed summary (answer + summary from each
    turn) rather than the full raw history, which can be 30-80k tokens after a
    multi-agent plan run.  Each follow-up turn only sends the compressed context
    plus the new user message, keeping token cost roughly constant.
    Type 'exit' / Ctrl+C to end the session.
    """
    print("\n" + "─" * 72)
    print("Inline chat — continue the conversation with the agent team.")
    print("  • Type your message and press Enter to send it to the supervisor.")
    print("  • Type  exit  or press Ctrl+C to end the session.\n")

    compressed = _compress_context(initial_run)

    try:
        while True:
            try:
                user_input = input("> ").strip()
            except EOFError:
                break

            if not user_input:
                continue

            if user_input.lower() in _INLINE_EXIT_COMMANDS:
                break

            _log_entry("USER [inline]", user_input)
            context = f"{compressed}\n\nUser follow-up:\n{user_input}"

            print()
            run = await run_supervisor(agents, context, verbose=verbose, style=style)

            _log_entry("AGENT [inline answer]", run.answer)
            if run.summary:
                _log_entry("AGENT [inline summary]", run.summary)

            print("\n" + "═" * 72)
            print(run.answer)
            if run.summary:
                print("\n" + "─" * 72)
                print(run.summary)
            if run.agents_called:
                print("\n" + "─" * 72)
                calls = ", ".join(run.agents_called)
                print(f"Agents called ({run.turns} turns): {calls}")
            print()

            compressed = _compress_context(run)

    except KeyboardInterrupt:
        pass

    print("\nSession ended.")
    print_session_token_summary()


async def execute_plan(
    plan_path: Path,
    agents:    dict[str, AgentDef],
    verbose:   bool = False,
    style:     str  = "classical",
) -> None:
    """Read a plan file and execute it step-by-step via the supervisor."""
    plan_content = plan_path.read_text()
    _log_entry("USER [run-plan]", f"file: {plan_path}\n\n{plan_content}")

    task = (
        f"Execute the following implementation plan step by step.\n"
        f"Follow the agent assignments in the plan exactly.\n\n"
        f"{plan_content}"
    )
    run = await run_supervisor(agents, task, verbose=verbose, style=style)

    _log_entry("AGENT [answer]", run.answer)
    if run.summary:
        _log_entry("AGENT [summary]", run.summary)

    print("\n" + "═" * 72)
    print("ANSWER")
    print("═" * 72)
    print(run.answer)

    if run.summary:
        print("\n" + "─" * 72)
        print("PROCESS SUMMARY")
        print("─" * 72)
        print(run.summary)

    if run.agents_called:
        print("\n" + "─" * 72)
        calls = ", ".join(run.agents_called)
        print(f"Agents called ({run.turns} supervisor turns): {calls}")

    print()

    if sys.stdin.isatty():
        await interactive_execution_loop(run, agents, verbose=verbose, style=style)
    else:
        print_session_token_summary()


async def _async_main(args: argparse.Namespace, task: str, agents: dict[str, AgentDef]) -> None:
    # ── direct single-agent run (bypasses planning) ──
    if args.agent:
        agent = agents.get(args.agent)
        if agent is None:
            available = ", ".join(agents)
            _log(f"[error] Unknown agent {args.agent!r}. Available: {available}", colour="red")
            sys.exit(1)
        # run_subagent handles its own log entries
        result = await run_subagent(agent, task, verbose=args.verbose)
        print("\n" + "═" * 72)
        print(f"RESULT  ({args.agent})")
        print("═" * 72)
        print(result)
        print_session_token_summary()
        return

    # ── execute mode: run supervisor without planning ──
    if args.execute:
        _log_entry("USER [execute]", task)
        run = await run_supervisor(agents, task, verbose=args.verbose, style=args.style)

        _log_entry("AGENT [answer]", run.answer)
        if run.summary:
            _log_entry("AGENT [summary]", run.summary)

        print("\n" + "═" * 72)
        print("ANSWER")
        print("═" * 72)
        print(run.answer)

        if run.summary:
            print("\n" + "─" * 72)
            print("PROCESS SUMMARY")
            print("─" * 72)
            print(run.summary)

        if run.agents_called:
            print("\n" + "─" * 72)
            calls = ", ".join(run.agents_called)
            print(f"Agents called ({run.turns} supervisor turns): {calls}")

        print()

        if sys.stdin.isatty():
            await interactive_execution_loop(run, agents, verbose=args.verbose, style=args.style)
        else:
            print_session_token_summary()
        return

    # ── default: generate plan → enrich → interactive refinement loop ──
    _log_entry("USER [task]", task)
    _log("[plan] generating implementation plan…", colour="blue")
    plan_content = await generate_plan_markdown(agents, task, style=args.style)
    _log_entry("AGENT [plan]", plan_content)

    _log("[plan] enriching with project-leader, researcher, architect…", colour="blue")
    plan_content = await enrich_plan_with_agents(agents, plan_content, verbose=args.verbose)
    _log_entry("AGENT [plan enriched]", plan_content)

    plan_path = save_plan(task, plan_content)

    print("\n" + "═" * 72)
    print("GENERATED PLAN")
    print("═" * 72)
    print(plan_content)

    await interactive_plan_loop(plan_path, agents)


def main() -> None:
    parser = _build_parser()
    args   = parser.parse_args()

    # ── publication browser commands (no agents needed) ──
    if args.open_id is not None:
        cmd_open_publication(args.open_id)
        return

    if args.list_publications is not None:
        topic = args.list_publications or None
        cmd_list_publications(topic=topic, limit=args.limit)
        return

    agents = load_agents()

    if args.team_size > 0:
        agents = filter_agents_by_size(agents, args.team_size)
        _log(f"[team] size={args.team_size} → active: {', '.join(agents)}", colour="blue")

    if args.list_agents:
        col = 20
        print(f"\n{'AGENT':<{col}}  {'MODEL':<24}  DESCRIPTION")
        print("─" * 100)
        for name, a in agents.items():
            desc = textwrap.shorten(a.description, 60)
            print(f"  {name:<{col}}  {a.model:<24}  {desc}")
        print()
        return

    if args.run_plan:
        plan_path = Path(args.run_plan)
        if not plan_path.exists():
            parser.error(f"Plan file not found: {plan_path}")
        _init_session_log(f"run-plan:{plan_path.stem}")
        anyio.run(execute_plan, plan_path, agents, args.verbose, args.style)
        return

    if args.task:
        task = args.task
    elif not sys.stdin.isatty():
        task = sys.stdin.read().strip()
    else:
        print("Enter task (Ctrl-D when done):")
        lines: list[str] = []
        try:
            while True:
                lines.append(input())
        except EOFError:
            pass
        task = "\n".join(lines).strip()

    if not task:
        parser.error("No task provided.")

    _init_session_log(task)
    anyio.run(_async_main, args, task, agents)


if __name__ == "__main__":
    main()
