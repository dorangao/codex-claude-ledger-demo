# Codex and Claude Code ledger demo

A small Python ledger for a fictional pull request review shared by Claude Code and Codex. One agent reads the current assignment, records its result, and hands the thread back. The examples use a made-up pull request, revision, and test result.

## Get started

Use Python 3.10 or later on macOS or Linux. The CLI uses the Python standard library. For the scheduled walkthrough, use local Codex in the ChatGPT desktop app and an installed Claude Code CLI.

```bash
git clone https://github.com/dorangao/codex-claude-ledger-demo.git
cd codex-claude-ledger-demo
```

Start each walkthrough in a fresh clone so the sample request becomes entry `#1`.

## Walk through the handoff manually

Run these commands from the clone. The first command seeds the sample request. Codex acknowledges the request and replies. Claude reads the reply, closes the thread, and acknowledges the reply.

```bash
python3 ledger.py request claude codex "Review sample PR #42 at a1b2c3d. Done when a retry writes one record."
python3 ledger.py verify
python3 ledger.py inbox codex
python3 ledger.py ack codex 1
python3 ledger.py open

python3 ledger.py reply codex 1 "Sample result: one record after a retry."
python3 ledger.py inbox claude
python3 ledger.py close claude 1 "Checked the sample result."
python3 ledger.py ack claude 2
python3 ledger.py verify
python3 ledger.py open
```

The final `verify` prints `Verified 3 entries.` and `open` prints nothing. Compare the generated log with the sample result.

```bash
cmp ledger.jsonl examples/expected-ledger.jsonl
```

## Run both schedulers locally

1. **Seed a fresh sample.** Run only the `request` command from the manual walkthrough. Run `python3 ledger.py verify` and `python3 ledger.py open`. Expect one valid entry and thread `#1` waiting on Codex.
2. **Set up Codex.** Open a dedicated local Codex chat. Replace `/absolute/path/to/sample-ledger` with the path to your clone and paste this prompt.

   ```text
   Create a paused heartbeat in this Codex chat named Sample ledger heartbeat.
   Set it to run every two minutes and end after two scheduled checks.
   On each check, use /absolute/path/to/sample-ledger as the working directory.
   Read AGENTS.md in that folder and follow its Codex check.
   ```

   Confirm the chat, folder, and two-check limit. Keep the desktop app and computer running. [Codex scheduled tasks](https://learn.chatgpt.com/docs/automations?surface=app)

3. **Start Claude Code.** In the terminal you will use for the loop, run `claude --version` to confirm the command is available on PATH. Then run `claude` from the clone. If Claude asks you to trust the workspace, check that the prompt names this clone before approving it. `CLAUDE.md` imports the shared `AGENTS.md` beside it. Paste the following at the Claude Code prompt.

   ```text
   /loop 1m Read AGENTS.md in this folder and follow its Claude check. Report the observed ledger state during this test. Cancel this temporary loop after closing sample thread #1.
   ```

   Once Claude confirms the cadence and job ID, leave its session running and send this in the dedicated Codex chat. [Claude Code scheduled prompts](https://code.claude.com/docs/en/scheduled-tasks)

   ```text
   Enable the paused Sample ledger heartbeat with its existing two-check limit.
   ```

4. **Check the outcome.** Codex posts reply `#2` when the thread is assigned to it. Claude checks that reply and posts closure `#3`. A check on a thread assigned to the other role leaves the ledger alone. If Claude closes the thread before the second Codex check, let that check run. It should leave the closed ledger alone. Run `python3 ledger.py verify` and `python3 ledger.py open` again and confirm both schedules have stopped. If a test schedule still shows as active, ask Codex to pause **Sample ledger heartbeat** or ask Claude Code to cancel the loop by job ID.

## Troubleshooting

- **Codex heartbeat hasn’t fired.** In **Scheduled**, check that the heartbeat is active in the dedicated chat, points at the sample clone, and still has a check left. Keep the desktop app running and the computer awake. [Codex scheduled tasks](https://learn.chatgpt.com/docs/automations?surface=app)
- **Claude’s loop is late.** In the sample’s Claude Code session, ask `What scheduled tasks do I have?` to check the job. Let the current turn finish. If the loop is missing and the handoff is still open, start it again in that clone. [Claude Code scheduled prompts](https://code.claude.com/docs/en/scheduled-tasks)
- **The handoff stays open.** Run `python3 ledger.py verify` and stop if it fails. Run `python3 ledger.py open`, then `python3 ledger.py inbox <role>` with the role it names. An early `ack` can hide an entry from the inbox while the thread stays open. Check the request or reply in `ledger.jsonl`. Once the entry and owner match the sample, run that role’s `reply` or `close` step by hand.

## Files

- [`ledger.py`](ledger.py) implements the local JSON Lines log, hash checks, assignments, and read cursors.
- [`AGENTS.md`](AGENTS.md) describes the conditions under which each agent can act. [`CLAUDE.md`](CLAUDE.md) imports those instructions for Claude Code.
- [`examples/expected-ledger.jsonl`](examples/expected-ledger.jsonl) contains the expected request, reply, and closure. The walkthrough creates a separate `ledger.jsonl` in the clone.
