# /dev — why it works this way

The steps themselves are in `skills/dev/SKILL.md`; this file keeps only the reasons.

## Store

- This repo is the single store. Rules and skills are linked into each tool's home folder and hooks run from the repo, so other repos get nothing added.
- Machine-specific and company-specific settings stay in local override files (see `README.md`), because this repo is public.

## Workflow

- One entry point: plan → spec → approval → tickets → build → regression. No stage starts before the previous one is done.
- `/dev` resumes from files only, never from the chat, so any new session can continue the work.
- Small work skips the spec and tickets and keeps one topic note, because planning files would cost more than the change.
- Large work is split into tickets that a fresh session can pick up. A subagent does not see the chat, but its brief is written from the main session's context, so abandoned ideas can leak into it. A new session reads only the saved files.
- Planning files live in the private notes folder, not in the target repo. The topic note keeps decisions and reasons; the planning folder keeps the detail.

## Skills

- The stage skills have a `dev-` prefix so that third-party skills with similar names cannot shadow them.
- `wayfinder` and `to-spec` cannot be invoked by the model (`disable-model-invocation: true`), so `/dev` reads their `SKILL.md` and follows it.
- Commands, gates and commit or PR rules come from the target repo's own `CLAUDE.md` and rules, so the skills stay generic.

## Build and review

- `implementer` writes all source code; no hook enforces this. `hooks/require-agent-model-tag.py` checks only agent types and the description tag.
- The ponytail plugin is off for Claude; `implementer` carries its core rules in `agents/prompts/implementer.md`.
- `dev-review` has three axes: Standards, Spec and Security. Security adds a fixed baseline to Cloudflare's `security-audit` skill.
- The full recorded regression runs once per feature, after the last ticket, not once per ticket.
