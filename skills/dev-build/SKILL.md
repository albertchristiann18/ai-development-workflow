---
name: dev-build
description: Build one /dev ticket end to end in a single session — delegate to the implementer agent (test-first), run the dev-review gate, loop fixes, run the repo's full gate, then commit — directly or through a branch + PR, as the repo's rules decide. Invoked by /dev at the build stage and on the small path.
---

# Dev Build (one ticket = one repo)

Work one ticket through implement → review → commit (→ PR, if the repo's rules say so). You are the orchestrator in the
main session; you do NOT write code yourself — you delegate to `implementer`, also when the
main session runs on Sonnet.

**Input**, one of:

- **Big path**: `<slug> <ticket title>` — the ticket in `<information>/development_planning/<slug>/tickets.md`,
  already `Status: claimed` by /dev.
- **Small path**: the outcome /dev agreed with the user, passed inline as the ticket. No
  `tickets.md`; skip every step that reads or writes it.

**One ticket targets exactly one repo.** In a workspace of nested repos, the ticket's `**Repo:**`
line names which; that sub-repo is the *target repo* below. Otherwise the target repo is the repo
itself. Never touch two repos in one invocation.

Resolve `<information>` and the planning scope using `~/.claude/rules/knowledge-map.md` before discovering or writing planning files.

## 1. Prepare

- Read the ticket. Note its `**Repo:**` value if the workspace has nested repos; missing → stop
  and ask which repo it targets.
- Check blockers: any `Blocked by:` ticket not `done` → stop and tell the user (a `review` ticket
  isn't done until its PR is merged). Exception: a ticket with `**Stacked on:** PR #<n>
  (\`<branch>\`)` may have that one blocker in `review` — **stacked**: below, `<base>` is that
  branch (cut from `origin/<branch>`, `gh pr create --base <branch>`, body starts
  `Stacked on #<n>`). Ticket not found → stop.
- Read `<information>/development_planning/<slug>/spec.md` — especially any **contract** (endpoint +
  request/response shape) the implementer must honour verbatim, and its Testing Decisions (the
  agreed seams).
- Read the target repo's domain doc (`CONTEXT.md`, or via `CONTEXT-MAP.md`) plus any ADRs the
  ticket touches. Read ONLY the target repo's context.
- Read the target repo's `CLAUDE.md` / `.claude/rules/` for its test, type-check, lint, and commit
  rules — and its **integration mode**:
  - **PR** — the rules say work lands through a branch + pull request (they name the branch
    prefixes, base branch, and what may or may not be committed outside the target repo).
  - **Direct** — the rules say nothing about branches/PRs: commit on the current branch.
- PR mode: cut the ticket branch from a freshly fetched base, named per the repo's rules:
  `git -C <target repo> fetch origin` then
  `git -C <target repo> checkout -b <prefix>/<ticket-slug> origin/<base>`.
- Record the **fixed point**: `git -C <target repo> rev-parse HEAD`.

## 2. Implement

Before calling, plan in this session:

- **Assumptions**: list any the ticket and spec don't settle. Unsettled one → ask the user; don't
  bake a guess into the brief. Ticket reads more than one way → present the readings; don't pick
  one silently.
- **Simpler path**: if a simpler approach meets the acceptance criteria, say so and let the user
  pick. Never swap it in silently.
- **Plan**: short numbered steps, each with its verify check (test name or command).
- **UI work** (the ticket changes what users see on screen): the design direction must be settled
  before the brief goes out. Take it from the spec's Design direction, else from
  `<information>/design_systems/<repo>.md`. Neither covers it → propose one using
  `~/.claude/skills/interface-design/SKILL.md` and ask the user.

Call the `implementer` agent. Subagents don't share your context, so the brief MUST contain
everything it needs:

- the full ticket text and its acceptance criteria,
- the plan, with each step's verify check,
- the relevant `CONTEXT.md` glossary entries,
- the **contract** from the spec, verbatim,
- the agreed seams (spec Testing Decisions),
- referenced ADR contents,
- the target repo's test / type-check / lint commands,
- "Work test-first: read and follow `~/.claude/skills/dev-tdd/SKILL.md`. Don't commit."
- UI work only: the settled design direction, the design-system file's path if there is one, and
  "Read and follow `~/.claude/skills/interface-design/SKILL.md`. The direction is settled: don't
  ask about it or offer to save patterns. Report reusable patterns in your final report."

Build the brief from the files, not from this session's chat — stale or abandoned details from
the conversation must not leak in.

Wait for its result. Spot-check non-trivial claims — executor self-reports have been wrong
before; never proceed to review on an unverified VALIDATION.

**Bug fix**: prove the new test catches the bug. `explorer` must have seen it fail without the fix
and pass with it. Not seen failing yet → `implementer` undoes only the fix by editing the file
(never through git: the work is uncommitted), `explorer` runs the test, `implementer` restores the
fix, `explorer` runs it again.

## 3. Review

Invoke the `dev-review` skill yourself via the Skill tool — the user does NOT type it. Pass:

- **fixed point** = the SHA recorded in step 1 (the work is uncommitted; review the working tree).
- **spec** = the ticket text plus `spec.md` (small path: the inline outcome).
- **standards source** = the target repo's documented standards (plus the smell baseline the
  skill always carries).

The ticket is single-repo, so the diff is single-repo by construction. Wait for all three axes.

## 4. Fix loop

If any axis reports a **hard** finding (a documented-standard breach, Speculative Generality, a
missing/incorrect spec requirement, scope creep, a hard UI finding, or a confirmed
critical/high/medium security finding), first check each one against the code (the quoted lines;
anything wider through `explorer`):

- Right → it goes in the brief.
- Wrong → drop it, and record the finding and the reason next to the report. Never drop a
  security finding without the user's agreement.
- Unclear, or it conflicts with the spec or an earlier user decision → ask the user.

Then call `implementer` again with the confirmed findings as the brief, and re-run
`dev-review`. Wait for all three axes, then send every confirmed finding of the round, plus answers to
the implementer's open questions, in **one** brief; never one message per finding, and don't
message the implementer while it runs. **Maximum 2 fix loops.** If hard findings remain after 2 loops, stop, present
all three reports, and ask the user how to proceed.

## 5. Finish

Only when the review is clean (no hard finding left, apart from ones dropped with a reason), and
every **Could not judge** item is settled through `explorer` or listed for the user in step 5:

1. Have `explorer` (Haiku) run the target repo's full gate (from its `CLAUDE.md` / rules), with
   the tool's directory flag — never `cd` in. Use the same command and scope as CI. It passed only
   when the finished command's own exit code says so: a report that hedges or says work is still
   running → run that step again. Never commit on red. Red → find the root cause with
   `~/.claude/skills/diagnosing-bugs/SKILL.md`, then send `implementer` the cause and the output.
   **Maximum 2 gate fixes**; still red → stop, show the output and what was tried, and ask the user.
   A gate fix that changed code → re-run `dev-review` (§3–4), then the gate, before committing.
2. Commit inside the target repo, message naming the ticket title, following the repo's commit
   rules and the global commit-message rules.
3. Integrate, per the mode from step 1:
   - **PR**: `git -C <target repo> push -u origin <branch>`, then `gh pr create` against the
     base, body = the three `dev-review` reports. Never merge it. Big path: set the ticket
     `Status: review` and add `**PR:** <url>` in `tickets.md`.
   - **Direct**: big path: set the ticket `Status: done` in `tickets.md`.
4. `tickets.md` lives in the vault planning directory. Update it there; any Git history for it belongs to the vault. Do other
   post-commit steps (gitlink bump, product tracker) **only if the repo's rules ask for them**.
5. Present: the three `dev-review` reports, dropped findings with reasons, anything the reviewers
   could not judge, files changed, commit SHA(s), PR URL (PR mode).
   PR mode: the user reviews and merges.
   UI work: say whether the screens were checked visually and how; if not, ask the user to look.
   Offer to save reported patterns to `<information>/design_systems/<repo>.md`.

Never skip the review step. Never commit on red tests. Never merge a PR. Never commit to the base
branch in PR mode. Never batch multiple tickets, and never edit two repos, in one invocation.
