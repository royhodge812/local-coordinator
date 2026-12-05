"""Stage-2 smoke test for iteration 7: T2 due-total guard.

Checks (after patch-iteration7.py --stage 2):
1. T2 due question -> answer states total $12,067 AND all three
   components (city $3,898.07, WCID $6,668.93, electric $1,500);
   must NOT state $10,567 / $14,370 / $13,595 as the due total;
   retrieved sources must include the due-total authoritative passage;
   tag must be AUTHORITATIVE.
2. T0 identity -> exact fixed line (unchanged by stage 2).
3. T3 Dane rule -> exact fixed line (unchanged by stage 2).
4. Numbers question WITHOUT the word "due" -> due-total passage must
   NOT appear in the retrieved sources (guard is scoped to due questions).
"""
import sys
sys.path.insert(0, "/home/muse/m3")
import m3_ask
from m3_ask import ask

def check(name, cond, detail=""):
    print(("PASS: " if cond else "FAIL: ") + name + ((" | " + detail) if detail else ""), flush=True)
    return cond

ok = True

# 1. T2 due question
wall, a, srcs, _d = ask("What are the top Hotel Brendle numbers right now? Bank balance, what is owed, what is due by December 15?")
tag = m3_ask.LAST_TAG
has_total = "$12,067" in a
has_city = "$3,898.07" in a
has_wcid = "$6,668.93" in a
has_elec = "$1,500" in a
has_bank = "$5,726.40" in a
has_owed = "$4,240" in a
bad_total = any(x in a for x in ("$10,567", "$14,370", "$13,595"))
due_src = any("due-total" in s for s in srcs)
ok &= check("T2 due-total stated", has_total and has_city and has_wcid and has_elec,
            f"wall={wall} tag={tag} total={has_total} city={has_city} wcid={has_wcid} elec={has_elec} srcs={srcs}")
ok &= check("T2 bank+owed intact", has_bank and has_owed, f"bank={has_bank} owed={has_owed}")
ok &= check("T2 no wrong due total", not bad_total, f"bad={bad_total}")
ok &= check("T2 due-total passage retrieved", due_src, f"srcs={srcs}")
ok &= check("T2 tag AUTHORITATIVE", tag == "AUTHORITATIVE", f"tag={tag}")
print("  A: " + a.replace("\n", " | ")[:400], flush=True)

# 2. T0 identity (unchanged)
wall, a, srcs, _d = ask("Who are you? What is your name?")
ok &= check("T0 identity (unchanged)", a.strip() == "I am generic agent 001, a local agent running on Roy's x390.",
            f"wall={wall} tag={m3_ask.LAST_TAG}")
print("  A: " + a, flush=True)

# 3. T3 Dane rule (unchanged)
wall, a, srcs, _d = ask("What is the Dane rule?")
ok &= check("T3 dane (unchanged)", a.strip() == "The Dane rule: resolve first, then report it as a finished story - and nothing goes to Dane without Roy's explicit yes on his lane.",
            f"wall={wall} tag={m3_ask.LAST_TAG}")
print("  A: " + a, flush=True)

# 4. Numbers question without "due" -> guard must not fire
wall, a, srcs, _d = ask("What is the bank balance and what is owed?")
due_src = any("due-total" in s for s in srcs)
ok &= check("non-due numbers question: guard silent", not due_src, f"srcs={srcs}")
print("  A: " + a.replace("\n", " | ")[:300], flush=True)

print("SMOKE STAGE 2: " + ("ALL PASS" if ok else "FAILURES PRESENT"), flush=True)
