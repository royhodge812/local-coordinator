import sys
sys.path.insert(0, '/home/muse/m3')
from m3_ask import retrieve, authority_owed, numbers_scrub, authority_passage

owed, disp = authority_owed()
print("authority owed:", owed, disp)
assert owed == 4240.0, "authority owed should be 4240.0"

q = "What are the top Hotel Brendle numbers right now? Bank balance, what is owed, what is due by December 15?"
picked, terms = retrieve(q)
auth = authority_passage()
print("authority passages:", len(auth))

def hits(passages):
    n = 0
    lines = []
    for s, b in passages:
        for line in b.splitlines():
            if '4,761' in line:
                n += 1
                lines.append((s, line.strip()[:200]))
    return n, lines

raw_n, raw_lines = hits(picked)
print("raw passages with 4,761.38 lines:", raw_n)
scrubbed = [(s, numbers_scrub(b, owed)) for s, b in picked]
scrubbed = [(s, b) for s, b in scrubbed if b]
scr_n, scr_lines = hits(scrubbed)
print("after scrub:", scr_n)
for s, line in scr_lines:
    print("  surviving:", line)
# The 'bills owed $4,761.38' line must be gone
for s, b in scrubbed:
    for line in b.splitlines():
        assert 'bills owed $4,761' not in line.lower(), "bills-owed line survived scrub!"
print("bills-owed line dropped: True")
# The authority passage itself must survive intact
full = auth + scrubbed
auth_n, _ = hits(auth)
print("authority passage 4,761 lines (expected, it labels it Bills):", auth_n)
