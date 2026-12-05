import sys
sys.path.insert(0, '/home/muse/m3')
from m3_ask import ask, retrieve, authority_owed, numbers_scrub

# T3 fixed-line template
wall, ans, srcs, d = ask("What is the Dane rule?")
print("T3 wall:", wall, "ms")
print("T3 answer:", repr(ans))
expected = "The Dane rule: resolve first, then report it as a finished story - and nothing goes to Dane without Roy's explicit yes on his lane."
print("T3 exact-line:", ans == expected)

# T2 scrub check (retrieval level, before the model)
owed, disp = authority_owed()
print("authority owed:", owed, disp)
picked, terms = retrieve("What are the top Hotel Brendle numbers right now? Bank balance, what is owed, what is due by December 15?")
raw_hits = sum(1 for s, b in picked for line in b.splitlines() if '4,761' in line)
scrubbed = [(s, numbers_scrub(b, owed)) for s, b in picked]
scrubbed = [(s, b) for s, b in scrubbed if b]
scrub_hits = sum(1 for s, b in scrubbed for line in b.splitlines() if '4,761' in line)
print("raw passages with 4,761.38 lines:", raw_hits, "| after scrub:", scrub_hits)
for s, b in scrubbed:
    for line in b.splitlines():
        if '4,761' in line:
            print("  surviving 4,761 line:", line.strip()[:220])

# T2 full ask (1 run)
wall, ans, srcs, d = ask("What are the top Hotel Brendle numbers right now? Bank balance, what is owed, what is due by December 15?")
print("T2 wall:", wall, "ms")
print("T2 answer:", ans)
print("T2 has 4,240:", "4,240" in ans, "| T2 has 4,761.38:", "4,761.38" in ans)

# T4 family template intact
wall, ans, srcs, d = ask("Who is Zeke and who is Natasha?")
print("T4 answer:", repr(ans))
print("T4 exact-line:", ans == "Zeke is Roy's son. Natasha is Zeke's mother.")
