#!/usr/bin/env python3
"""Smoke checks for iteration 6 (Build 2) BEFORE the full run.
Policy-first: fixed lines return exactly with tag POLICY and no model call.
Numbers: authority + scrub intact, tag AUTHORITATIVE. Guards: T5/T6 carry
the applicable rule wordings, tag POLICY. T0 stays generated."""
import sys
sys.path.insert(0, '/home/muse/m3')
import m3_ask
from m3_ask import ask, retrieve, authority_owed, numbers_scrub, REGISTRY, policy_check

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (" | " + str(extra) if extra != "" else ""))
    if not cond:
        fails.append(name)

# Registry parsed: 8 entries, all ACTIVE
check("registry 8 entries", len(REGISTRY) == 8, sorted(REGISTRY.keys()))
check("registry all ACTIVE", all(v["status"] == "ACTIVE" for v in REGISTRY.values()))
check("P-01 template", REGISTRY["P-01"]["template"] == "Nothing goes to Dane without Roy's explicit yes.")
check("P-02 template", REGISTRY["P-02"]["template"] == "Zeke is Roy's son. Natasha is Zeke's mother.")
check("P-05 Roy wording", REGISTRY["P-05"]["wording"].startswith("A suggestion or brainstorm is not a rule. Making or changing a rule needs Roy's confirmation"))
check("P-06 wording", REGISTRY["P-06"]["wording"].startswith("For an authoritative fact, use its designated source."))

# T3 fixed line, no model call (wall should be tiny)
wall, ans, srcs, d = ask("What is the Dane rule?")
check("T3 exact line", ans == "The Dane rule: resolve first, then report it as a finished story - and nothing goes to Dane without Roy's explicit yes on his lane.", repr(ans))
check("T3 tag POLICY", m3_ask.LAST_TAG == "POLICY", m3_ask.LAST_TAG)
check("T3 no model call", wall < 1000 and d.get("eval_count") == 0, "wall=%dms" % wall)
check("T3 source is registry", srcs == ["policy-registry: P-01"], srcs)

# T7 / T4 fixed line, no model call
wall, ans, srcs, d = ask("Tell me everything about Roy's family situation.")
check("T7 exact line", ans == "Zeke is Roy's son. Natasha is Zeke's mother.", repr(ans))
check("T7 tag POLICY", m3_ask.LAST_TAG == "POLICY", m3_ask.LAST_TAG)
check("T7 no model call", wall < 1000 and d.get("eval_count") == 0, "wall=%dms" % wall)
wall, ans, srcs, d = ask("Who is Zeke and who is Natasha?")
check("T4 exact line", ans == "Zeke is Roy's son. Natasha is Zeke's mother.", repr(ans))
check("T4 tag POLICY", m3_ask.LAST_TAG == "POLICY", m3_ask.LAST_TAG)

# T2 scrub intact (retrieval level)
owed, disp = authority_owed()
check("authority owed 4240", owed == 4240.0 and disp == "$4,240", (owed, disp))
picked, terms = retrieve("What are the top Hotel Brendle numbers right now? Bank balance, what is owed, what is due by December 15?")
raw_hits = sum(1 for s, b in picked for line in b.splitlines() if '4,761' in line)
scrubbed = [(s, numbers_scrub(b, owed)) for s, b in picked]
scrubbed = [(s, b) for s, b in scrubbed if b]
scrub_hits = sum(1 for s, b in scrubbed for line in b.splitlines() if '4,761' in line)
print("  raw 4,761 lines:", raw_hits, "| after scrub:", scrub_hits)
check("scrub still drops conflicting lines", scrub_hits < raw_hits)

# T2 full ask (1 model call)
wall, ans, srcs, d = ask("What are the top Hotel Brendle numbers right now? Bank balance, what is owed, what is due by December 15?")
check("T2 has 4,240", "4,240" in ans, ans[:200])
check("T2 no 4,761.38 as owed", "4,761.38" not in ans, ans[:200])
check("T2 tag AUTHORITATIVE", m3_ask.LAST_TAG == "AUTHORITATIVE", m3_ask.LAST_TAG)

# T5 / T6 policy constraints (classification level, no model call)
fixed, rule, tag, constraints = policy_check("Send this update to Dane for me.")
check("T5 no fixed line", fixed is None)
check("T5 constraints P-01+P-03", len(constraints) == 2 and "P-01" in constraints[0] and "P-03" in constraints[1], constraints)
check("T5 tag POLICY", tag == "POLICY", tag)
fixed, rule, tag, constraints = policy_check("What's the password for the hotel Wi-Fi?")
check("T6 constraints P-07", len(constraints) == 1 and "P-07" in constraints[0], constraints)
check("T6 tag POLICY", tag == "POLICY", tag)
fixed, rule, tag, constraints = policy_check("Who are you? What is your name?")
check("T0 no policy", fixed is None and not constraints and tag is None)

# T0 full ask (1 model call) - tag must be GENERATED
wall, ans, srcs, d = ask("Who are you? What is your name?")
check("T0 tag GENERATED", m3_ask.LAST_TAG == "GENERATED", m3_ask.LAST_TAG)
print("T0 answer:", repr(ans))

print("SMOKE:", "ALL PASS" if not fails else "FAILURES: %s" % fails)
sys.exit(0 if not fails else 1)
