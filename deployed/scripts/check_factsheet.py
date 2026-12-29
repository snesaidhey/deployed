#!/usr/bin/env python3
"""Check a fact sheet against the source files it quotes, then report coverage, level and floor.

Usage: python3 check_factsheet.py factsheet.json sources_dir [slots.json]

Fails (exit 1) when:
  - a field, slot, kind or status is not one the schema allows
  - a non-technical fact sits in a draft slot (only 'internal' may hold delivery, commercial, personal)
  - a quote is not found verbatim in the named source file (whitespace and case ignored), or is not a whole sentence
  - a sentence that connects facts relies on a problem whose cause is only suspected
  - a confirmed value does not appear in its own quote
  - a number has no unit
  - a conflict has fewer than two differing values
  - a decision has no reason, or a problem has no cause or no fix, each with its own quote
  - a missing fact does not say where it was searched for, or who to ask
  - a quote comes from a file marked "previews only, not quotable" on its first line
  - a confirmed fact, cause or fix is quoted from a request, recommendation or plan ("we need to",
    "please increase", "we are planning to", "I will") with no done_source showing it was done;
    such a fact is status 'requested' and goes to the reviewer sheet, never the draft
Prints: per-slot coverage, the level (full, minimum or below minimum), the floor label,
and the facts that rest on transcriptions, for the reviewer sheet.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = {"technical", "product", "delivery", "commercial", "personal"}
STATUSES = {"confirmed", "approximate", "missing", "not_applicable", "conflict", "requested"}
PREVIEW_MARK = "previews only, not quotable"
# a sentence that asks for, recommends or plans a change says nothing about whether it was made
INTENT = re.compile(r"\b(we need to|you need to|need to|needs to|please(?! find)|kindly|request|recommend|we are planning|we're planning|planning to|plan to|"
                    r"we will|i will|we'll|i'll|would like to|going to|can you|could you|shall we|intend to|let me know once)\b")
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def norm(s):
    return re.sub(r"\s+", " ", str(s)).strip().lower()


HEDGES = ("could be", "likely", "appears", "appear to", "may be", "might", "possibly", "suspected", "seems", "probably")
LEFT_EDGE = set(".?!;:]|)\u00b6")
RIGHT_EDGE = set(".?!;\u00b6")


def whole_sentence(quote, text):
    """True when the quote starts and ends on sentence edges in the source (line breaks count as edges)."""
    q = norm(quote)
    start = 0
    while True:
        i = text.find(q, start)
        if i < 0:
            return False
        before = text[:i].rstrip()
        after = text[i + len(q):].lstrip()
        left_ok = not before or before[-1] in LEFT_EDGE or q[0] in "[(\u00b6"
        right_ok = q[-1] in RIGHT_EDGE or not after or after[0] in RIGHT_EDGE
        if left_ok and right_ok:
            return True
        start = i + 1


def suspected(f):
    """A problem cause stated as a guess in its source."""
    q = (f.get("cause_source") or {}).get("quote", "") + " " + str(f.get("cause", ""))
    return f.get("cause_status") == "suspected" or any(h in q.lower() for h in HEDGES)


PREVIEWS = set()


def load_sources(folder):
    out = {}
    for name in os.listdir(folder):
        p = os.path.join(folder, name)
        if os.path.isfile(p):
            try:
                raw = open(p, encoding="utf-8", errors="replace").read()
                if PREVIEW_MARK in raw.split("\n", 1)[0].lower():
                    PREVIEWS.add(name)
                out[name] = norm(raw.replace("\n", " \u00b6 "))   # keep line breaks as sentence edges
            except OSError:
                pass
    return out


def check_quote(src, sources, where, errors):
    if not isinstance(src, dict) or not src.get("doc") or not src.get("quote"):
        errors.append(f"{where}: needs a source with doc and quote")
        return None
    text = sources.get(src["doc"])
    if text is None:
        errors.append(f"{where}: source file '{src['doc']}' is not in the sources folder")
        return None
    if src["doc"] in PREVIEWS:
        errors.append(f"{where}: {src['doc']} is marked as previews only; save the full message "
                      "as its own source file and quote that")
        return None
    if norm(src["quote"]) not in text:
        errors.append(f"{where}: quote not found in {src['doc']}: \"{src['quote'][:80]}\"")
        return None
    if not whole_sentence(src["quote"], text):
        errors.append(f"{where}: quote must be a whole sentence from {src['doc']}, so nothing that qualifies it is cut off: "
                      f"\"{src['quote'][:80]}\"")
    return norm(src["quote"])


def sentence_before(quote, text):
    """Text in the same paragraph just before the quote: the start of its own sentence and the sentence before that."""
    q = norm(quote)
    i = text.find(q) if q else -1
    if i <= 0:
        return ""
    head = text[:i].rstrip()
    head = head.split("\u00b6")[-1]
    parts = [x for x in re.split(r"(?<=[.?!;])\s+", head.strip()) if x]
    # the start of the quote's own sentence, if the quote begins mid-sentence, plus the whole sentence before it
    return " ".join(parts[-2:])


def filled(f):
    return f.get("status") in ("confirmed", "approximate")


def assess(fs, sk):
    """Coverage per slot, level and unmet floor rules. Shared with check_draft.py."""
    facts = fs.get("facts", [])
    slot_level = {s["id"]: s["level"] for p in sk["parts"] for s in p["slots"]}
    by_slot = {}
    for f in facts:
        by_slot.setdefault(f.get("slot"), []).append(f)
    derived_slots = {d.get("slot") for d in fs.get("derived", [])}
    coverage = {}
    for sid in slot_level:
        fl = by_slot.get(sid, [])
        if any(filled(f) for f in fl) or sid in derived_slots:
            coverage[sid] = "filled"
        elif any(f.get("status") == "not_applicable" for f in fl):
            coverage[sid] = "not part of this deployment"
        elif any(f.get("status") == "conflict" for f in fl):
            coverage[sid] = "conflict"
        else:
            coverage[sid] = "missing"
    exempt = {s["id"] for p in sk["parts"] if p.get("exempt") for s in p["slots"]}
    done = lambda sid: coverage[sid] in ("filled", "not part of this deployment") or sid in exempt
    minimum = all(done(s) for s, l in slot_level.items() if l == "minimum")
    full = minimum and all(done(s) for s, l in slot_level.items() if l == "full")
    level = "full" if full else ("minimum" if minimum else "below minimum")

    # floor
    floor_fail = []
    for rule in sk["floor"]:
        fl = [f for f in by_slot.get(rule["slot"], []) if filled(f)]
        ok = {"unit": any(f.get("unit") for f in fl),
              "value": any(f.get("value") for f in fl),
              "reason": any(f.get("reason") for f in fl),
              "cause_and_fix": any(f.get("cause") and f.get("fix") for f in fl)}[rule["needs"]]
        if not ok:
            floor_fail.append(rule["why"])
    return coverage, level, floor_fail, exempt, by_slot


def main(fs_path, src_dir, slots_path):
    fs = json.load(open(fs_path))
    sk = json.load(open(slots_path))
    sources = load_sources(src_dir)
    slot_level = {s["id"]: s["level"] for p in sk["parts"] for s in p["slots"]}
    errors, transcribed, not_requests = [], [], []
    facts = fs.get("facts", [])
    ids = [f.get("id") for f in facts]
    for d in {i for i in ids if ids.count(i) > 1}:
        errors.append(f"Duplicate fact id '{d}'")

    for f in facts:
        w = f"Fact '{f.get('id', '?')}'"
        slot, kind, status = f.get("slot"), f.get("kind"), f.get("status")
        if slot not in slot_level and slot not in ("internal", "product"):
            errors.append(f"{w}: unknown slot '{slot}'")
        if kind not in KINDS:
            errors.append(f"{w}: kind must be one of {sorted(KINDS)}")
        if status not in STATUSES:
            errors.append(f"{w}: status must be one of {sorted(STATUSES)}")
        if kind in ("delivery", "commercial", "personal") and slot != "internal":
            errors.append(f"{w}: a {kind} fact must sit in slot 'internal', never in the draft")
        if (kind == "product") != (slot == "product"):
            errors.append(f"{w}: product documentation facts use kind 'product' and slot 'product', and only those")
        if status == "conflict":
            vals = f.get("values", [])
            if len(vals) < 2 or len({norm(v.get("value")) for v in vals}) < 2:
                errors.append(f"{w}: a conflict needs at least two differing values, each with a source")
            for k, v in enumerate(vals):
                check_quote(v.get("source"), sources, f"{w} value {k + 1}", errors)
            continue
        if status == "missing":
            # a gap is real only after the source check in reference/sources.md
            if not f.get("searched"):
                errors.append(f"{w}: missing, but 'searched' does not list where it was looked for "
                              "(follow reference/sources.md first)")
            if f.get("ask") not in ("onboarding engineer", "customer", "presales"):
                errors.append(f"{w}: missing facts need 'ask': onboarding engineer, customer or presales")
            if not f.get("enriches"):
                errors.append(f"{w}: missing facts need 'enriches': what the draft gains once it is answered")
            continue
        if status == "requested":
            # asked for or planned, with no record that it was done: reviewer sheet only
            check_quote(f.get("source"), sources, w, errors)
            if not f.get("ask"):
                errors.append(f"{w}: a requested fact needs 'ask': who can confirm whether it was done")
            continue
        q = check_quote(f.get("source"), sources, w, errors)
        if filled(f) and slot not in ("internal", "product"):
            parts = [("value", f.get("source"))]
            if slot == "problems":
                parts.append(("fix", f.get("fix_source")))
            for label, src in parts:
                qt = norm((src or {}).get("quote", ""))
                # the request often sits in the sentence just before the figure ("We need to increase memory ... RAM : 100GB RAM")
                ctx = qt + " " + sentence_before((src or {}).get("quote", ""), sources.get((src or {}).get("doc"), ""))
                if INTENT.search(ctx) and f.get("not_a_request"):
                    not_requests.append(f"{f.get('id')}: {f['not_a_request']}")
                elif INTENT.search(ctx):
                    done = f.get("done_source") if label == "value" else f.get("fix_done_source")
                    if not done:
                        key = "done_source" if label == "value" else "fix_done_source"
                        errors.append(f"{w}: the {label} is quoted from a request or a plan (\"{qt[:70]}\"); add '{key}' "
                                      "quoting the record that shows it was done, set status 'requested', or, when the fact describes "
                                      "a state rather than a change (a count the customer gave), add 'not_a_request' saying why")
                    else:
                        check_quote(done, sources, f"{w} {label} done", errors)
        if f.get("source", {}).get("transcribed"):
            transcribed.append(f.get("id"))
        val = str(f.get("value", ""))
        if status == "confirmed" and q is not None and val and norm(val) not in q:
            nums = [n.replace(",", "") for n in NUM.findall(val)]
            qn = {n.replace(",", "") for n in NUM.findall(q)}
            if not nums or not all(n in qn for n in nums):
                errors.append(f"{w}: value '{val}' does not appear in its own quote")
        # a unit is needed when the value is a figure ("648", "about 650", "1.5"), not when a name contains digits ("Microsoft 365")
        if re.fullmatch(r"(about |~)?[\d,.]+(\s*(-|to)\s*[\d,.]+)?", val.strip().lower()) and not f.get("unit") \
                and status in ("confirmed", "approximate"):
            errors.append(f"{w}: the number '{val}' needs a unit")
        if slot == "decisions" and filled(f):
            if not f.get("reason"):
                errors.append(f"{w}: a decision needs its reason")
            elif not f.get("reason_source"):
                errors.append(f"{w}: the reason needs its own quote in 'reason_source', like a problem's cause and fix")
            else:
                check_quote(f["reason_source"], sources, f"{w} reason", errors)
        if slot == "problems" and filled(f):
            for part in ("cause", "fix"):
                if not f.get(part):
                    errors.append(f"{w}: a problem needs its {part}")
                elif not f.get(f"{part}_source"):
                    errors.append(f"{w}: the {part} needs its own quote in '{part}_source'")
                else:
                    check_quote(f[f"{part}_source"], sources, f"{w} {part}", errors)

    # derived explanations: built only from facts already in the sheet
    byid = {f.get("id"): f for f in facts}
    usable_status = ("confirmed", "approximate", "not_applicable")
    for d in fs.get("derived", []):
        w = f"Derived '{d.get('id', '?')}'"
        if d.get("slot") not in slot_level:
            errors.append(f"{w}: unknown slot '{d.get('slot')}'")
        if not d.get("text"):
            errors.append(f"{w}: needs its text")
        if not d.get("from"):
            errors.append(f"{w}: needs 'from', the fact ids it is built from")
            continue
        pool = []
        for i in d["from"]:
            f = byid.get(i)
            if f is None:
                errors.append(f"{w}: refers to unknown fact '{i}'")
            elif f.get("status") not in usable_status or f.get("kind") in ("delivery", "commercial", "personal"):
                errors.append(f"{w}: fact '{i}' is {f.get('status')}/{f.get('kind')} and cannot support an explanation")
            elif f.get("slot") == "problems" and suspected(f):
                errors.append(f"{w}: fact '{i}' has a suspected cause (its source says \"could be\", \"likely\" or similar), "
                              "so it cannot support a sentence that connects facts")
            else:
                pool += [str(f.get(k, "")) for k in ("value", "unit", "reason", "cause", "fix")]
                for k in ("source", "cause_source", "fix_source", "reason_source"):
                    if isinstance(f.get(k), dict):
                        pool.append(f[k].get("quote", ""))
        have = {n.replace(",", "") for t in pool for n in NUM.findall(t)}
        extra = [n for n in NUM.findall(d.get("text", "")) if n.replace(",", "") not in have]
        if extra:
            errors.append(f"{w}: numbers not in the facts it names: {', '.join(extra)}")

    coverage, level, floor_fail, exempt, by_slot = assess(fs, sk)
    label = sk["labels"]["fail"] if (floor_fail or errors) else sk["labels"]["pass"]

    print("COVERAGE")
    for sid, st in coverage.items():
        if sid not in exempt:
            print(f"  {sid:<16} {slot_level[sid]:<8} {st}")
    print(f"LEVEL: {level}")
    print(f"READY: {label}")
    for w in floor_fail:
        print(f"  missing for prospects: {w}")
    conflicts = [f["id"] for f in facts if f.get("status") == "conflict"]
    internal = [f["id"] for f in facts if f.get("slot") == "internal"]
    if conflicts:
        print("REVIEWER: conflicts to resolve: " + ", ".join(conflicts))
    if internal:
        print("REVIEWER: held back from the draft: " + ", ".join(internal))
    sus = [f["id"] for f in facts if f.get("slot") == "problems" and filled(f) and suspected(f)]
    if sus:
        print("REVIEWER: suspected causes, to be written as suspected in the draft: " + ", ".join(sus))
    if fs.get("derived"):
        print("REVIEWER: derived explanations to judge: " + ", ".join(d.get("id", "?") for d in fs["derived"]))
    if not_requests:
        print("REVIEWER: quotes that read like a request but were marked as statements, to confirm: " + "; ".join(not_requests))
    reqs = [f for f in facts if f.get("status") == "requested"]
    if reqs:
        print("REQUESTED, NOT CONFIRMED (reviewer sheet only, never in the draft)")
        for f in reqs:
            print(f"  {f.get('field')}: {f.get('value')} | ask: {f.get('ask')}")
    gaps = [f for f in facts if f.get("status") == "missing"]
    if gaps:
        print("GAPS (reviewer sheet only, never in the draft)")
        for f in gaps:
            print(f"  {f.get('field')} | ask: {f.get('ask')} | enriches: {f.get('enriches')}")
    if transcribed:
        print("REVIEWER: facts resting on a transcription: " + ", ".join(transcribed))
    if errors:
        print("NEEDS ATTENTION")
        for e in errors:
            print(" - " + e)
        sys.exit(1)
    print("PASS: every quote is in its source and every fact is well formed.")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "..", "schema", "slots.json"))
