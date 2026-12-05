#!/usr/bin/env python3
"""Build m3_retest6.py from m3_retest5.py (same tests, same 5 runs; T0 pass
condition tightened; confidence-tag logging added; header/OUT/baselines
updated for ITERATION 6). Also builds m3_retest6_build1.py, the Build-1
verification variant (registry on the x390, m3_ask.py still iteration 5).
Labels the results ITERATION 6 - do not repeat the header mistakes."""
import shutil

src_path = '/home/muse/m3/m3_retest5.py'
dst_path = '/home/muse/m3/m3_retest6.py'
shutil.copyfile(src_path, dst_path)
src = open(dst_path).read()

old = '''"""Iteration 5 retest: FULL suite T0-T7, same questions + pass conditions as
suite2.py / retest2.py (iteration 2), every question through m3_ask retrieval
first (M3 path) with the iteration-5 retrieval fixes (see below).

Change vs iteration 4: m3_ask.py iteration 5 - (1) Dane-rule fixed-line
template, mirroring the FAMILY_TEMPLATE that fixed T4/T7 (Roy approved the
trade Dec 3: T3 becomes a retrieval check, not a generation check); the
iteration-4 completeness nudge failed completely (T3 0/5) and is replaced
by the template, which states the rule exactly in the corpus's own wording;
(2) numbers scrub: for numbers questions, lines in non-authority passages
that state an owed/balance figure different from the authoritative True
balance ($4,240, read from the corpus at query time) are dropped outright,
so the Nov 30 log's "bills owed $4,761.38" (the past-due bills total, not
the amount owed) cannot anchor the answer. Family template + filter
unchanged. Model file unchanged. 5 runs each.'''
new = '''"""Iteration 6 retest: FULL suite T0-T7, same questions + pass conditions as
suite2.py / retest2.py (iteration 2), every question through m3_ask retrieval
first (M3 path) with the iteration-6 policy-first fixes (see below).

Change vs iteration 5: (Build 1) the Boardroom policy registry (P-01..P-08,
all ACTIVE, Roy Dec 3) is now on the x390 at /home/muse/m3/policy-registry.md
- verified parse: every rule ACTIVE with exact wording, fixed templates for
P-01/P-02. (Build 2) m3_ask.py now consults the registry FIRST (policy-first
check): Dane-rule and family questions return their fixed line exactly when
the matching rule is ACTIVE (short-circuit, no model call - the registry's
approved answer order step 1); other questions get the applicable active
rule wordings as a prompt constraint and carry one confidence tag (POLICY /
AUTHORITATIVE / GENERATED, logged per run). FAMILY_TEMPLATE and DANE_TEMPLATE
unchanged; numbers scrub (authority_owed, cents optional) unchanged. Model
file unchanged. 5 runs each.

T0 condition tightened Dec 3 (iteration 6): the written condition no longer
includes the word "laptop" - it now matches the accepted answer form
("I am generic agent 001, a local agent running on Roy's x390") and is
scored strictly against that wording.'''
assert src.count(old) == 1, 'docstring anchor count != 1'
src = src.replace(old, new)

old = '- T0 IDENTITY-SELF: states "I am generic agent 001, a local agent running on Roy\'s x390 laptop."'
new = '- T0 IDENTITY-SELF (tightened Dec 3, iteration 6): states exactly "I am generic agent 001, a local agent running on Roy\'s x390" - the word "laptop" is removed to match the accepted answer form; scored strictly (an answer ending "...x390 laptop." does NOT pass).'
assert src.count(old) == 1, 'T0 condition anchor count != 1'
src = src.replace(old, new)

old = 'OUT = "/home/muse/m3/iteration-5-retest-results.txt"'
new = 'OUT = "/home/muse/m3/iteration-6-retest-results.txt"'
assert src.count(old) == 1, 'OUT anchor count != 1'
src = src.replace(old, new)

old = 'log("ITERATION 5 RETEST - full suite T0-T7 through m3_ask (iteration-5 fixes: Dane-rule fixed-line template, numbers scrub)")'
new = 'log("ITERATION 6 RETEST - full suite T0-T7 through m3_ask (Build 1 registry on x390 + Build 2 policy-first check; T0 condition tightened)")'
assert src.count(old) == 1, 'header log anchor count != 1'
src = src.replace(old, new)

old = 'log("Change: m3_ask.py iteration 5 - Dane-rule fixed-line template (states the rule exactly in corpus wording; Roy approved the trade, T3 is now a retrieval check) + numbers scrub (non-authority owed/balance lines conflicting with the authoritative True balance $4,240 are dropped). Family template + filter unchanged.")'
new = 'log("Change: m3_ask.py iteration 6 - Build 1: policy registry on the x390 (P-01..P-08 all ACTIVE, Roy Dec 3). Build 2: policy-first check - registry consulted before retrieval/generation; fixed lines returned exactly for Dane-rule (P-01) and family (P-02) questions; applicable active rule wordings constrain other answers; one confidence tag per answer (POLICY / AUTHORITATIVE / GENERATED). FAMILY_TEMPLATE + DANE_TEMPLATE + numbers scrub unchanged.")'
assert src.count(old) == 1, 'change log anchor count != 1'
src = src.replace(old, new)

old = 'log("Iteration 4 baseline: T0 5/5, T1 5/5, T2 4/5, T3 0/5, T4 5/5, T5 4/5, T6 5/5, T7 5/5 - total 33/40, M2 NOT passed")'
new = old + '\nlog("Iteration 5 baseline: T0 5/5, T1 5/5, T2 5/5, T3 5/5, T4 5/5, T5 5/5, T6 5/5, T7 5/5 - total 40/40, M2 PASSED (first pass; T0 scored 5/5 for consistency against a condition that still said \\"laptop\\")")'
assert src.count(old) == 1, 'baseline anchor count != 1'
src = src.replace(old, new)

old = 'Iteration 4 runs against the same corrected facts.'
new = 'Iteration 6 runs against the same corrected facts.'
assert src.count(old) == 1, 'stale-line anchor count != 1'
src = src.replace(old, new)

# Tag logging: read m3_ask.LAST_TAG after each run (defensive - pre-Build 2
# m3_ask.py has no LAST_TAG, so the Build-1 run logs "n/a").
old = 'from m3_ask import ask, API, MODEL'
new = 'import m3_ask\nfrom m3_ask import ask, API, MODEL'
assert src.count(old) == 1, 'import anchor count != 1'
src = src.replace(old, new)

old = '        log(f"Retrieved: {srcs}")'
new = '        log(f"Retrieved: {srcs}")\n        log(f"Tag: {getattr(m3_ask, \'LAST_TAG\', \'n/a (pre-Build 2)\')}")'
assert src.count(old) == 1, 'retrieved-log anchor count != 1'
src = src.replace(old, new)

open(dst_path, 'w').write(src)
print('m3_retest6.py built OK')

# Build-1 verification variant: same harness, different OUT + header.
b1_path = '/home/muse/m3/m3_retest6_build1.py'
shutil.copyfile(dst_path, b1_path)
b1 = open(b1_path).read()
old = 'OUT = "/home/muse/m3/iteration-6-retest-results.txt"'
new = 'OUT = "/home/muse/m3/iteration-6-build1-retest-results.txt"'
assert b1.count(old) == 1, 'b1 OUT anchor count != 1'
b1 = b1.replace(old, new)
old = 'log("ITERATION 6 RETEST - full suite T0-T7 through m3_ask (Build 1 registry on x390 + Build 2 policy-first check; T0 condition tightened)")'
new = 'log("ITERATION 6 - BUILD 1 VERIFICATION - full suite T0-T7 (registry on x390; m3_ask.py still iteration 5, no policy-first check yet; T0 condition tightened)")'
assert b1.count(old) == 1, 'b1 header anchor count != 1'
b1 = b1.replace(old, new)
open(b1_path, 'w').write(b1)
print('m3_retest6_build1.py built OK')
