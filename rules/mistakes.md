# Mistakes

A recognised mistake (correction, retracted claim, wrong assumption, broken rule, process error) is recorded in the same turn per `<ai-skills>/references/mistakes-process.md`: the story goes to the private vault, and a change that prevents a repeat (hook, skill, prompt or rule) goes here. Company-specific ones stay entirely in `<information>`.

## Current prevention rules

- **Credentials:** never print credential files, env vars or `.env` contents, or broadly read `~/.ssh`; check a file's type (`head -1`, `grep -c PrivateKey`) before printing it; retrieve only the needed non-secret field.
- **Permission diagnosis:** verify the relevant permission before blaming IAM; in SSH, tell OS Login permissions from metadata-key checks.
- **Shell discipline:** `uv run` for Python, scratchpad for temp files; no no-op probes or bypass-shaped commands. The no-shell-var-guard redirect bypass is unrepaired; fix it only via the normal implementation workflow.
- **Scoped commits:** stage only intended paths; never `commit -a` with a pathspec. For `git rm --cached`, commit the index with no pathspec and check `git show --stat`.
- **Git authentication:** check URL rewrites and the active account before diagnosing fetch/push failures; don't change global Git config casually.
- **Runtime consistency:** test a registered script with the exact interpreter its registration runs.
- **Go installation:** `go -C <repo> install ./cmd/<name>`.
- **Complete surveys:** never `head`-cap a listing that drives a decision or a count; count first and say when output was truncated.
- **Check results:** report a test or lint run as passed only with the finished command's own exit code; an agent notice saying background work is still running, or a hedge in its report, means rerun that step first. Before publishing, run the check with the same command and scope as CI.
- **Config changes:** before changing `~/.claude/settings.json`, hooks or rules, look up the Claude Setup note for an existing decision.
- **Hand-over:** every time asked-for work finishes, even in a follow-up after an earlier hand-over, check the final reply for all three parts from `skills/session-handover`: outcome, "Safe to clear" with saved paths, and exact next command or "No next step." For workflows with publication, run this check after the final approved push or merge checkpoint. Before writing "No next step", reread the user's last messages for anything still open ("still curious", an unanswered why); answer it first or make it the next step. Before saying "all saved", list each finding of the session and point to the file holding it.
- **Moving linked files:** moving a repo file that a live symlink points at (agents, rules, skills, `setup/instructions.template.md` and `setup/*/instructions.vars`, the sources of `CLAUDE.md`/`AGENTS.md`) breaks it at once. A brief that deletes or moves such a file must include re-running `setup/install.sh` on the real HOME in the same step, not only throwaway-HOME runs; check `ls -l` of the live targets before reporting done.
- **Publishing vault docs:** before uploading a vault document for outside readers (Google Docs, Confluence, PRs), remove vault and relative links (point cross-document links at the published URLs), turn front matter into a table, replace Mermaid with images or tables, then read the published result back before calling it done. When a published image must change, build the new image yourself, then give the user only: the new file's full path, the document link, and which section's picture to replace; never hand over a build command or point at the old file.
- **Blocked connectors:** a "blocked by managed policy" notice can come from the user's own `deniedMcpServers`; check `~/.claude/settings.json` (and the setup note) before telling the user who blocks a server.
- **Rule changes:** review touched files against the new rule, incl. the public-repo privacy constraint.
- **Supervising a session:** pick up the worker's hand-over without being asked: after requesting it, keep exactly one watcher running with `--idle-for 45` (not the 120s default), and when the user says it is ready, check at once. Never ask permission to clear a handed-over worker and send its next command; check the conditions in `skills/workflow-monitor` and do it.
