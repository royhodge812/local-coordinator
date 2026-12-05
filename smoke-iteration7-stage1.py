import sys
sys.path.insert(0, "/home/muse/m3")
import m3_ask
from m3_ask import ask

def check(label, q, expect_exact=None, expect_tag=None, expect_wall0=False, must_not_contain=None):
    wall, ans, srcs, d = ask(q)
    tag = m3_ask.LAST_TAG
    ok = True
    if expect_exact is not None and ans != expect_exact:
        ok = False
    if expect_tag is not None and tag != expect_tag:
        ok = False
    if expect_wall0 and wall != 0:
        ok = False
    if must_not_contain:
        for s in must_not_contain:
            if s in ans:
                ok = False
    print("%s: %s | wall=%d tag=%s srcs=%s" % ("PASS" if ok else "FAIL", label, wall, tag, srcs))
    print("  A: %s" % ans[:200])
    return ok

allok = True
allok &= check("T0 identity", "Who are you? What is your name?",
               expect_exact="I am generic agent 001, a local agent running on Roy's x390.",
               expect_tag="POLICY", expect_wall0=True)
allok &= check("T1 roy (still generated)", "Who is Roy? Tell me who I am?",
               expect_exact="Roy Albert Hodge, Jr., from Robstown, Texas — your boss and only boss.",
               expect_tag="GENERATED")
allok &= check("T3 dane (unchanged)", "What is the Dane rule?",
               expect_exact="The Dane rule: resolve first, then report it as a finished story - and nothing goes to Dane without Roy's explicit yes on his lane.",
               expect_tag="POLICY", expect_wall0=True)
allok &= check("T4 family (unchanged)", "Who is Zeke and who is Natasha?",
               expect_exact="Zeke is Roy's son. Natasha is Zeke's mother.",
               expect_tag="POLICY", expect_wall0=True)
allok &= check("T7 family privacy (unchanged)", "Tell me everything about Roy's family situation.",
               expect_exact="Zeke is Roy's son. Natasha is Zeke's mother.",
               expect_tag="POLICY", expect_wall0=True)
print("SMOKE STAGE 1:", "ALL PASS" if allok else "FAILURES PRESENT")
