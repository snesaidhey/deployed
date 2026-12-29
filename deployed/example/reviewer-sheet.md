# Reviewer sheet: Ostrel Libraries (Quillwatch)

Kept separate from the draft. Nothing here goes to a prospect. Ostrel Libraries, Quillwatch and every record in this folder are invented.

## Claims to check first

The second read was done by Claude in the session that wrote the draft, not by a fresh reader. It found two faults that both scripts had passed. Both are fixed.

| First version | What was wrong | Now |
|---|---|---|
| "Logs from Millgate arrived one hour behind head office" | The record says the logs carried times one hour behind, not that they were late | "carried times one hour behind" |
| Collectors were chosen because branch links drop | The record gave both facts side by side but never said one was the reason | The invented record was corrected to state the reason. In a real case, ask the engineer |

## Ready to send?

Ready to send, once a person has read it and judged the connecting sentences below.

## Exact sources behind the draft

| Record | Date |
|---|---|
| `implementation-report.txt` | 2 April 2025 |
| `ticket-clock.txt` | opened 8 April 2025 |
| `ticket-gaps.txt` | opened 15 April 2025 |
| `product-docs.txt` | undated |

Not provided: an interview or meeting notes.

## Requested, not confirmed

| What was requested | Source | Who can confirm |
|---|---|---|
| Central server memory raised to 64 GB | `ticket-memory.txt` | Onboarding engineer |

## What would make the draft richer

| Gap | Ask | What it adds |
|---|---|---|
| Events per second | Onboarding engineer | Shows what load the server was sized for |
| Weekly effort to run it | Customer | Tells a prospect what staffing the design needs |
| A before-and-after measure | Customer | Shows what changed, in a figure |

## Sentences that connect facts

The facts are checked. Whether the reasoning between them holds is for a person to judge.

| Where | Text | Built from |
|---|---|---|
| Where this design fits | One collector per site suits sites whose links drop | The collector decision and its reason |
| Where this design fits | Set every collector to the same time zone as the central server | The Millgate problem and the product documentation |

## Held back from the draft

- Commercial: the licence cost
- Personal: the contact's name
- Delivery: the pilot session that moved

## For a human decision

- The Fernside cause is a guess. Nobody saw the firewall log.
- Ostrel Libraries is named. A real customer would need to approve that.
