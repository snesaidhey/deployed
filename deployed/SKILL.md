---
name: deployed
description: "Write a technical case study of a real product deployment for engineers at a prospect, from a folder of records about it: reports, tickets, notes, interviews. Use when someone wants a technical case study, deployment write-up or reference story that technical buyers can check."
---

# Technical case study

A technical case study shows an engineer at a prospect how one real deployment was built, what went wrong, why, and where the design fits, so they can judge whether it would work for them. It carries no pricing, no security paperwork and nothing that is not in a source.

## What you produce

1. A draft in Markdown, with an architecture diagram in Mermaid.
2. A reviewer sheet, kept separate, that says whether the draft is ready to send, what is missing and who can answer it, every sentence that connects facts for a person to judge, and everything held back.

Gaps never appear in the draft. A part with nothing in it is left out and listed on the reviewer sheet with what it would add.

## Workflow

Make a case folder with a `sources/` folder inside it. Scripts are in this skill's `scripts/` folder and need only Python 3. The commands below assume you are in the case folder; give the full path to each script.

1. **Collect the sources.** Follow `reference/sources.md`. Every record goes in `sources/` as a text file, copied word for word.
2. **Sort what the sources say.** Read `reference/sorting.md`. Every statement is technical, product, delivery, commercial or personal; only technical and product facts can reach the draft. Read the field set that matches the product: `reference/fields-identity.md` or `reference/fields-logs.md`. For another kind of product, use the slots in `schema/slots.json` alone.
3. **Build the fact sheet** as `factsheet.json`, in the format in `schema/factsheet.md`. One row per fact, each with a verbatim quote of a whole sentence, so nothing that qualifies it is cut off. Write a guessed cause as suspected and never build a connecting sentence on it.
4. **Check the fact sheet:** `python3 scripts/check_factsheet.py factsheet.json sources`. Fix what it reports and run it again until it passes. Keep its output for the reviewer sheet.
5. **Draw the diagram** as a Mermaid flowchart from the `diagram` block. Use words, not numbers, as node ids, because the draft check traces every number. Three boxes or fewer per row, and every box says something from a fact.
6. **Write the draft** to `template/skeleton.md`, following `reference/writing.md`. Every part opens with a sentence saying what it shows; tables are the evidence under it.
7. **Check the draft:** `python3 scripts/check_draft.py factsheet.json draft.md`. Fix what it reports and run it again until it passes. Warnings about repeated figures are for judgement.
8. **Run the second read** in `reference/second-read.md`. The scripts check that facts are quoted; this checks that the reasoning between them holds.
9. **Fill the reviewer sheet** from `template/reviewer-sheet.md` and deliver it next to the draft, never inside it.

## Fixed rules

- A request, recommendation or plan is not a fact that something was done. Without a record that it was made, a change is `requested` and goes on the reviewer sheet.
- Product facts explain. They are never written as something that happened at this customer.
- Problems are written as what the environment required, never as someone's mistake. A problem needs its cause and its fix.
- Delivery, commercial and personal facts never reach the draft, including session dates.
- Out of scope: pricing, licence costs, bills of materials, and security or compliance paperwork.
- A draft is ready to send only with scale figures with units, components with specifications, one decision with its reason, and one problem with its cause and fix. `check_factsheet.py` works this out.
- Masked cases keep the context a prospect needs and drop every name in `case.mask_terms`.
- UK English, plain full sentences, a term explained the first time it appears.

## What the scripts do not catch

- A fact that is wrong at source.
- A clause added to a sentence that already carries a real fact.
- A real figure used for the wrong thing, or with the wrong unit.
- Whether a sentence that connects facts reasons correctly.
- A delivery problem worded without any delivery term ("go-live moved to March").
