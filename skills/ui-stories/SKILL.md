---
name: ui-stories
description: Test UI user stories in a real, visible browser and save one video per story, then report pass or fail for each. Use for "/ui-stories", "test my UI", "click through the app and record it", or when the user lists UI stories to check with video. Not for writing permanent Playwright test files.
---

# UI stories

One story = one fresh browser session = one video = one verdict. Command details live in the `playwright-cli` skill; read it when a command below is not enough.

## 1. Agree on the stories

Write each story as three lines: **Start** (page and state), **Do** (clicks and typing), **Expect** (what must be visible afterwards). Take them from the user's message; if they name only a feature, propose stories from its code, including one where something goes wrong, and wait for a yes. An unclear **Expect** → ask, don't guess.

Run only against a local app with test data. Clicks are real: if the app or its API address is not localhost, or a story deletes, pays, or sends something, name it and get a yes first.

## 2. Prepare

- `playwright-cli --version` fails → give the user the setup commands and ask before running them:
  `npm install -g @playwright/cli@latest`, `playwright-cli install --skills=claude --global` (Claude Code) or `playwright-cli install --skills=agents --global` (Codex), `playwright-cli install-browser ffmpeg`.
- Codex: the sandbox blocks the browser (`EPERM ... ms-playwright/daemon`). Request approval to run `playwright-cli` outside the sandbox.
- App already running → use it and leave it running. Otherwise start it in the background with the repo's own command, and stop only what you started.
- The project has its own tester skill, test database or test account → follow its setup and safety rules; this skill adds only the stories, videos and verdicts.
- Login needed → open the login page with `--headed`, ask the user to sign in themselves in that window, then `playwright-cli -s=<session> state-save <temp-dir>/auth.json`. Never ask for a password in chat, never save the file in a repo, and delete it at the end.

## 3. Run each story

Videos go to `~/Movies/ui-tests/<app>/<YYYY-MM-DD-HHMM>/<n>-<short-name>.webm`, one folder per run. Use a temp folder outside the repo for `<temp-dir>`, and write all paths out in full.

```bash
PLAYWRIGHT_MCP_OUTPUT_DIR=<temp-dir> playwright-cli -s=story-1 open <start-url> --headed
playwright-cli -s=story-1 resize 1280 720
playwright-cli -s=story-1 snapshot
playwright-cli -s=story-1 video-start <video-path> --size=1280x720 --cursor
playwright-cli -s=story-1 video-show-actions --duration=800 --position=top-right
playwright-cli -s=story-1 video-chapter "Story 1: <name>" --description="Expect: <result>" --duration=2500
playwright-cli -s=story-1 click <ref>
playwright-cli -s=story-1 --raw snapshot
playwright-cli -s=story-1 console error
playwright-cli -s=story-1 requests
playwright-cli -s=story-1 video-stop
playwright-cli -s=story-1 close
```

- The `resize` must match `--size`, or the video gets a grey strip.
- With a saved login: `open` with no URL, `state-load <temp-dir>/auth.json`, then `goto <start-url>`, all before `video-start`.
- Action labels can show typed text. Run `video-hide-actions` before typing anything private.
- After the last action, wait about 2 seconds before `video-stop` so the result can be seen.
- A step fails → still stop the video and close the session, mark the story failed, and go on to the next one.

## 4. Judge

- **Pass** only when the snapshot taken after the last action shows every part of **Expect**. A click that ran without an error is not a pass.
- **Fail**: say what was expected and what appeared instead.
- **Blocked**: the story could not be run (app down, no login, element missing before the first step). Never count it as a pass.
- Console errors or failed requests on a passing story → report them next to the pass.
- Do not fix the app or change **Expect** to make a story pass. Report first.

Check that every video file exists and is not empty before reporting.

## 5. Report

One line per story: number, name, Pass / Fail / Blocked, the reason if not a pass, and the full video path. Then give the command that opens the run's folder.
