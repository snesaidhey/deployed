#!/usr/bin/env python3
"""Run the checks on the example, then break it one way at a time and show each check catching it.

Usage: python3 demo.py      (Python 3 only, nothing to install)
Exits 1 if the good example fails or a broken one gets through.
"""
import copy, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS, EX = os.path.join(HERE, "deployed", "scripts"), os.path.join(HERE, "deployed", "example")
SHEET = json.load(open(os.path.join(EX, "factsheet.json"), encoding="utf-8"))
DRAFT = open(os.path.join(EX, "draft.md"), encoding="utf-8").read()


def run(script, sheet, draft):
    with tempfile.TemporaryDirectory() as tmp:
        fs, md = os.path.join(tmp, "factsheet.json"), os.path.join(tmp, "draft.md")
        json.dump(sheet, open(fs, "w", encoding="utf-8"))
        open(md, "w", encoding="utf-8").write(draft)
        second = os.path.join(EX, "sources") if script == "check_factsheet.py" else md
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, script), fs, second], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr


def fact(sheet, fid):
    return next(f for f in sheet["facts"] if f["id"] == fid)


def sheet_with(change):
    s = copy.deepcopy(SHEET)
    change(s)
    return s


def swap(old, new):
    assert old in DRAFT, old
    return DRAFT.replace(old, new, 1)


# (what is wrong, script, fact sheet, draft, words the check must print)
BROKEN = [
    ("A figure nobody recorded: 32 GB becomes 128 GB", "check_draft.py", SHEET, swap("32 GB of memory", "128 GB of memory"), "Numbers not in any technical fact"),
    ("A quote reworded to sound better", "check_factsheet.py",
     sheet_with(lambda s: fact(s, "backup")["source"].update(quote="The database is backed up every hour to the head office NAS.")), DRAFT, "quote not found"),
    ("A quote trimmed to hide that the cause was a guess", "check_factsheet.py",
     sheet_with(lambda s: fact(s, "p_gaps")["cause_source"].update(quote="the branch firewall closing idle connections")), DRAFT, "whole sentence"),
    ("A memory upgrade that was only asked for, claimed as done", "check_factsheet.py",
     sheet_with(lambda s: fact(s, "more_memory").update(status="confirmed")), DRAFT, "quoted from a request or a plan"),
    ("A general lesson built on a suspected cause", "check_factsheet.py",
     sheet_with(lambda s: s["derived"][0].update({"from": ["p_gaps"]})), DRAFT, "suspected cause"),
    ("A guessed cause written as fact in the draft", "check_draft.py", SHEET,
     swap("Possibly the branch firewall closing idle connections; the firewall log was not available", "The branch firewall was closing idle connections"), "only suspected"),
    ("A sales claim", "check_draft.py", SHEET, swap("There is no standby server.", "There is no standby server, and backup is seamless."), "seamless"),
    ("The customer contact's name", "check_draft.py", SHEET, swap("There is no standby server.", "There is no standby server, as Mara Ellison confirmed."), "Held-back fact"),
]


def main():
    ok = True
    print("The example as written")
    for script in ("check_factsheet.py", "check_draft.py"):
        code, out = run(script, SHEET, DRAFT)
        ok &= code == 0
        print(f"  {script}: {'passes' if code == 0 else 'FAILS'}")
        if code:
            print(out)
    print("\nThe same example, broken one way at a time")
    for what, script, sheet, draft, expect in BROKEN:
        code, out = run(script, sheet, draft)
        caught = code == 1 and expect in out
        ok &= caught
        print(f"\n  {what}\n    {'caught' if caught else 'NOT CAUGHT'} by {script}")
        for line in out.splitlines():
            if line.startswith(" - ") and expect in line:
                print("    " + line[3:])
    print("\n" + ("All as expected." if ok else "Something is not as expected."))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
