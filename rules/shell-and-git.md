# Shell commands & git (every repo)

**Never `cd`** (hook-blocked); use each tool's directory flag: `git -C <repo>`, `uv run --directory <repo>`, `npm run <script> --prefix <repo>`, `go -C <repo>`, `make -C <repo>`; read files by path.

- Write repo paths literally, never via shell variables (`git -C $R …`): auto-approval can't resolve them. Standalone assignments (`B=<path>; …`) are hook-blocked; env prefixes (`FOO=1 cmd`) pass.
- Hard-blocked git: `reset --hard`, `clean`, `rebase`, `branch -D`, `rm`, `filter-branch`. `git add` needs no approval: stage only the intended paths. Obtain approval before `git commit` or `git push` (they prompt), unless the repo's own rules allow them; read-only git is auto-approved in Claude (hook); in Codex it runs in the sandbox.
- Never accept "don't ask again for `git *`": it auto-approves destructive commands like `git checkout -- <file>`.
- Before any push: run `git log @{u}..HEAD` alone and review it, check `git merge-base --is-ancestor @{u} HEAD`, then push in a separate command by the reviewed commit id (`git push origin <sha>:<branch>`), because another session can commit in between. Unapproved commits or a diverged upstream → keep local work and report it.

## Finalized changes to skills and information

For finalized changes in `ai-development-workflow` or an `<information>` repo, name the repo and exact batch and ask once, at completion: **“Is this done, and may I commit and push these changes?”** Approval covers only that batch. Exception: in a run supervised by `workflow-monitor`, the work's own `<information>` note files are already approved; don't ask (limits in `skills/workflow-monitor/SKILL.md` "Questions").

A repo's own `.claude/rules/shell-and-git.md` adds to this rule.
