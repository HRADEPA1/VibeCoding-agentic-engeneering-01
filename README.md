# agent-team

A reusable AI agent team template built on the **Claude Agent SDK**. A supervisor orchestrates specialised subagents (researcher, architect, programmer, tester, and more) to plan, execute, and iterate on complex engineering tasks — all from the command line.

## Structure

```
agent/          Supervisor + subagent runner, plans, ADRs, session logs
.claude/        Agent definitions, slash commands, skills, MCP settings
data/           SQLite research database (generated at runtime)
```

## Getting started

See [agent/README.md](agent/README.md) for full documentation, CLI reference, and instructions for adapting this template to a new project.
