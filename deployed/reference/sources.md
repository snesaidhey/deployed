# Collecting the sources

Put every record about the deployment in the case's `sources/` folder before building the fact sheet. A gap is only real once these kinds of record have been asked for.

| Ask for | What it usually holds |
|---|---|
| The implementation or handover report | Server specifications, architecture, scope |
| Onboarding and support tickets | Problems, causes and fixes, including those after go-live |
| Meeting notes and interviews | Why a design was chosen |
| Public product documentation | Defaults and limits that explain a problem |

If you have tools connected to a ticket system, CRM or drive, search them by the customer's domain. Otherwise ask the person for the files. If a record does not exist, carry on and say so on the reviewer sheet.

## Saving a record

- One text file per record. The first line starts `Source:` and names the system, the record and its date as `2025-04-08`.
- Copy the text word for word; the only things you add are the first line and the dates. Quotes in the fact sheet are checked against these files.
- Start each dated entry with its date, `[2025-04-08] ...`, so the second read can put events in order.
- Search results and previews are often cut off mid-sentence. If you save a list of them, put `previews only, not quotable` in the `Source:` line and the scripts will refuse quotes from it.
- Prices, names and scheduling can stay in the source files. They only ever become `internal` facts.

## Reading them together

- Put sources in date order before deciding they disagree. A later, more specific account does not contradict an earlier, vaguer one.
- Check what the records claim against the product documentation. If the documentation says something can't work the way a record describes, state the condition in the draft, or leave the claim out, and put the doubt at the top of the reviewer sheet.
- A real conflict is two sources giving different values for the same thing at the same point.
- The report describes the system at handover. Where a later record shows a change, the later record wins.

## Recording a gap

A `missing` fact carries `searched` (where it was looked for), `ask` (`onboarding engineer`, `customer` or `presales`) and `enriches` (what the draft gains once it is answered).
