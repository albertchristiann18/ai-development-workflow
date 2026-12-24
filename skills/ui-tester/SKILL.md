---
name: ui-tester
description: Plan, run and report recorded browser tests of the current project's app with its dedicated test account and saved test cases. Use for "/ui-tester", browser QA, release checks, business flow checks, or retesting a fixed bug. For a one-off story without saved cases, use ui-stories. Not for unit tests.
---

# UI tester

Adds planning, login, safety and record-keeping on top of the `ui-stories` skill. Read `ui-stories` for browser commands, videos and verdicts; one test case = one story. Where the two differ, this skill wins.

This file is public. Business data, test cases, logins and results belong in the notes vault, never here.

## Who does what

- **Main session**: step 1, every question to the user, every exception, the check of the results and the final reply. It does not drive the browser.
- **`explorer`**: reads `test-cases.md` and the app's code for the plan. It returns saved cases word for word.
- **`ui-runner`**: steps 2 to 4. Only one at a time, because all cases share one database. It cannot ask the user; it returns **Blocked** with the reason.
- **`writer`**: the run file, `test-cases.md` and the bug line. Tell it to copy steps and expected results word for word, with no rewording.

## Files

Resolve the vault with `~/.local/bin/resolve-information <workspace-root>`; if that fails, stop and ask. In `<vault>/development_planning/ui-testing-skill/`:

- `test-cases.md`: addresses, settings file and setting names, test account and company, and the reusable test cases. Missing → ask the user for these and create it.
- `runs/<YYYY-MM-DD-HHMM>-<topic>.md`: one file per run.

## 1. Plan (always first)

1. Ask what to test: a feature, a business flow, a recent change, or everything. Skip the question if the user already said.
2. Have `explorer` read `test-cases.md` and the code of that part of the app.
3. Propose the cases. For each: ID, start, steps, what can go wrong, exact expected result, records it writes.
4. **Stop and wait for a clear yes to this list.** Do this on every run, even when the request looks clear. Open no browser before it. Changes to the list → show it again.
5. Plan only requested → stop here.

After the yes, `writer` creates the run file with `Approved: yes`, saves the approved wording to `test-cases.md` too and removes `(draft)` from those cases. From then on its steps and expected results are locked: the run fills in only results. A wrong expectation is reported, not edited; correct it in `test-cases.md` for the next run.

Then brief `ui-runner` with the full paths of the run file, `test-cases.md` and the app repo, and the case IDs.

**Blocked comes back** → ask the user what the runner could not decide, do what they agree to, then send the runner only the cases still open. List every record already created, so it searches for them before saving again. A step or expected result that must change needs a new yes.

## 2. Check the target

Any check that fails → mark the cases **Blocked**, say what is missing, and stop.

- The page address and the API address it calls (`requests`) are both on localhost and match `test-cases.md`.
- The app is running. Not running → Blocked; the main session asks before starting it with the repo's own command.
- After login, the app shows the dedicated test account.
- This is the user's real local database. Every write selects the test company, and every record name starts with `UITEST-`. Never edit, pay, cancel or delete a record outside the test company. Never open or change a marketplace connection.

## 3. Log in

Never print the settings file, and never ask for a password in chat. Copy only the two login lines to a private file in a temp folder outside every repo:

```bash
umask 077 && grep -E '^(<USERNAME_SETTING>|<PASSWORD_SETTING>)=' <settings-file> > <temp-dir>/login.env
PLAYWRIGHT_MCP_SECRETS_FILE=<temp-dir>/login.env PLAYWRIGHT_MCP_OUTPUT_DIR=<temp-dir> playwright-cli -s=<case> open <login-url> --headed
playwright-cli -s=<case> fill <username-ref> <USERNAME_SETTING>
playwright-cli -s=<case> fill <password-ref> <PASSWORD_SETTING>
```

- Type the setting names from `test-cases.md`, not their values; the tool swaps in the values and hides them in its output.
- Don't use the whole settings file as the secrets file: the tool hides every value in it, so short ones would garble the figures you check.
- Log in for each case before `video-start`. A case that tests login itself runs `video-hide-actions` before typing.
- Don't print login request bodies, response bodies or stored tokens.
- Delete `login.env` at the end, also after a failed run.

## 4. Run each case

Follow `ui-stories` steps 3 and 4, and also:

- Save uncertain (timeout, no message) → search for the record before trying again. Never submit twice blindly.
- Reload before judging. A success message alone is not a pass; the saved record and its figures must match the expected result.
- Business flow → check every figure in the expected result: stock, cost, profit, balance.
- Measure speed once when a page has settled, and again just before leaving it. The first result's `ms` is the approximate load time; list the page as slow above 2000. From the second, use only `slow` (single requests over 2 seconds, such as a slow save). Each run of the command clears the list:
  `playwright-cli -s=<case> --raw eval "() => { const e = performance.getEntriesByType('resource'); const ms = e.length ? Math.round(Math.max(...e.map(x => x.responseEnd)) - Math.min(...e.map(x => x.startTime))) : 0; const slow = e.filter(x => x.duration > 2000).map(x => [x.name, Math.round(x.duration)]); performance.clearResourceTimings(); return JSON.stringify({ms, slow}); }"`
- UI/UX on each screen: clear labels and messages, loading and empty states, layout, browser errors. After `video-stop`, `resize 390 844` and check the layout at phone width.
- Don't fix the app during a run.

## 5. Record and report

The main session compares each actual result with the expected one before accepting a verdict; missing proof is not a pass. Then `writer` completes the run file:

```markdown
# <date> <topic>
Approved: yes    Result: <n> passed, <n> failed, <n> blocked

## <ID> <name>: PASS | FAIL | BLOCKED
Steps:
Expected:
Actual:
Records created:
Video: <full path>

## Bugs
## UI/UX issues
## Slow pages
```

- Bug: steps to repeat, expected, actual, case ID. Add one line linking the run file under **Open bugs** in the project's main vault note; update a matching entry instead of adding a second. After a retest, update that same line.
- Save new or corrected cases to `test-cases.md`.
- No passwords, tokens or real people's details in notes or evidence.
- Leave test records in place unless the approved list includes removing them.

Reply with the counts, each case that did not pass and why, the run file path, and the command that opens the video folder. Say plainly what was not checked.
