# Sample ledger

Work in the folder containing `ledger.py`. This is a fictional review.

## Before each check

1. Run `python3 ledger.py verify`. Report any failure and stop that check.
2. Run `python3 ledger.py inbox <role>` and `python3 ledger.py open`.
   Replace `<role>` with `codex` or `claude`.
3. Act only if thread #1 is waiting on your role and the expected entry
   appears in your inbox. If no work is assigned to you, finish quietly.
   Ask the human about unexpected entries or failed actions.

## Codex check

- Read request #1 for sample PR #42 at `a1b2c3d`.
- Post the simulated result with this command.
  `python3 ledger.py reply codex 1 "Sample result: one record after a retry."`
- After the reply succeeds, run `python3 ledger.py ack codex 1`.

## Claude check

- Read reply #2 and confirm it says `Sample result: one record after a retry.`
- Close thread #1 with this command.
  `python3 ledger.py close claude 1 "Checked the sample result."`
- After the close succeeds, run `python3 ledger.py ack claude 2`.
