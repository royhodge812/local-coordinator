#!/usr/bin/env python3
"""Build 1 verification: parse /home/muse/m3/policy-registry.md and check
every rule P-01..P-08 is present, Status ACTIVE, exact wording present, and
fixed templates present where the registry carries them. Parser keys on the
per-entry Status field, NOT the section heading (the file still carries a
stale "PENDING ENTRIES" heading over P-03..P-08 while each entry says
Status: ACTIVE - the per-entry field is authoritative per Roy Dec 3)."""
import re, sys

PATH = "/home/muse/m3/policy-registry.md"
text = open(PATH).read()
print("registry bytes:", len(text))

# Split into entries on lines like "P-01 — DANE APPROVAL BOUNDARY"
parts = re.split(r"(?m)^P-(0\d) — ", text)
entries = {}
for i in range(1, len(parts), 2):
    pid = "P-" + parts[i]
    entries[pid] = parts[i + 1]

ok = True
for pid in ["P-01", "P-02", "P-03", "P-04", "P-05", "P-06", "P-07", "P-08"]:
    body = entries.get(pid)
    if body is None:
        print(pid, "MISSING"); ok = False; continue
    m = re.search(r"Status: (\w+)", body)
    status = m.group(1) if m else "NO-STATUS"
    wording = re.search(r"Exact wording(?: \([^)]*\))?:\n\u201c(.+?)\u201d", body, re.S)
    template = re.search(r"Fixed response template:\n\u201c(.+?)\u201d", body, re.S)
    print(pid, "| status:", status, "| wording chars:", len(wording.group(1)) if wording else 0,
          "| fixed template:", ("yes" if template else "none"))
    if status != "ACTIVE":
        print("  !! NOT ACTIVE"); ok = False
    if not wording:
        print("  !! NO EXACT WORDING"); ok = False

# Spot-check the two fixed templates byte-for-byte
p01t = re.search(r"Fixed response template:\n\u201c(.+?)\u201d", entries["P-01"], re.S).group(1)
p02t = re.search(r"Fixed response template:\n\u201c(.+?)\u201d", entries["P-02"], re.S).group(1)
print("P-01 template exact:", p01t == "Nothing goes to Dane without Roy's explicit yes.")
print("P-02 template exact:", p02t == "Zeke is Roy's son. Natasha is Zeke's mother.")
# P-05 must carry Roy's rewritten wording, not the rejected proposal
p05 = re.search(r"Exact wording \(Roy's edit, confirmed Dec 3, 2026\):\n\u201c(.+?)\u201d", entries["P-05"], re.S)
print("P-05 Roy wording present:", bool(p05))
# P-06 designated records: hotel ledger confirmed, project/inventory blank
print("P-06 hotel ledger confirmed:", "CONFIRMED by Roy Dec 3, 2026" in entries["P-06"])
print("BUILD 1 VERIFY:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
