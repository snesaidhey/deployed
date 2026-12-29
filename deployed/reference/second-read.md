# Second read

Run after check_draft.py passes. It is a short, fixed check by a reader who did not write the draft, because the writer wants its own lessons to be true and will not see where they are not.

1. Build the pack: `python3 scripts/evidence.py factsheet.json sources draft.md evidence.md`.
2. Give `evidence.md`, and nothing else, to a fresh agent (the Agent tool) with the prompt below. If no agent can be started, do it yourself, reading only `evidence.md`, and say so on the reviewer sheet.
3. Put every claim judged "does not hold" or "partly" at the top of the reviewer sheet, with the reason and the source lines. Fix the draft where the reason is clear.

## Prompt for the reader

> You are checking claims from a technical case study against source records. The file evidence.md lists each claim followed by the source sentences about the same numbers or parts, oldest first. For each claim, answer "holds", "does not hold" or "partly", with one sentence of reason quoting the source line that decides it. Watch especially for: a claim that two things had the same cause; a word like "already", "before" or "first" that the dates contradict; a guess in the source ("could be", "likely") stated in the claim as fact; a request, recommendation or plan in the source ("we need to", "please increase", "we will") stated in the claim as done; a general lesson drawn from one example. Judge only from the lines given. Return one line per claim: number, verdict, reason.
