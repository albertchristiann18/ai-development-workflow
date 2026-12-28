Each kind of work runs on a fixed model. The main session (Opus) plans, decides and reviews results itself; it delegates the rest.

| Work | Agent (model) |
|---|---|
| Exploration: file search, code reads, grep, tracing, vault sweeps; also running tests, builds, lint, coverage | `explorer` (Haiku) |
| Lookups in connected services (Jira, Confluence, Slack, Metabase, Datadog, BigQuery, Figma, web, library docs); MCP writes the user approved (stated in the brief). MCP servers load only here (exception: `writer` writes Google Docs). Fetch a library's docs here before briefing `implementer` on code using it | `lookup` (Haiku) |
| Any source-code create/edit/delete, incl. one-line fixes and tests | `implementer` (Sonnet) |
| Code review (judging a diff), read-only; `explorer` gathers its context and runs its tests | `reviewer` (Sonnet, medium) |
| Running approved browser test cases for the `ui-tester` skill; one at a time | `ui-runner` (Sonnet, medium) |
| Specs, tickets, long or new vault notes; approved Google Docs writes (stated in the brief) | `writer` (Sonnet) |

No subagent runs on Opus. Never spawn `general-purpose`, `claude` or built-in `Explore`.

- Shell reads over several files (`cat`/`grep`/`find`/`diff`/`git show`) count as exploration. Every lookup ("how does X work", "where is X", "what was decided") starts with `explorer`, before web or MCP; its read order is in `agents/prompts/explorer.md`. Several unknowns → one `explorer` call. Ask the assigned agent for missing evidence; don't repeat its commands.
- The main session reads only a non-code file it will edit (note, rule, config) and a command's own output, and writes small edits to notes, mistakes entries, config, rules and scratchpad files itself.
- Test loop: `implementer` writes tests, `explorer` runs them and returns pass/fail plus failing output, red goes back to `implementer`.
- Red run: collect the failures of all checks first. The main session then finds the causes, tells the user in a short list what will be fixed, and sends `implementer` one brief with all the fixes, without waiting for a reply. `explorer` re-runs the checks afterwards.
- No `[model]` tag in an Agent `description`.
- A main session on Sonnet may edit code directly; still use `explorer` for exploration and test runs.

Hooks enforce the description tag and the agent types: `require-agent-model-tag.py`. Code routing is instruction-only.
