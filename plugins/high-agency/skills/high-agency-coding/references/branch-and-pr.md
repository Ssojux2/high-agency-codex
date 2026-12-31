# Feature branch and pull request

## Outcome

Feature work leaves the repository with:

- a branch of its own off the default branch, named `<type>/<slug>` (`feat/…`, `fix/…`, `refactor/…`);
- a history a reviewer can follow: one Conventional Commits commit per verified unit, containing only that unit's files;
- an open pull request against the default branch that says why, what changed, how it was verified, and what is still open. It is a draft while any criterion is unverified.

How you get there with git and the hosting CLI is your call. If the repository's own instructions (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `CONTRIBUTING`) prescribe a different flow, theirs wins.

## When it applies

By default, whenever a task adds or changes behavior in a git repository. A bug fix or refactor follows it when the user asks for a branch or PR, or the repository requires one.

Skip it, and say so in one line, when the user says not to branch, commit, push, or open a PR, names another branch, or the work is a prototype, an investigation, or outside a git repository. If the user already created a branch for this work, stay on it.

## Limits

- The main thread owns every git step. A delegate edits files and returns a unit report; it never switches branches, commits, pushes, or opens a PR.
- Changes that were in the tree before the task are not yours. Do not stash, reset, or discard them, and never stage them in this task's commits; name them in the final report.
- Stage by path. Never `git add -A` or `git add .`.
- Never commit secrets, credentials, `.env` files, build output, or large binaries.
- Never pass `--no-verify`. A failing pre-commit hook is a failed check.
- Never push to the default branch, and never force-push a branch someone else may hold.
- Do not merge, enable auto-merge, request reviewers, or add labels unless the user asked.

## What the guard needs

- Create the branch before `verification_state.py --activate`, so the verification baseline starts on the new branch. Creating a branch does not move `HEAD`, so it never invalidates evidence.
- Commits made during the task stay inside the Impact baseline: the hooks compare the activation commit with the working tree, so committed changes still count toward drift.
- Open the PR only after the finish conditions in `high-agency-coding` hold.

## When push or the PR cannot happen

No remote, no authenticated CLI, a blocked network, or a permission error is a stop, not a puzzle. Leave the branch and commits in place and report the exact command the user can run.

## Pull request body

```markdown
## Why
<the user's goal in one or two sentences>

## What changed
<one line per unit, from the unit reports>

## Verification
<each unit's Check: line with its observed result>

## Open
<unresolved items, or none>
```

## Final report

Name the branch, the commit count, and the PR URL, or the reason no PR was opened and the command that opens it.
