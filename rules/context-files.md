---
paths:
  - "**/CLAUDE.md"
  - "**/AGENTS.md"
  - "**/.claude/**"
  - "**/SKILL.md"
  - "**/ai-skills/**"
  - "**/ai-development-workflow/**"
---

# Context-file size budgets

When creating or editing a Claude context file (any `CLAUDE.md`, or anything under a `.claude/` folder, incl. `~/.claude/` and the ai-development-workflow repo):

- `CLAUDE.md` — **under 200 lines.** Longer files cost context every session and reduce adherence. If it grows: facts → path-scoped `rules/`, procedures → `skills/`.
- `AGENTS.md` (Codex) — every `AGENTS.md` loaded in one session, global and project, shares **32 KiB** (`project_doc_max_bytes`); past it Codex cuts the rest off. Check `wc -c` after each change to the generated `~/.codex/AGENTS.md`.
- Any `SKILL.md` — **under 500 lines.**
- `rules/*.md` — one topic per file; path-scope with `paths:` frontmatter whenever the rule only applies to one repo.
- Agent prompts (`agents/prompts/*.md`) — every line must change the agent's behavior; if removing a line wouldn't cause mistakes, remove it. Exception: lines encoding real past incidents stay.

Sources and the full list of hard limits: `<ai-skills>/references/context-file-limits.md`.

# Changing the Claude or Codex setup

- Before changing `~/.claude/settings.json`, a hook or a rule, look up the Claude Setup note for an existing decision.
- After changing a rule, review the files you touched against it, including the public-repo privacy rule below.
- Test a registered script with the exact interpreter its registration runs (hooks: `python3`).
- Moving or deleting a file that a live symlink or generated file uses (agents, rules, skills, `setup/instructions.template.md`, `setup/*/instructions.vars`) breaks the live setup at once: re-run `setup/install.sh` on the real HOME in the same step and check the live targets with `ls -l`. A throwaway-HOME run is not enough.
- A connector "blocked by managed policy" can come from the user's own `deniedMcpServers`: check `~/.claude/settings.json` before saying who blocks it.
- A project's `.claude/settings.json` overrides user settings. Set a personal `statusLine` for one repo in its git-ignored `.claude/settings.local.json`.
- Say "new process" only when the user says they restarted. Check every scope a change claims (main session and each subagent) before "verified".

# Homes for the setup's own files

All other homes: `knowledge-map.md`.

| What | Home |
|---|---|
| Behaviour rules for Claude, all repos | `<ai-skills>/rules/*.md` (symlinked into `~/.claude/rules/`) |
| Own procedures / workflows | `<ai-skills>/skills/`; third-party skills stay untouched |
| Agents | `<ai-skills>/agents/` (prompts in `prompts/`, settings in `claude/` and `codex/`), including a generic `lookup`. A private `lookup` with company MCP servers goes in `~/.config/ai-skills/agents/lookup.md` (e.g. a symlink into `<information>`); the installer links it instead of generating the generic one |
| Mistakes: what to do instead | the hook, skill, prompt or scoped rule that owns the step; `rules/mistakes.md` (company-specific → `<information>/Mistakes.md`) only when none can (`references/mistakes-process.md`) |
| Mistakes: what happened | the private vault's `Mistakes History.md`, never this repo (`references/mistakes-process.md`) |
| Personal reporting/commit style, shared by Claude and Codex | `<ai-skills>/rules/user-preferences.md`; tool-only details in `~/.claude/CLAUDE.md` / `~/.codex/AGENTS.md` |

- **ai-development-workflow is a public, setup-only repo**: nothing personal, company- or project-specific in files, commit messages or branch names: no hosts, repos, services, tables, tickets, people, usernames, own project names, secrets or PII. Use generic placeholders; the real detail goes to the vault. Generic vault paths (`~/knowledge-base/...`) are fine. A local Git hook blocks the words in `~/.config/ai-skills/private-terms.txt`; add new private names there, never bypass it with `--no-verify`.
