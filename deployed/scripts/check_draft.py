#!/usr/bin/env python3
"""Check a drafted technical case study against its fact sheet.

Usage: python3 check_draft.py factsheet.json draft.md [slots.json]

Fails (exit 1) on:
  - headings dropped, renamed or out of order against the skeleton
  - gap wording ("to come from", "TBC") anywhere in the draft; a part or slot present with nothing in the fact sheet, or missing when it has facts; a part without a lede paragraph
  - a number in the draft that is not in a technical fact or the diagram
  - a held-back (internal) or requested-but-unconfirmed fact's text appearing in the draft
  - commercial, delivery or out-of-scope terms; email addresses or phone numbers
  - a suspected cause written without a word that marks it as a guess
  - in a masked case, any mask term (customer name, domain, staff names)
  - unsupported evaluative claims ("seamless", "complete visibility" ...)
  - a paragraph or table in the body that carries no fact from the fact sheet
  - the skill's own terms (quality floor, fact sheet, internal draft) or framing phrases (at a glance, at the centre of)
Warns (does not fail) when a figure appears in three or more separate paragraphs or tables of the body.
Summary is left out of the repetition count.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from check_factsheet import assess, norm, filled, suspected, HEDGES  # noqa: E402

NUM = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"(?:\+\d{1,3}[\s-]?)?(?:\(?\d{2,5}\)?[\s-]?){2,}\d{3,4}\b")
COMMERCIAL = ["price", "pricing", "priced", "cheaper", "discount", "licence renewal", "license renewal", "contract renewal", "renewal date", "licence cost", "license cost",
              "quotation", "bill of materials", "per-user cost", "competitive pricing", "roi"]
DELIVERY = ["delay", "delayed", "slipped", "slippage", "overran", "overrun", "behind schedule", "was escalated",
            "escalated to", "postponed", "rescheduled", "missed the deadline"]
OUT_OF_SCOPE = ["fedramp", "fips", "pentest", "penetration test", "vapt", "soc 2", "vendor-risk questionnaire", "cert-in"]
INTERNAL = ["quality floor", "fact sheet", "reviewer sheet", "internal draft", "customer-facing", "ready to send to prospects",
            "derived explanation", "slot"]
FRAMING = ["at a glance", "at the centre of", "at the center of", "at the heart of", "comes straight from", "it is worth noting",
           "worth noting", "it is important to note", "in a nutshell", "plays a crucial role", "the key takeaway"]
EVALUATIVE = ["seamless", "seamlessly", "robust", "complete visibility", "full visibility", "enhanced security",
              "world-class", "best-in-class", "cutting-edge", "state-of-the-art", "effortless", "effortlessly",
              "unparalleled", "game-changing", "holistic", "peace of mind", "streamlined", "significantly improved",
              "greatly improved", "comprehensive visibility", "end-to-end visibility"]

GUESS = tuple(HEDGES) + ("could", "may", "perhaps", "suspect", "suspects", "thought to", "not confirmed")
HEDGE_WORDS = set(" ".join(GUESS).split()) | {"most", "with", "that", "when", "this", "from"}


def strip(md):
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    md = re.sub(r"\]\([^)]*\)", "]", md)          # link targets
    md = re.sub(r"!\[[^\]]*\]", "", md)            # image alt text
    return md


def sections(md):
    """Split into (part, sub, text) blocks in document order."""
    out, part, sub, buf = [], None, None, []
    for line in md.splitlines():
        m2, m3 = re.match(r"^## (.+?)\s*$", line), re.match(r"^### (.+?)\s*$", line)
        if m2 or m3:
            if part is not None:
                out.append((part, sub, "\n".join(buf)))
            buf = []
            if m2:
                part, sub = m2.group(1), None
            else:
                sub = m3.group(1)
            continue
        if part is not None:
            buf.append(line)
    if part is not None:
        out.append((part, sub, "\n".join(buf)))
    return out


def blocks(text):
    """Paragraphs and tables. A table counts as one block."""
    return [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]


def has_term(text, term):
    return re.search(r"(?<![\w-])" + re.escape(term) + r"(?![\w-])", text) is not None


def main(fs_path, md_path, slots_path):
    fs, sk = json.load(open(fs_path)), json.load(open(slots_path))
    raw = open(md_path, encoding="utf-8").read()
    md = strip(raw)
    low = md.lower()
    errors, warnings = [], []
    marks = sk["markers"]
    facts = fs.get("facts", [])
    tech = [f for f in facts if f.get("kind") in ("technical", "product") and f.get("slot") != "internal"]
    internal = [f for f in facts if f.get("slot") == "internal" or f.get("kind") not in ("technical", "product")
                or f.get("status") == "requested"]   # asked for or planned, never shown as done

    # known values
    def strings(o):
        if isinstance(o, dict):
            for v in o.values():
                yield from strings(v)
        elif isinstance(o, list):
            for v in o:
                yield from strings(v)
        elif o is not None:
            yield str(o)
    usable = [f for f in tech if f.get("status") in ("confirmed", "approximate", "not_applicable")]
    known_text = []
    for f in usable:
        known_text += [f.get("value", ""), f.get("unit", ""), f.get("reason", ""), f.get("cause", ""), f.get("fix", "")]
    known_text += [d.get("text", "") for d in fs.get("derived", [])]
    arch = fs.get("architecture", {})
    known_text += list(strings(arch))
    # from the diagram spec, only the words a reader sees (titles, subtitles, labels), never layout keys
    def visible(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("title", "sub", "label", "badge") and isinstance(v, str):
                    yield v
                elif isinstance(v, (dict, list)):
                    yield from visible(v)
        elif isinstance(o, list):
            for v in o:
                yield from visible(v)
    known_text += list(visible(fs.get("diagram", {})))
    known_nums = {n.replace(",", "") for s in known_text for n in NUM.findall(s)}
    anchors = {norm(s) for s in known_text if len(norm(s)) >= 3 and not NUM.fullmatch(norm(s))}
    anchors |= {norm(c.get("name", "")) for c in arch.get("components", []) if c.get("name")}

    # 1. headings: fixed wording and order; a part or slot with nothing in it is left out, never marked
    coverage, level, floor_fail, exempt, _ = assess(fs, sk)
    present = lambda sid: sid in exempt or coverage.get(sid) in ("filled", "not part of this deployment")
    expected = []
    for p in sk["parts"]:
        live = [s for s in p["slots"] if present(s["id"])]
        if not live:
            continue
        expected.append(("##", p["heading"]))
        for s in live:
            if s["heading"]:
                expected.append(("###", s["heading"]))
    found = [("##" if l.startswith("## ") else "###", l.split(" ", 1)[1].strip())
             for l in md.splitlines() if re.match(r"^#{2,3} ", l)]
    if found != expected:
        miss = [h for _, h in expected if h not in [x for _, x in found]]
        extra = [h for _, h in found if h not in [x for _, x in expected]]
        msg = "Headings do not match the skeleton for this fact sheet."
        if miss:
            msg += " Missing: " + "; ".join(miss) + "."
        if extra:
            msg += " Should not be here (nothing in the fact sheet, or not in the skeleton): " + "; ".join(extra) + "."
        if not miss and not extra:
            msg += " They are out of order."
        errors.append(msg)

    secs = sections(md)
    sec_text = {}
    for part, sub, text in secs:
        sec_text.setdefault((part, sub), "")
        sec_text[(part, sub)] += "\n" + text

    # 2. gaps live on the reviewer sheet, never in the draft
    for phrase in ("to come from", "to be confirmed", "tbc", "not recorded", "information unavailable"):
        if has_term(low, phrase):
            errors.append(f"Gap wording in the draft (\"{phrase}\"): gaps go on the reviewer sheet only")
    # every part opens with a lede paragraph before any table, image or sub-heading
    exempt_heads = {p["heading"] for p in sk["parts"] if p.get("exempt")}
    seen = set()
    for part, sub, text in secs:
        if part in seen or part in exempt_heads:
            continue
        seen.add(part)
        first = (blocks(text) or [""])[0]
        if sub is not None or not first or first.startswith(("|", "!")):
            errors.append(f"'{part}' does not open with a lede paragraph")

    # 3. numbers trace
    exempt_parts = {x["heading"] for x in sk["parts"] if x.get("exempt")}
    head = md.split("\n## ", 1)[0]                     # title line(s) before the first part
    traced = head + "\n" + "\n".join(t for p, _, t in sections(md) if p not in exempt_parts)
    # source citations (ticket numbers, dates) in Related documents and Sources are exempt
    stray = sorted({n.replace(",", "") for n in NUM.findall(traced)} - known_nums, key=lambda x: float(x))
    if stray:
        errors.append("Numbers not in any technical fact or the diagram: " + ", ".join(stray))

    # 4. internal facts leaking
    for f in internal:
        for key in ("value", "reason", "cause", "fix"):
            v = norm(f.get(key, ""))
            if len(v) >= 4 and not NUM.fullmatch(v) and v in low:
                errors.append(f"Held-back fact '{f.get('id')}' ({f.get('kind')}) appears in the draft: \"{f.get(key)}\"")

    # 4b. a guessed cause must still read as a guess, wherever the draft states it
    content = lambda s: {w for w in re.findall(r"[a-z]{4,}", s.lower())} - HEDGE_WORDS
    for f in facts:
        if f.get("slot") != "problems" or not filled(f) or not suspected(f):
            continue
        cause = content(str(f.get("cause", "")))
        for line in md.splitlines():
            units = line.strip("|").split("|") if line.startswith("|") else re.split(r"(?<=[.!?;])\s+", line)
            for u in units:
                if cause and len(cause & content(u)) >= 0.6 * len(cause) and not any(has_term(u.lower(), h) for h in GUESS):
                    errors.append(f"The cause of '{f.get('id')}' is only suspected, but the draft states it as fact: \"{u.strip()[:90]}\"")

    # 5. banned terms and personal data
    for name, terms in (("Commercial", COMMERCIAL), ("Delivery", DELIVERY), ("Out-of-scope", OUT_OF_SCOPE),
                        ("Unsupported evaluative", EVALUATIVE)):
        hits = [t for t in terms if has_term(low, t)]
        if hits:
            errors.append(f"{name} terms: " + ", ".join(hits))
    if EMAIL.search(md):
        errors.append("Email address in the draft: " + ", ".join(sorted(set(EMAIL.findall(md)))))
    phones = [p for p in PHONE.findall(md) if len(re.sub(r"\D", "", p)) >= 10]
    if phones:
        errors.append("Possible phone number in the draft: " + ", ".join(phones))
    case = fs.get("case", {})
    if case.get("masked"):
        terms = [t for t in case.get("mask_terms", []) if t and norm(t) in low]
        if terms:
            errors.append("Masked case, but these appear: " + ", ".join(terms))
        if not case.get("mask_terms"):
            errors.append("Masked case with no mask_terms in the fact sheet")

    # 6. specificity per block
    summary = {p["heading"] for p in sk["parts"] if p.get("summary")}
    skip = {p["heading"] for p in sk["parts"] if p.get("exempt")}
    total, loose = 0, []
    for part, sub, text in secs:
        if part in skip:
            continue
        for b in blocks(text):
            bl = norm(b)
            total += 1
            ok = (any(n.replace(",", "") in known_nums for n in NUM.findall(b))
                  or any(a in bl for a in anchors)
                  or (marks.get("not_applicable") and marks["not_applicable"].lower() in bl))
            if not ok:
                loose.append(f"[{part}{' / ' + sub if sub else ''}] {b[:90]}")
    if loose:
        errors.append(f"{len(loose)} of {total} paragraphs or tables carry no fact from the fact sheet (each needs a figure or a value worded as it is there):\n     "
                      + "\n     ".join(loose))

    # 7. readiness lives on the reviewer sheet; the skill's own words and framing phrases never reach the draft
    label = sk["labels"]["fail"] if floor_fail else sk["labels"]["pass"]
    for term in INTERNAL + FRAMING:
        if has_term(low, term):
            errors.append(f"Internal or framing wording in the draft: \"{term}\"")

    # 8. repetition (warning only): a figure in three or more separate paragraphs or tables of the body.
    # Repeats inside one table row or one paragraph are normal (a port in both cause and fix) and are not counted.
    body_blocks = [(p, b.replace(",", "")) for p, s, t in secs if p not in summary and p not in skip for b in blocks(t)]
    # only figures count (values that are numbers), not digits inside names such as "Microsoft 365"
    figure = re.compile(r"(about |~)?[\d,.]+(\s*(-|to)\s*[\d,.]+)?")
    fig_nums = {n.replace(",", "") for f in usable if figure.fullmatch(str(f.get("value", "")).strip().lower())
                for n in NUM.findall(str(f.get("value", "")))}
    for n in sorted(fig_nums, key=float):
        if len(n.replace(".", "")) < 2:
            continue
        pat = re.compile(r"(?<![\w.])" + re.escape(n) + r"(?!\d)")
        hit = [p for p, b in body_blocks if pat.search(b)]
        if len(hit) >= 3:
            warnings.append(f"{n} appears in {len(hit)} separate paragraphs or tables ({', '.join(dict.fromkeys(hit))}). "
                            "Keep it where it does work.")

    print(f"LEVEL: {level}   READY: {label}")
    print(f"SPECIFICITY: {total - len(loose)} of {total} body paragraphs and tables carry a fact")
    for w in warnings:
        print("WARNING: " + w)
    if errors:
        print("NEEDS ATTENTION")
        for e in errors:
            print(" - " + e)
        sys.exit(1)
    print("PASS")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "..", "schema", "slots.json"))
