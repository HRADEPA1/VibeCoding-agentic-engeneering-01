---
name: github-workflow
description: Manage the Git/GitHub workflow — create typed branches, open pull requests, list open PRs, merge, and check status. Usage: /github-workflow branch <type>/<name> | pr | status | merge <pr#> | list
---

You help manage the Git/GitHub workflow for this project. All development work happens on typed branches; `main` is always deployable.

## Branch naming convention

```
feature/<kebab-case>    # new functionality
fix/<kebab-case>        # bug fix (always branches from main)
research/<kebab-case>   # spike, proof-of-concept, or research output
experiment/<kebab-case> # hypothesis test (may be discarded)
docs/<kebab-case>       # documentation only
refactor/<kebab-case>   # code quality, no behaviour change
release/<version>       # release preparation (e.g. release/1.2.0)
```

Agents that own each type:
- `research/*` → researcher agent
- `feature/*`, `fix/*`, `refactor/*` → programmer agent
- `experiment/*` → researcher or programmer agent
- `docs/*`, `feature/planning-*` → project-leader or documenter agents
- `release/*` → project-leader + programmer agents together

---

## Commands

Parse the argument after `/github-workflow` and execute the matching action.

---

### `branch <type>/<name>`

Create and switch to a new branch from the latest `main`:

```bash
git checkout main
git pull origin main
git checkout -b <type>/<name>
```

If the user did not include a type prefix, ask which type applies before creating.
Reject branch names with spaces or uppercase letters; suggest the kebab-case equivalent.

---

### `pr`

Open a pull request for the current branch into `main`.

1. `git status` — warn if there are uncommitted changes.
2. `git log main..HEAD --oneline` — summarise commits.
3. `git push -u origin HEAD`
4. Create the PR with `gh pr create`:

```
## Summary
<!-- What changed and why, linked to hypothesis or ADR if applicable -->

## Evidence / ADR
<!-- Link to documentation/adr/ or documentation/evidence/ if relevant -->

## Test plan
- [ ] pytest suite passes (tester agent report attached)
- [ ] Docker stack starts cleanly after changes
- [ ] No secrets committed (checked with grep -r "password\|secret\|token" --include="*.py")
- [ ] Type hints present on all new Python functions
- [ ] Config-driven (no hardcoded values)

## Agent checklist
- [ ] Programmer agent: all tester FAIL items resolved
- [ ] Tester agent: REPORT_READY_FOR_PROGRAMMER appended
- [ ] Architect agent: ADR created (if architecture changed)

🤖 Generated with Claude Code / agent-team
```

5. Print the PR URL.

---

### `status`

Show the current state of the branch and open PRs:

```bash
git branch --show-current
git log main..HEAD --oneline
git status --short
gh pr list --state open
```

---

### `merge <pr-number>`

Merge a PR after review is approved:

```bash
gh pr merge <pr-number> --squash --delete-branch
git checkout main
git pull origin main
```

Only squash-merge to keep `main` history linear. Never force-merge without review approval.

---

### `list`

List all open PRs with their labels:

```bash
gh pr list --state open
```

---

### `revert <commits>`

Safely revert recent changes using the project revert script:

```bash
bash tools/git-revert.sh
```

The script is interactive — it will show options and ask for confirmation before any destructive operation.

---

If the user's argument does not match any command above, show the available commands and ask what they need.
