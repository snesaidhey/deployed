# Sorting what the sources say

Every statement is sorted by what it is, whatever kind of document it came from. The examples are from the invented case in `example/`.

| Statement in a source | Kind | Why |
|---|---|---|
| "The central server has 8 CPU cores, 32 GB of memory and 2 TB of disk." | technical | What was built |
| "The Millgate collector was set to UTC while the central server used local time." | technical (problem cause) | What was found |
| "A collector stamps each log with its own system time zone." | product | How the product behaves anywhere |
| "The pilot session moved from Tuesday to Thursday." | delivery | Scheduling |
| "The licence costs 4,200 pounds a year." | commercial | Price |
| "The main contact is Mara Ellison, IT manager." | personal | A person |

When one sentence mixes kinds, split it into separate facts and keep only the technical part in a draft slot.

## Requests and plans

"We need to increase memory on the central server to 64 GB" says nothing about whether the memory was increased. Look for a record that it was done. With one, the fact is confirmed and carries `done_source`. Without one it is `requested`, stays out of the draft and goes on the reviewer sheet. Read for the meaning, because the wording varies.

## Problems

A technical problem is something the environment, product or configuration required before the deployment worked. A delivery problem is about time or people. Only technical problems go in the draft, and only with a cause and a fix.

Not: "The engineer set the wrong time zone."
But: "Logs from Millgate showed the wrong hour until its collector used the same time zone as the central server."

State a product defect plainly, with its fix, and flag it on the reviewer sheet.

## What never reaches the draft

- Template residue that names another customer
- Product claims such as "seamless" or "complete visibility"
- Ticket numbers, internal links and group names
- Contact details and meeting links

## Masking

A masked customer becomes a descriptor that keeps the context: "a library service with 14 branches", not "an organisation". Every name, domain, site and staff name goes in `case.mask_terms`, and `check_draft.py` fails the draft if any appears. The fact sheet, the evidence file and the reviewer sheet keep the real names, so none of them leaves your team.
