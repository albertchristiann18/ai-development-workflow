---
name: intent-check
description: Restate the user's goal and problem in your own words, save it to the vault intent log, and later check each saved intent as met or not met. Use for "/intent-check", "/intent-check verify", when the user asks to log or verify their intent, or whenever the user's own message contains the word "intent" or "intention" about what they want.
---

# Intent check

Saves what the user means, so they can later confirm whether the work met it.

## Where

`<information>/intent_log/<repo-name>.md`. Resolve `<information>` with `~/.local/bin/resolve-information "<checkout-root>"`; if it fails, report the error and ask. `<repo-name>` is the checkout basename. Create the file and folder if missing. Never record secrets or customer PII; describe them instead.

## `/intent-check` (log)

1. Restate in your own words what the user's goal is and what problem they are trying to solve. Two to four short sentences.
2. Ask: "Is this right?" Wait. If the user corrects it, restate again.
3. Once confirmed, append one entry to the log (newest last):

   ```
   ## <YYYY-MM-DD> — <short title>

   - Asked: <the user's request, one line, their words where possible>
   - Intent: <the confirmed restatement>
   - Status: open
   ```

4. Reply with the file path, one line.

## Automatic mode (the user wrote "intent")

Any message in the user's own words that uses "intent" or "intention" about what they want, in any repo. Not the word in pasted text, code or file names, or in questions about this skill or the log.

1. Do what the message asks. Skip the "Is this right?" question.
2. In the same turn, append an entry with `Status: open`. The same request is already logged → update that entry instead.
3. End the reply with one line: `Intent logged: <the restatement in one sentence>`. The user corrects it → fix the entry.

## Hand-over mode (called from `session-handover`)

Same as log, but skip the "Is this right?" question: write the entry with `Status: open` and name the log path in the hand-over's "Safe to clear" part. The user confirms the restatement and the verdict later with `/intent-check verify`.

## `/intent-check verify`

1. Read the log and list the entries with `Status: open`.
2. For each, say what was checked in this session (file, command, test) and whether it meets the intent; unchecked → "(not checked)".
3. Ask the user to confirm each verdict. Write only confirmed verdicts: `Status: met — <evidence>` or `Status: not met — <what is missing>`.
4. Leave unconfirmed entries `open`.
