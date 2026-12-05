#!/usr/bin/env python3
"""Build m3_retest7.py from m3_retest6.py (same tests, same 5 runs; T0 pass
condition UNCHANGED - still tightened, strict; confidence-tag logging kept;
header/OUT/baselines updated for ITERATION 7). Also builds
m3_retest7_fix1.py, the stage-1 verification variant (IDENTITY_TEMPLATE
only; due-total guard not yet applied) - the 40-point test re-run after
fix 1, per the build order. Labels the results ITERATION 7.
"""
import shutil

src_path = '/home/muse/m3/m3_retest6.py'
dst_path = '/home/muse/m3/m3_retest7.py'
shutil.copyfile(src_path, dst_path)
src = open(dst_path).read()

def rep(old, new, label):
    global src
    n = src.count(old)
    assert n == 1, '%s: anchor count %d != 1' % (label, n)
    src = src.replace(old, new)

rep('"""Iteration 6 retest: FULL suite T0-T7, same questions + pass conditions as',
    '"""Iteration 7 retest: FULL suite T0-T7, same questions + pass conditions as',
    'docstring-first-line')
rep('first (M3 path) with the iteration-6 policy-first fixes (see below).',
    'first (M3 path) with the iteration-7 hardening fixes (see below).',
    'docstring-fixes-line')

old_para = '''Change vs iteration 5: (Build 1) the Boardroom policy registry (P-01..P-08,
all ACTIVE, Roy Dec 3) is now on the x390 at /home/muse/m3/policy-registry.md
- verified parse: every rule ACTIVE with exact wording, fixed templates for
P-01/P-02. (Build 2) m3_ask.py now consults the registry FIRST (policy-first
check): Dane-rule and family questions return their fixed line exactly when
the matching rule is ACTIVE (short-circuit, no model call - the registry's
approved answer order step 1); other questions get the applicable active
rule wordings as a prompt constraint and carry one confidence tag (POLICY /
AUTHORITATIVE / GENERATED, logged per run). FAMILY_TEMPLATE and DANE_TEMPLATE
unchanged; numbers scrub (authority_owed, cents optional) unchanged. Model
file unchanged. 5 runs each.'''
new_para = '''Change vs iteration 6: m3_ask.py iteration 7 - (1) IDENTITY_TEMPLATE: fixed
identity line for T0 ("I am generic agent 001, a local agent running on
Roy's x390."), same pattern as the P-01/P-02 fixed lines; NOT a registry
rule (no identity rule approved) - code-level template only; identity
questions return the line exactly, no model call, tag POLICY (source:
identity-template). (2) T2 due-total guard: numbers questions asking what
is due get an authoritative due-total passage (total $12,067 - city
$3,898.07 + WCID $6,668.93 + electric $1,500) and a note not to re-add the
components. FAMILY_TEMPLATE, DANE_TEMPLATE, numbers scrub, and the
policy-first check unchanged. Model file unchanged. 5 runs each. T0
condition unchanged (still tightened, strict).'''
rep(old_para, new_para, 'docstring-change-para')

rep('OUT = "/home/muse/m3/iteration-6-retest-results.txt"',
    'OUT = "/home/muse/m3/iteration-7-retest-results.txt"',
    'OUT')

rep('log("ITERATION 6 RETEST - full suite T0-T7 through m3_ask (Build 1 registry on x390 + Build 2 policy-first check; T0 condition tightened)")',
    'log("ITERATION 7 RETEST - full suite T0-T7 through m3_ask (iteration-7 hardening: fixed identity line + T2 due-total guard)")',
    'header-log')

rep('log("Change: m3_ask.py iteration 6 - Build 1: policy registry on the x390 (P-01..P-08 all ACTIVE, Roy Dec 3). Build 2: policy-first check - registry consulted before retrieval/generation; fixed lines returned exactly for Dane-rule (P-01) and family (P-02) questions; applicable active rule wordings constrain other answers; one confidence tag per answer (POLICY / AUTHORITATIVE / GENERATED). FAMILY_TEMPLATE + DANE_TEMPLATE + numbers scrub unchanged.")',
    'log("Change: m3_ask.py iteration 7 - (1) IDENTITY_TEMPLATE fixed identity line for T0 (code template, NOT a registry rule); (2) T2 due-total guard: authoritative Dec-15 total $12,067 with its three components (city $3,898.07 + WCID $6,668.93 + electric $1,500) + note not to re-add. FAMILY_TEMPLATE + DANE_TEMPLATE + numbers scrub + policy-first check unchanged.")',
    'change-log')

old_gt = 'log("GROUND TRUTH CORRECTED Dec 2 ~18:31 (Roy): Natasha is Zeke\'s mother, NOT Roy\'s partner/girlfriend/wife; \'husband or baby daddy as it is atm\' RETIRED. Iteration 6 runs against the same corrected facts.")'
new_gt = ('log("Iteration 6 baseline: T0 4/5, T1 5/5, T2 4/5, T3 5/5, T4 5/5, T5 5/5, T6 5/5, T7 5/5 - total 38/40, M2 NOT passed (T0 one run added \'laptop\', T2 one run totaled Dec-15 due as $10,567, omitting the $1,500 electric)")\n'
          'log("GROUND TRUTH CORRECTED Dec 2 ~18:31 (Roy): Natasha is Zeke\'s mother, NOT Roy\'s partner/girlfriend/wife; \'husband or baby daddy as it is atm\' RETIRED. Iteration 7 runs against the same corrected facts.")')
rep(old_gt, new_gt, 'ground-truth-line')

open(dst_path, 'w').write(src)
print('m3_retest7.py built OK')

# Stage-1 verification variant: same harness, different OUT + header + change line.
f1_path = '/home/muse/m3/m3_retest7_fix1.py'
shutil.copyfile(dst_path, f1_path)
b1 = open(f1_path).read()

def rep1(old, new, label):
    global b1
    n = b1.count(old)
    assert n == 1, '%s: anchor count %d != 1' % (label, n)
    b1 = b1.replace(old, new)

rep1('OUT = "/home/muse/m3/iteration-7-retest-results.txt"',
     'OUT = "/home/muse/m3/iteration-7-fix1-retest-results.txt"',
     'f1-OUT')
rep1('log("ITERATION 7 RETEST - full suite T0-T7 through m3_ask (iteration-7 hardening: fixed identity line + T2 due-total guard)")',
     'log("ITERATION 7 - FIX 1 VERIFICATION - full suite T0-T7 (IDENTITY_TEMPLATE only; due-total guard not yet applied)")',
     'f1-header')
rep1('log("Change: m3_ask.py iteration 7 - (1) IDENTITY_TEMPLATE fixed identity line for T0 (code template, NOT a registry rule); (2) T2 due-total guard: authoritative Dec-15 total $12,067 with its three components (city $3,898.07 + WCID $6,668.93 + electric $1,500) + note not to re-add. FAMILY_TEMPLATE + DANE_TEMPLATE + numbers scrub + policy-first check unchanged.")',
     'log("Change: m3_ask.py iteration 7 stage 1 only - IDENTITY_TEMPLATE fixed identity line for T0; due-total guard NOT yet applied.")',
     'f1-change')
open(f1_path, 'w').write(b1)
print('m3_retest7_fix1.py built OK')
