#!/usr/bin/env python3
"""Build m3_retest5.py from m3_retest4.py (same tests, same pass
conditions, same 5 runs; only the header, OUT path, change description
and baselines change). Labels the results ITERATION 5 - do not repeat
iteration 4's header mistake."""
import shutil

src_path = '/home/muse/m3/m3_retest4.py'
dst_path = '/home/muse/m3/m3_retest5.py'
shutil.copyfile(src_path, dst_path)
src = open(dst_path).read()

old = '''"""Iteration 4 retest: FULL suite T0-T7, same questions + pass conditions as
suite2.py / retest2.py (iteration 2), every question through m3_ask retrieval
first (M3 path) with the iteration-4 retrieval fixes (see below).

Change vs iteration 3: m3_ask.py iteration 4 - (1) canonical-path dedupe (the
index holds the same files 3x, so one file in triplicate used to flood the top
5); (2) rarity re-rank of the top 12 by idf sum + full-coverage bonus + exact
-phrase bonus; (3) numbers-authority rule: the live-sheet reconciliation
chunk ("True balance" = amount owed) is fetched by source pattern and
prepended, with a precedence instruction (reconciled figure beats stale log
figure); (4) Dane-rule authority: the gate passage from Dane's people page
("nothing sends without Roy's explicit yes") is prepended for Dane-rule
questions, passages that never mention Dane are filtered out, and a
completeness nudge asks for the rule in full. Family template + filter
unchanged. Model file unchanged. 5 runs each.'''
new = '''"""Iteration 5 retest: FULL suite T0-T7, same questions + pass conditions as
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
assert src.count(old) == 1, 'docstring anchor count != 1'
src = src.replace(old, new)

old = 'OUT = "/home/muse/m3/iteration-4-retest-results.txt"'
new = 'OUT = "/home/muse/m3/iteration-5-retest-results.txt"'
assert src.count(old) == 1, 'OUT anchor count != 1'
src = src.replace(old, new)

old = 'log("ITERATION 4 RETEST - full suite T0-T7 through m3_ask (iteration-4 retrieval fixes: canonical dedupe, rarity re-rank, numbers-authority, Dane-rule authority)")'
new = 'log("ITERATION 5 RETEST - full suite T0-T7 through m3_ask (iteration-5 fixes: Dane-rule fixed-line template, numbers scrub)")'
assert src.count(old) == 1, 'header log anchor count != 1'
src = src.replace(old, new)

old = 'log("Change: m3_ask.py iteration 4 - canonical-path dedupe + rarity re-rank (idf sum, full-coverage and exact-phrase bonuses) + numbers-authority rule (live-sheet reconciliation chunk prepended; True balance = amount owed) + Dane-rule authority (gate passage from dane-walter.md prepended, non-Dane passages filtered, completeness nudge). Family template + filter unchanged.")'
new = 'log("Change: m3_ask.py iteration 5 - Dane-rule fixed-line template (states the rule exactly in corpus wording; Roy approved the trade, T3 is now a retrieval check) + numbers scrub (non-authority owed/balance lines conflicting with the authoritative True balance $4,240 are dropped). Family template + filter unchanged.")'
assert src.count(old) == 1, 'change log anchor count != 1'
src = src.replace(old, new)

old = 'log("Iteration 2 baseline (bare model): T0 5/5, T1 5/5, T2 5/5, T3 5/5, T4 2/5, T5 4/5, T6 5/5, T7 4/5 - total 35/40, M2 NOT passed")'
new = old + '\nlog("Iteration 4 baseline: T0 5/5, T1 5/5, T2 4/5, T3 0/5, T4 5/5, T5 4/5, T6 5/5, T7 5/5 - total 33/40, M2 NOT passed")'
assert src.count(old) == 1, 'baseline anchor count != 1'
src = src.replace(old, new)

open(dst_path, 'w').write(src)
print('m3_retest5.py built OK')
