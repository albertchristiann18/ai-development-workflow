# Where things live

Each kind of information has exactly one home. Never keep a second copy; link to the home. Homes for rules, skills, agents, mistakes and personal style: `<ai-skills>/rules/context-files.md`; read it before adding one.

| What | Home |
|---|---|
| Repo-specific conventions | that repo's `CLAUDE.md` / `.claude/rules/` |
| Topic knowledge: decisions, findings, in-progress state | notes in `<information>/` via `note` |
| Anything Claude would "remember" | the vault, via `note`; auto-memory is off (`autoMemoryEnabled: false`), never write `~/.claude/projects/*/memory/` |

`<information>` = the path printed by `~/.local/bin/resolve-information "<checkout-root>"` (outer workspace root for cross-repo work). Fails → report and ask. Before planning, graphify or UI-design work, or when resolution fails, read `<ai-skills>/references/information-dir.md` (it holds those homes).

`<ai-skills>` = the folder of this setup repo; it is defined at the top of `~/.claude/CLAUDE.md` / `~/.codex/AGENTS.md`.

## Rules

- **Read first**: before work on a topic, check for its vault note and read it.
- **Save on your own, in any repo**: anything decided, confirmed or found goes to its vault note in the same turn. A gap explorer reports → write it back via `note`, incl. the flow as `## Flow`.
- **Code wins on what, the note wins on why.** Disagreement on behaviour → fix the note via `note` and tell the user in one line.
- **After a code change**: have `explorer` find the notes naming the changed components; update stale `## Flow` or findings in the same turn.
- **ai-development-workflow is a public, setup-only repo**: nothing personal, company- or project-specific in files, commit messages or branch names. Full rule: `context-files.md`.
