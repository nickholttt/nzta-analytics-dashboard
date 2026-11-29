# Playbook: start and end a session

Two agents (Claude Code, Gemini) work in this repo and can't see each other's sessions. This is the
shared protocol from `~/.claude/CLAUDE.md` / `~/.gemini/GEMINI.md`, applied to this repo.

## Start

```bash
git branch --show-current
git status --short
git log --oneline -10
```

1. Read `AGENTS.md`, then `docs/STATE.md` and `docs/CHECKPOINT.md`, then the work order
   (`docs/brief/WORK_ORDER.md`) and `CLAUDE.md` (the project brief; it applies to every agent
   despite the name). Read only what the next step touches, not whole docs (`CLAUDE.md`, How the
   work is done, rule 7). Of the decisions read an index (`docs/DECISIONS.md` by number,
   `docs/DECISIONS_BY_TOPIC.md` by topic); open a record, `docs/decisions/D-NNN.md`, only when
   the work touches it.
2. Uncommitted changes you didn't make belong to someone else. Leave them alone: no staging,
   stashing, reverting or reformatting.
3. Files under STATE.md "In progress" that belong to the other agent are read-only for you.
4. Read AGENTS.md hard rule 2 before editing anything under `pipeline/`, `.github/`, `config/` or
   `data/`: the freeze is lifted, and those paths still reach `main` only through a pull request.

## Work

- Branch: `claude/<topic>` or `gemini/<topic>`, created from the branch the work belongs on
  (ask the user if you're unsure).
- Commit subject: `claude: <subject>` or `gemini: <subject>`. After the prefix, follow the repo's
  style: an area label and a plain sentence, e.g. `Events: add the Reserve Bank tightening cycle that
  began in July 2026`.
- Stage explicit paths (`git add <path> ...`), never `git add -A`, because other people's work may
  be in the tree.
- A decision record is written (a file in `docs/decisions/`, and its line in both indexes; the
  steps head `docs/DECISIONS.md`) only when an invariant, the data contract, a
  published figure or privacy changes, or when the user needs to see the choice. Anything else is
  one line in the pull request description (`CLAUDE.md`, How the work is done, rule 1).
- Docs contradict code → stop and ask the user; record it under Blocked.

## End (non-negotiable)

Once, at the end of the session and not after each pull request, update `docs/STATE.md` (under
100 lines) and `docs/CHECKPOINT.md` (under 80: where we left off, open pull requests, the queue,
what is parked, questions for the user, the prompt for the next session). In `docs/STATE.md`:

- **Done**: what landed, with commit hashes.
- **In progress**: what is unfinished, **with every file touched**, and who owns it.
- **Next up**: in the user's order.
- **Blocked**: what is waiting on the user or on a date, and any contradiction found.
- The `Last updated by <agent> on YYYY-MM-DD` line.

Commit STATE.md even if nothing else was committed.

## Real example

The commit `chore: establish shared agent context` on branch `claude/shared-agent-context`
(2026-09-13) created this file and the first `docs/STATE.md`. It listed the uncommitted design work
on `ui/explore` as In progress, because that work was in the tree and not yet reviewed.
