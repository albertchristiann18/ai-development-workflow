---
name: ui-tester
description: Plan, run and report recorded browser tests of the current project's app with its dedicated test account and saved test cases, then find the cause of each bug, fix them together at the end without asking and retest. Use for "/ui-tester", browser QA, release checks, business flow checks, or retesting a fixed bug. For a one-off story without saved cases, use ui-stories. Not for unit tests.
---

# UI tester

Adds planning, login, safety and record-keeping on top of the `ui-stories` skill. Read `ui-stories` for browser commands, videos and verdicts; one test case = one story. Where the two differ, this skill wins.

This file is public. Business data, test cases, logins and results belong in the notes vault, never here.

## Who does what

- **Main session**: step 1, every question to the user, every exception, the check of the results, the decision on each bug's cause, the review of each fix and the final reply. It does not drive the browser.
- **`explorer`**: reads the saved cases and the app's code for the plan, and traces bugs in the code. It returns saved cases word for word. It also runs the app's own tests.
- **`implementer`**: fixes the bugs cleared in step 6.2, from the run file.
- **`ui-runner`**: steps 2 to 4, also for a retest. Only one at a time, because all cases share one database. It cannot ask the user; it returns **Blocked** with the reason.
- **`writer`**: the run file, the saved cases, `coverage.md` and the bug line. Tell it to copy steps and expected results word for word, with no rewording.

## Files

Resolve the vault with `~/.local/bin/resolve-information <workspace-root>`; if that fails, stop and ask.

The project's regression folder is the `<vault>/regression/<project>/` whose `setup.md` has a `Covers:` line naming the workspace this checkout is in; one vault can hold several projects. None → ask the user for the setup details and create it. It holds:

- `setup.md`: the `Covers:` line, addresses, settings file and setting names, test account and company, rules, and the run order of all cases.
- `<area>/<feature>.md`: the reusable test cases of one feature, one `##` heading per case ID. Flows that cross features go in `business-flows/`. Each case lives in one file only.
- `coverage.md`: status only, no steps. Per feature: its case IDs, UI flow, Data correct, last tested, link to the result. Per case: latest verdict, date, run file.

Runs that are not one `/dev` feature's regression are saved in the same regression folder:

- `runs/<YYYY-MM-DD-HHMM>-<topic>.md`: one file per run.
- `videos/<YYYY-MM-DD-HHMM>-<ID>-<short-name>-<MARK>.webm`: one video per case, with the run's date and time. This replaces the `~/Movies` folder in `ui-stories`. The folder is git-ignored in the vault; not ignored → add it to the vault's `.gitignore` first. The runner saves the video without a mark; the main session adds it by renaming the file once it accepts the result:
  - `PASS`: everything matched the test case.
  - `BUG`: the app did something unexpected, also when that blocked the case.
  - `BLOCKED`: the case could not run, for a reason that is not an app bug.
  - `INVALID`: the test case or the recording was wrong, so the video proves nothing.

Called by `/dev` for a feature's regression → the run file is that feature's `test-plan.md` and the videos go in its `videos/` folder, as `/dev` names them; a later run adds a new dated section and keeps the old one. That videos folder must be git-ignored too.

## 1. Plan (always first)

1. Ask what to test: a feature, a business flow, a recent change, or everything. Skip the question if the user already said.
2. Have `explorer` read the saved cases of that part of the app and its code.
3. Propose the cases. For each: ID, start, steps, what can go wrong, exact expected result, records it writes.
4. **Stop and wait for a clear yes to this list.** Do this on every run, even when the request looks clear; only a retest under step 6 is already covered. Open no browser before it. Changes to the list → show it again.
5. Plan only requested → stop here.

After the yes, `writer` creates the run file with `Approved: yes`, saves the approved wording to the feature's case file too (a new case also goes into the run order in `setup.md` and into `coverage.md`) and removes `(draft)` from those cases. From then on its steps and expected results are locked: the run fills in only results. A wrong expectation is reported, not edited; correct it in the feature's case file for the next run.

Then brief `ui-runner` with the full paths of the run file, `setup.md`, the videos folder and the app repo, and the case IDs.

**Blocked comes back** → ask the user what the runner could not decide, do what they agree to, then send the runner only the cases still open. List every record already created, so it searches for them before saving again. A step or expected result that must change needs a new yes.

## 2. Check the target

Any check that fails → mark the cases **Blocked**, say what is missing, and stop.

- The page address and the API address it calls (`requests`) are both on localhost and match `setup.md`.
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

- Type the setting names from `setup.md`, not their values; the tool swaps in the values and hides them in its output.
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
- Don't fix the app during a run; fixes come in step 6.

## 5. Record and report

The main session compares each actual result with the expected one before accepting a verdict; missing proof is not a pass. Bugs found → trace their causes (step 6.1) first. Then `writer` completes the run file:

```markdown
# <date> <topic>
Approved: yes    Result: <n> passed, <n> failed, <n> blocked

## <ID> <name>: PASS | FAIL | BLOCKED
Steps:
Expected:
Actual:
Records created:
Video: ![[<video file name with its mark>]]

## Bugs
### <case ID> <short name>: OPEN | FIXED
Steps to repeat, expected, actual:
Cause: <why it happens, with file:line> | not proven: <what is missing>
Planned fix: <what changes, in which files>
Prevention: <the test that would have caught it, or why none is practical>
Retest: <date and time, result, video>

## UI/UX issues
## Slow pages
```

- Bug: fill every line of its entry; the implementer works from it. Add one line linking the run file under **Open bugs** in the project's main vault note; update a matching entry instead of adding a second. After a retest, update that same line.
- Save new or corrected cases to the feature's case file.
- Update `coverage.md` after every run and every retest, from the accepted verdicts only. **UI flow**: the steps could be done on the screens. **Data correct**: the saved figures were compared with the expected ones after a reload and matched. A feature is `pass` only when all its cases pass; any failing case → `fail`; blocked → `blocked`; some cases passed and the rest not run → `partly`; nothing run → `not tested`. Never fill in a result that the run file does not show.
- No passwords, tokens or real people's details in notes or evidence.
- Leave test records in place unless the approved list includes removing them.

Reply with the counts, each case that did not pass and why, the run file path, and the command that opens the video folder. Say plainly what was not checked. Bugs found → go on with step 6 in the same turn; end with a question only for the bugs that step 6.2 says to ask about.

## 6. Find the cause, fix and retest

Covers every bug of the run, also one that blocked a case. `INVALID` cases, UI/UX issues and slow pages are not included; say so.

1. **Cause**: send `explorer` all bugs in one brief. For each: the code path from the screen to the fault, `file:line` evidence, and other places with the same fault. The main session decides the cause from that evidence. Evidence does not explain what the runner saw → write `not proven` and what is missing, and plan no fix.
2. **Fixes are already approved** (user, 2026-12-25): gather every bug first, and once all cases have run, fix them together without asking. This covers the fix, its automated test, the commit, ticket branch and PR where the app repo's rules allow it, rebuilding or restarting the local app, and the new `UITEST-` records in the test company that the retest needs. The user does the merging. Ask once, for all such bugs together, and leave them `OPEN` until a clear yes, only when:
   - the right behaviour is unclear, or the fix adds a feature or changes a business rule;
   - the fix or a database migration changes or deletes existing data;
   - the retest writes outside the test company.
3. **Fix**: brief `implementer` with the run file path and the bugs to fix. Fix the cause wherever the same fault appears, not only the screen that showed it. Add an automated test that fails before the fix and passes after it. `explorer` runs the app's tests; the main session reviews the diff. Commits follow the app repo's rules.
4. **Retest**: make sure the running app has the fixed code. Send `ui-runner` each fixed bug's case, plus the cases a bug had blocked. The steps and expected results stay locked, so no new yes is needed. Tell it that this is a retest: create new records with a new `UITEST-` ending, never reuse those of the failed run, and name the videos with the retest's own date and time. Keep the first verdict and its `BUG` video.
5. **Close**: retest passed → `FIXED`, and update the **Open bugs** line. Failed → stays `OPEN`; go back to 6.1 with the new evidence. A different fix follows 6.2 again. The same bug fails its retest twice → stop and tell the user.

Then reply with each bug's cause, fix, prevention and retest result.
