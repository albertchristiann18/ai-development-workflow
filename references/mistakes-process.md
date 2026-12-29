# Recording a mistake

Loaded on demand from `rules/mistakes.md`. Not auto-loaded.

## Models

- Opus main session determines whether a mistake occurred and decides
  any new lesson or change to policy.
- Haiku explorer searches detailed history for relevant incidents and
  duplicates. Do not launch it merely to reread the already-loaded rules file.
- A `writer` agent (Sonnet) records established lessons and updates
  existing incident metadata. It may read its known target files to edit
  them safely.

Give workers only the incident, established lesson, relevant paths and
safe evidence. Do not pass the whole transcript. Unresolved judgment
returns to the main session.

Hook/source-code fixes still use implementer and the normal repo gates.

## Locations

What happened is private; what to do instead can be public.

- Generic and personal-repo mistakes, whichever repo you were working in:
  - history: `Mistakes History.md` in the vault resolved for the
    `<ai-skills>` checkout (`~/.local/bin/resolve-information "<ai-skills>"`)
  - prevention: this repo (see Prevention)
- Company-specific mistakes, in the vault resolved for the affected checkout:
  - history: `<information>/Mistakes History.md`
  - prevention: `<information>/Mistakes.md`

ai-development-workflow is public. Never put an incident story there: only the
resulting instruction or hook, without company internals, hosts, services,
repositories, tables, tickets, people, secrets or PII. Local vault
folder paths are allowed. If the correct destination is unclear, ask.

Keep history outside automatically loaded rules directories. Do not
automatically import it from CLAUDE.md or another rule.

Private vault changes use /note maintenance with exact paths and
established changes. Preserve the special files' formats; do not create
an extra topic note merely because a mistake was logged.

## Prevention

Every logged mistake must change something that stops it happening again.
Take the first form that fits:

1. A hook or automated check, when a script can detect the mistake.
2. The skill, agent prompt or template that owns the step where it happened.
3. A path-scoped or topic rule in `rules/`.
4. The always-loaded file (`rules/mistakes.md`, or `<information>/Mistakes.md`
   for company-specific ones): last resort, only for a judgment mistake that no
   script can detect and no skill, prompt or scoped rule owns. Widen an existing
   line there before adding one.

A path-scoped rule loads only when the session itself opens a matching file. The
main session delegates code reads, so a rule it needs while answering does not
fit form 3; use form 2 or 4.

If an existing instruction already covers it, the instruction failed: fix why
it was missed (unclear, wrong place, not loaded). On a repeat after a text
fix, move up to a stronger form instead of rewording it; if a hook cannot
detect it, say so in the entry.

The entry's `Fix:` names the changed file. "Fix: here" is not a fix. When no
change is worth making, write `Fix: none` and the reason.

## Recording

1. Record an actual mistake in the same turn it is recognised: a
   correction, retracted claim, command failure caused by a wrong
   assumption, broken rule or verified setup/process error.

2. Check the active rules first. If the matching history entry is not
   known, use one bounded Haiku search before adding anything.

3. For a new lesson, Opus establishes the correction and picks its form
   under Prevention. Record a concise history entry and make that change in
   the same turn; a hook or other code change goes through `implementer`.
   Insert new entries; never replace or drop an existing one, and check
   `git diff` for removed lines before committing.

4. For a known repeat, update the existing entry's occurrence count and
   last-seen date once per distinct incident. Add narrative only for new
   evidence, consequences or a changed remedy. Use `unknown` for an
   uncounted historical total; never invent a count.

5. Batch related updates. Do not spawn a writer for each sentence.
   Unchanged information is a no-op.

6. Report one line after a successful update:
   `logged mistake: <title>`
   or
   `updated mistake: <title>`

History entries contain a title, actor, dates, concise incident, corrective
rule/reference, safe evidence, occurrence count and current status.
Do not mark a repair verified without verification.

Keep `rules/mistakes.md` under roughly 150 words and `<information>/Mistakes.md`
under roughly 250. Move incident detail to
history, not into another automatically loaded rule.

Commit prevention changes with the related ai-development-workflow work. Push only
when the user has authorized those changes; approval for a different earlier
change is insufficient. Keep incident detail out of public commit messages too.
History entries are vault changes and follow /note's existing authorization.
