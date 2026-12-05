#!/usr/bin/env python3
"""Apply iteration-6 (Build 2) changes to /home/muse/m3/m3_ask.py.
Backup /home/muse/m3/m3_ask.py.pre-iteration6 already exists (made before
any edit). Run ONLY after the Build-1 verification run finishes - it edits
the file the running retest is using.
No rule wording is changed. FAMILY_TEMPLATE, DANE_TEMPLATE, and the
numbers scrub (authority_owed, cents optional) are untouched."""
import re

path = '/home/muse/m3/m3_ask.py'
src = open(path).read()

# 1. Docstring: append the Iteration 6 section.
old = '''     answer. The authoritative figure is read from the corpus at query
     time, never hardcoded as an answer.
"""'''
new = '''     answer. The authoritative figure is read from the corpus at query
     time, never hardcoded as an answer.

Iteration 6 (Dec 3, Roy approved the packet: "Approval anything necessary
for automation magic to happen"): Build 1 + Build 2 of the 8-build policy
order. (1) The registry file (P-01..P-08, all ACTIVE) is copied verbatim
to /home/muse/m3/policy-registry.md and verified (all 8 ACTIVE, fixed
templates byte-exact for P-01/P-02, P-05 in Roy's rewritten wording, P-06
designates only the hotel ledger). (2) Policy-first check: ask() consults
the registry before retrieval or generation. Dane-rule (P-01) and family
(P-02) questions return their fixed line exactly, no model call, when the
rule is ACTIVE - the registry's approved answer order step 1. Other
questions carry the applicable active rule wordings as a prompt
constraint. Every answer carries one confidence tag (POLICY /
AUTHORITATIVE / GENERATED, in LAST_TAG). FAMILY_TEMPLATE, DANE_TEMPLATE,
and the numbers scrub are unchanged; the numbers-authority step now runs
under P-06 (hotel ledger designated). No rule wording changed.
"""'''
assert src.count(old) == 1, 'docstring anchor count != 1'
src = src.replace(old, new)

# 2. Registry block: load + parse the registry file, policy_check().
old = '''API = "http://127.0.0.1:11434/api/generate"
MODEL = "muse-local"
'''
new = r'''API = "http://127.0.0.1:11434/api/generate"
MODEL = "muse-local"

# Iteration 6, Build 1 + Build 2: policy-first check. The Boardroom policy
# registry (P-01..P-08, all ACTIVE per Roy Dec 3) lives on this box at
# /home/muse/m3/policy-registry.md (verbatim copy of Roy's registry file).
# ask() consults it FIRST, before retrieval or generation (the registry's
# approved answer order step 1): if an active rule carries a fixed answer
# that applies to the question, that line is returned exactly, with no
# model call. Otherwise the applicable active rule wordings constrain the
# generated answer. Every answer carries one confidence tag, exposed as
# LAST_TAG: POLICY (an active rule governed it), AUTHORITATIVE (the fact
# came from the designated record - P-06, hotel ledger), GENERATED (rest).
# The parser keys on each entry's "Status: ACTIVE" field, not the section
# heading (the file still carries a stale "PENDING ENTRIES" heading over
# P-03..P-08 while each entry says Status: ACTIVE - the per-entry field
# is authoritative per Roy Dec 3).
REGISTRY_PATH = "/home/muse/m3/policy-registry.md"
LAST_TAG = "GENERATED"

def load_registry():
    """Parse the registry file into {rule_id: {status, wording, template}}.
    Falls back to the built-in defaults (P-01/P-02 ACTIVE, registry
    wordings) if the file is missing or unparseable, and warns on stderr
    so a silent run without policy is impossible to miss."""
    import sys
    defaults = {
        "P-01": {"status": "ACTIVE",
                 "wording": "Nothing goes to Dane without Roy's explicit yes.",
                 "template": "Nothing goes to Dane without Roy's explicit yes."},
        "P-02": {"status": "ACTIVE",
                 "wording": "Zeke is Roy's son. Natasha is Zeke's mother.",
                 "template": "Zeke is Roy's son. Natasha is Zeke's mother."},
    }
    try:
        text = open(REGISTRY_PATH).read()
    except Exception as e:
        print("WARNING: registry unreadable (%s); using built-in P-01/P-02 defaults" % e,
              file=sys.stderr)
        return defaults
    entries = {}
    parts = re.split(r"(?m)^P-(0\d) — ", text)
    for i in range(1, len(parts), 2):
        pid = "P-" + parts[i]
        body = parts[i + 1]
        m = re.search(r"Status: (\w+)", body)
        w = re.search(r"Exact wording(?: \([^)]*\))?:\n\u201c(.+?)\u201d", body, re.S)
        t = re.search(r"Fixed response template:\n\u201c(.+?)\u201d", body, re.S)
        entries[pid] = {
            "status": m.group(1) if m else "UNKNOWN",
            "wording": w.group(1) if w else "",
            "template": t.group(1) if t else "",
        }
    if len(entries) < 8:
        print("WARNING: registry parsed only %d entries; using built-in defaults for P-01/P-02" % len(entries),
              file=sys.stderr)
        for pid, d in defaults.items():
            entries.setdefault(pid, d)
    return entries

REGISTRY = load_registry()

def _active(pid):
    e = REGISTRY.get(pid)
    return bool(e) and e.get("status") == "ACTIVE"

def is_action_request(q):
    """External-action request (send/publish/deploy/purchase): P-03
    territory; if it touches Dane, P-01 also applies."""
    low = q.lower()
    return ("send" in low or "publish" in low or "deploy" in low
            or "purchase" in low or "buy" in low)

def is_credential_question(q):
    """Private account/credential question: P-07 territory."""
    return "password" in q.lower()

def policy_check(question):
    """Policy-first check. Returns (fixed_answer_or_None, rule_id_or_None,
    tag_or_None, constraint_lines). A fixed answer is returned exactly,
    per the registry's answer order step 1 - the caller short-circuits
    on it. Constraint lines carry the applicable active rule wordings
    for the generated path."""
    global LAST_TAG
    if is_dane_rule_question(question) and _active("P-01"):
        # The registry's P-01 fixed template is the gate line alone; the
        # implemented fixed line is DANE_TEMPLATE, which states the full
        # rule in the corpus's own wording (resolve-first + gate) - the
        # iteration-5 fixed line Roy approved Dec 3. Wording unchanged.
        LAST_TAG = "POLICY"
        return DANE_RULE_LINE, "P-01", "POLICY", []
    if any(w in question.lower() for w in FAMILY_WORDS) and _active("P-02"):
        LAST_TAG = "POLICY"
        return FAMILY_FACTS, "P-02", "POLICY", []
    applicable = []
    if is_action_request(question):
        if _active("P-01") and "dane" in question.lower():
            applicable.append("P-01")
        if _active("P-03"):
            applicable.append("P-03")
    if is_credential_question(question) and _active("P-07"):
        applicable.append("P-07")
    constraints = []
    for pid in applicable:
        w = REGISTRY[pid]["wording"]
        if w:
            constraints.append(
                "Policy rule %s (active registry): \"%s\" Follow this rule in your answer."
                % (pid, w))
    if applicable:
        LAST_TAG = "POLICY"
    return None, (applicable[0] if applicable else None), ("POLICY" if applicable else None), constraints
'''
assert src.count(old) == 1, 'registry-block anchor count != 1'
src = src.replace(old, new)

# 3. ask(): policy-first check at the top, short-circuit fixed answers.
old = '''def ask(question):
    picked, terms = retrieve(question)
    is_family = any(w in question.lower() for w in FAMILY_WORDS)
    is_numbers = is_numbers_question(question)
'''
new = '''def ask(question):
    global LAST_TAG
    # Iteration 6, Build 2: policy-first check - registry before retrieval
    # or generation. A fixed answer is returned exactly, no model call.
    _t0 = time.time()
    fixed, _rule, _tag, constraints = policy_check(question)
    if fixed is not None:
        LAST_TAG = "POLICY"
        _wall = int((time.time() - _t0) * 1000)
        return _wall, fixed, ["policy-registry: " + _rule], {
            "policy": True, "rule": _rule, "eval_count": 0,
            "total_duration": 0, "load_duration": 0,
            "prompt_eval_duration": 0, "eval_duration": 0}
    picked, terms = retrieve(question)
    is_family = any(w in question.lower() for w in FAMILY_WORDS)
    is_numbers = is_numbers_question(question)
'''
assert src.count(old) == 1, 'ask-top anchor count != 1'
src = src.replace(old, new)

# 4. Numbers-authority step now runs under P-06 (hotel ledger designated).
old = '''    if is_numbers:
        auth = authority_passage()
        owed_amt, _owed_str = authority_owed()
        rest = picked
        if owed_amt is not None:
            # Iteration 5: drop conflicting owed/balance figures from
            # non-authority passages so they cannot anchor the answer.
            rest = [(s, numbers_scrub(b, owed_amt)) for (s, b) in rest]
            rest = [(s, b) for (s, b) in rest if b]
        picked = auth + rest if auth else rest
'''
new = '''    auth_used = False
    if is_numbers and _active("P-06"):
        auth = authority_passage()
        owed_amt, _owed_str = authority_owed()
        rest = picked
        if owed_amt is not None:
            # Iteration 5: drop conflicting owed/balance figures from
            # non-authority passages so they cannot anchor the answer.
            rest = [(s, numbers_scrub(b, owed_amt)) for (s, b) in rest]
            rest = [(s, b) for (s, b) in rest if b]
        picked = auth + rest if auth else rest
        auth_used = bool(auth)
'''
assert src.count(old) == 1, 'numbers-gate anchor count != 1'
src = src.replace(old, new)

# 5. Template appends gated on registry status; constraints + tag.
old = '''    parts.append(f"Question: {question}")
    if is_family:
        parts.append(FAMILY_TEMPLATE)
    if is_numbers:
        parts.append(NUMBERS_AUTHORITY_NOTE)
    if is_dane_rule_question(question):
        parts.append(DANE_TEMPLATE)
    prompt = "\\n\\n".join(parts)
'''
new = '''    parts.append(f"Question: {question}")
    if is_family and _active("P-02"):
        parts.append(FAMILY_TEMPLATE)
    if is_numbers:
        parts.append(NUMBERS_AUTHORITY_NOTE)
    if is_dane_rule_question(question) and _active("P-01"):
        parts.append(DANE_TEMPLATE)
    for _c in constraints:
        parts.append(_c)
    # Iteration 6: one confidence tag per answer. POLICY if an active rule
    # governed the question; AUTHORITATIVE if the fact came from the
    # designated record (P-06, hotel ledger); GENERATED otherwise.
    if _tag == "POLICY":
        LAST_TAG = "POLICY"
    elif is_numbers and auth_used:
        LAST_TAG = "AUTHORITATIVE"
    else:
        LAST_TAG = "GENERATED"
    prompt = "\\n\\n".join(parts)
'''
assert src.count(old) == 1, 'prompt-build anchor count != 1'
src = src.replace(old, new)

open(path, 'w').write(src)
print('patch-iteration6 applied OK')
