# Global working preferences

`<ai-skills:token>` = `<ai-skills>` (this setup repo; rules, skills and references use this token).

## Preferences

The user's reporting, commit-message and hand-over preferences are in `<ai-skills>/rules/user-preferences.md`; @@PREFS_LOAD@@

## Shared rules

@@SHARED_RULES@@

## Notes and repositories

For notes, planning and Graphify, resolve `<information>` for the active checkout using `<ai-skills>/rules/knowledge-map.md`.

Apply the repository's guidance as well. When working in a repository, consult @@REPO_FILES@@ Follow path-scoped rules only for their matching files.

## Sessions and skills

To start fresh (new session), @@NEW_SESSION@@. Write user-facing skill invocations and continuation commands as @@SKILL_SYNTAX@@, even when a shared skill shows another syntax.

## Delegate by role

- Keep planning, design, decisions and review of results in the main thread.
@@ROLES@@

### Subagent cost

Every subagent round-trip re-reads the whole context, so keep them few.
- @@SPAWN_BRIEF@@
- @@WAIT_RULE@@
- @@SMALL_LOOKUP@@
- Before spawning an explorer, list every question already known and send them in one brief: 3-7 questions on one topic, numbered. Don't batch a question that depends on another's answer; ask it in a follow-up brief.
- Tell the explorer to search in this order and stop at the first step that answers: @@EXPLORER_ORDER@@ Ask for one numbered answer per question, with "not found: <what was searched>" where nothing answered.@@MODELS@@

## Shell and git

@@SHELL@@

## Context size

Every model call re-sends the whole thread, so a long thread costs more on each step.
@@HANDOVER@@
- @@READ_NARROW@@
- Check Git and PR state once per step: one `git status --short` before committing, and one `gh pr view` after pushing. Don't re-run `git status`, `git diff`, `git log` or `gh` when nothing has changed since the last run.

## Library docs

@@LIBDOCS@@
