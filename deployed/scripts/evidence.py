#!/usr/bin/env python3
"""Build the evidence pack for the second read.

Usage: python3 evidence.py factsheet.json sources_dir draft.md [out.md]

Picks every draft sentence that claims a cause, a pattern or an order (words such as same, both,
already, before, because, root, not peculiar), every sentence that repeats a connecting sentence
from the fact sheet, and every problem and result row. For each, it lists the source sentences that mention the
same numbers or the same named parts, in date order where the source carries dates ("[2026-03-12]").
A fresh reader judges each claim against only these lines (reference/second-read.md), and the
results go at the top of the reviewer sheet.
"""
import json, os, re, sys

RISKY = ["same", "both", "already", "before", "after", "then", "because", "root", "caused", "led to",
         "which is why", "not peculiar", "always", "never", "every", "each time", "again", "first", "later",
         "so that", "therefore", "as a result", "pattern", "typical", "common"]
NUM = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")
DATE = re.compile(r"^\[(\d{4}-\d{2}-\d{2})")
COMMON = set("""about above after again against their there these those which while where would could should
other being because before between under until within without through during every after first later
plus problem problems source sources server servers configured configuration using customer""".split())


def words(s):
    return {w for w in re.findall(r"[a-z][a-z0-9-]{4,}", s.lower()) if w not in COMMON}


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 12]


def source_lines(folder):
    out = []
    for name in sorted(os.listdir(folder)):
        p = os.path.join(folder, name)
        if not os.path.isfile(p):
            continue
        with open(p, encoding="utf-8", errors="replace") as fh:
            if "previews only, not quotable" in fh.readline().lower():
                continue                       # cut-off previews are not evidence
        fallback = ""                          # a record dated only on its first line still sorts by date
        for line in open(p, encoding="utf-8", errors="replace"):
            if line.startswith("Source:"):
                d = re.search(r"\d{4}-\d{2}-\d{2}", line)
                fallback = d.group(0) if d else ""
                continue
            m = DATE.match(line.strip())
            date = m.group(1) if m else fallback
            for s in sentences(line):
                out.append((date, name, s))
    return out


def draft_claims(md, fs):
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    claims = []
    part, fenced = "", False
    for line in md.splitlines():
        if line.startswith("```"):          # the diagram is not prose
            fenced = not fenced
            continue
        if fenced:
            continue
        if line.startswith("## "):
            part = line[3:].strip()
            continue
        if part in ("Sources", "Related documents") or not line.strip() or line.startswith(("#", "!")):
            continue
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if part.startswith(("Problems", "Results")) and len(cells) >= 3 and not set(cells[0]) <= set("-") and cells[0] not in ("Problem", "Measure"):
                claims.append((part, " | ".join(cells)))
            continue
        for s in sentences(line):
            low = s.lower()
            if any(re.search(r"\b" + re.escape(w) + r"\b", low) for w in RISKY):
                claims.append((part, s))
            elif any(d.get("text", "")[:40].lower() in low for d in fs.get("derived", [])):
                claims.append((part, s))
    return claims


def names(fs):
    out = set()
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "title" and isinstance(v, str):
                    out.add(v)
                elif isinstance(v, (dict, list)):
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(fs.get("diagram", {}))
    return {n for n in out if len(n) > 3}


def main(fs_path, src_dir, md_path, out_path):
    fs = json.load(open(fs_path))
    lines = source_lines(src_dir)
    parts = names(fs)
    df = {}
    for _, _, s in lines:
        for w in words(s):
            df[w] = df.get(w, 0) + 1
    out = ["# Evidence pack for the second read", "",
           "Each claim from the draft is followed by the source sentences about the same numbers or parts, "
           "oldest first. Judge the claim only against these lines.", ""]
    for n, (part, claim) in enumerate(draft_claims(open(md_path, encoding="utf-8").read(), fs), 1):
        nums = {x.replace(",", "") for x in NUM.findall(claim) if len(x) > 1}
        named = {p for p in parts if p.lower() in claim.lower()}
        hits = []
        for date, doc, s in lines:
            sn = {x.replace(",", "") for x in NUM.findall(s)}
            shared = words(claim) & words(s)
            rare = {w for w in shared if df.get(w, 0) <= 3}        # a word few sources use (a site name, a setting) is strong evidence
            score = (4 * len(nums & sn) + 2 * sum(1 for p in named if p.lower() in s.lower())
                     + 3 * len(rare) + (len(shared - rare) if len(shared) >= 2 else 0))
            if score:
                hits.append((score + (100 if nums & sn else 0), date, doc, s))   # every line sharing a number stays in
        hits = sorted(hits, key=lambda h: -h[0])[:14]
        hits.sort(key=lambda h: (h[1] or "9999", h[2]))
        out += [f"## Claim {n} ({part})", "", f"> {claim}", ""]
        if not hits:
            out += ["No source sentence mentions the same numbers or parts. Treat the claim as unsupported.", ""]
        for _, date, doc, s in hits:
            out.append(f"- [{date or 'undated'}] {doc}: {s}")
        out += ["", "Verdict: holds / does not hold / partly. Reason:", ""]
    open(out_path, "w", encoding="utf-8").write("\n".join(out))
    print(f"Wrote {out_path} with {n if 'n' in dir() else 0} claims")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "evidence.md")
