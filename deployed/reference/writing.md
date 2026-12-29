# Writing the draft

The reader is an engineer deciding whether this design would work for them. A line that only records that something happened is a tracker line. A line that says what was built, why, or what it means for them earns its place.

The pairs below come from the invented case in `example/`.

## Write for someone with no context

- Keep the skill's own words out: fact sheet, slot, derived, internal draft.
- Say the fact instead of framing it.

Framing: "The central server sits at the heart of this design."
Plain: "Each branch collector forwards logs to one central server at head office."

Headings are plain nouns, not "At a glance" or "Key takeaways".

## Open every part with what it shows

Tracker: the section opens on a table.
Better: "Two branches sent logs that were wrong or incomplete. The first came down to a time zone setting; the second was most likely a firewall closing idle connections."

## Do not turn several problems into one cause

This is the easiest way to write something false. Two problems that look alike get told as one lesson.

Wrong: "Both problems had the same root: collectors that had not been configured for the branch network."

What the records say: Millgate's collector was set to a different time zone. Fernside's gaps "could be" the firewall, and nobody saw the firewall log. One cause is known, one is a guess, and nothing links them.

Right: give each problem its own cause and mark the guess as a guess. A general lesson needs a source that states it.

## Explain, do not recount

Tracker: "Installed collectors in branches."
Better: "Each branch has its own collector, because branch links drop during the day and a collector stores logs until the link returns."

## Turn problems into conditions a reader can check

"Set every collector to the same time zone as the central server before it sends logs."

## Describe rollout as order, not dates

Session dates show how long scheduling took, not how long the work takes.

## Words

- A figure is said where it does work. The Summary may repeat it; the body says it once more at most.
- No gap wording ("TBC"). Gaps live on the reviewer sheet.
- No evaluative claim without a figure ("seamless", "robust").
- The title states what was built.
