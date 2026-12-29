# Mistakes

A recognised mistake (correction, retracted claim, wrong assumption, broken rule, process error) is recorded in the same turn per `<ai-skills>/references/mistakes-process.md`: the story goes to the private vault, the fix to a hook, skill or prompt. Only judgment rules that nothing else can hold stay here.

- **Live source first:** before stating a fact about data, settings, a PR or deployed code, read the live source, not a note, seed or checked-out branch.
- **Trace everything:** before saying "not logged", "can't happen" or "safe to remove", read the whole call chain, incl. shared helpers, every wrapper's callers and every writer of the data.
- **Evidence before blame:** Git fetch/push failure → check URL rewrites and the active account first; don't change global Git config casually.
- **Complete surveys:** never `head`-cap a listing that drives a decision or a count; count first and say when output was truncated.
- **Credentials:** never print env vars or credential files; fetch only the non-secret field you need.
