# Fact sheet format

A JSON file, `factsheet.json`, in the case folder next to a `sources/` folder holding every source as a text file. `check_factsheet.py` checks it against the sources; `check_draft.py` checks the draft against it.

```json
{
  "case": {"customer": "Ostrel Libraries", "products": ["Quillwatch"], "masked": false, "mask_terms": []},
  "facts": [
    {"id": "port", "slot": "arch.network", "kind": "technical", "field": "Collector port",
     "value": "8443", "unit": "TCP", "status": "confirmed",
     "source": {"doc": "implementation-report.txt", "locator": "Network",
                "quote": "Each branch has one collector that forwards logs to the central server over TCP 8443."}},
    {"id": "eps", "slot": "sizing.load", "kind": "technical", "field": "Events per second", "value": "", "unit": "",
     "status": "missing", "searched": ["report", "tickets"], "ask": "onboarding engineer",
     "enriches": "Shows what load the server was sized for"}
  ],
  "derived": [
    {"id": "d_clock", "slot": "limits", "from": ["pd_clock", "p_clock"],
     "text": "Set every collector to the same time zone as the central server before it sends logs."}
  ],
  "diagram": {"items": [], "edges": []}
}
```

A complete one is in `example/factsheet.json`.

## Facts

- `slot`: a slot id from `slots.json`; `internal` for facts that never reach the draft; `product` for product documentation.
- `kind`:
  - `technical`: what was built, configured, found or fixed at this customer.
  - `product`: how the product behaves, from public help pages or release notes. Explains and supports; never written as something that happened at this customer.
  - `delivery`: dates, scheduling, sign-off, who was late, project management. Always `internal`.
  - `commercial`: price, licences, deal size, renewals, reasons that are about cost, account status. Always `internal`.
  - `personal`: names, emails, phone numbers, hostnames and share names. Always `internal`.
- `status`:
  - `confirmed`: stated in a source as true or done; the value must appear word for word in its quote (for a figure, every number in it).
  - `approximate`: someone gave a rough figure; written as "about".
  - `missing`: not in any source after following `reference/sources.md`. Needs `searched`, `ask` (`onboarding engineer`, `customer` or `presales`) and `enriches`. Never appears in the draft; it goes on the reviewer sheet.
  - `not_applicable`: the sources show it does not exist here (a single server has no HA). Needs a quote. Written as a plain statement of fact.
  - `requested`: a change someone asked for, recommended or planned ("we need to increase memory", "please upgrade", "we're planning to add a second server"), with no later record that it was done. Needs a quote and `ask` (who can confirm it). Never in the draft; it goes on the reviewer sheet as requested, not confirmed.
  - `conflict`: two sources give different values for the same thing at the same point. Use `values: [{"value", "source"}]`. Never in the draft until resolved. Read sources in date order first: a later, more specific account is not a conflict.
- `source`: `doc` is a file in `sources/`, `locator` says where in it, `quote` is copied verbatim and is a whole sentence. Never quote a file marked "previews only, not quotable": the end of a sentence is often the part that changes its meaning. For screenshots and recordings the quote is a transcription and `transcribed: true` is set.
- Decisions (`slot: decisions`) need `reason` with its own `reason_source`. Problems (`slot: problems`) need `cause` and `fix`, each with `cause_source` and `fix_source`.
- Requests are not facts. When the quote for a value asks for, recommends or plans a change, a `confirmed` fact needs `done_source`: a quote from the record that shows it was done, from the person who did it ("The server now has 64 GB") or a later record showing the new state. A problem's fix quoted from a plan needs `fix_done_source` the same way. Without one, the fact is `requested`. check_factsheet.py looks for the wording of requests and plans in the quote and in the sentence just before it, and fails the fact until one of the two is done. When the wording is there but the fact is a state, not a change ("please confirm the count: 6", answered with the count), add `not_a_request` with one line saying why; every such line is listed for the reviewer. The script cannot catch every wording, so judge each change yourself as well.
- A problem whose cause the source gives as a guess carries `cause_status: "suspected"` and is written as suspected in the draft.
- A value that is a figure needs a `unit`.
- `case.mask_terms`: every string that must not appear in a masked draft (customer name, domain, site names, staff names).

## Derived explanations

A sentence that connects facts already in the sheet without adding a new one: why a problem will recur elsewhere, what a limit is, how two platforms differ. `from` names the fact ids it uses. The script checks that they exist, can be used, and contain every number in the text. It cannot check that the reasoning holds; every derived entry is listed on the reviewer sheet for a person to judge. A derived entry fills its slot, so it can carry Where this design fits on its own.

## Diagram

`diagram` lists the boxes (`title`, `sub`) and the labelled `edges` between them. The draft carries it as a Mermaid flowchart. Numbers in it count as fact sheet values, so they must match the facts.
