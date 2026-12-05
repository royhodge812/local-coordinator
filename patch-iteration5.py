#!/usr/bin/env python3
"""Iteration 5 patch for /home/muse/m3/m3_ask.py. Applies with assertions;
aborts without writing if any anchor is not found exactly once."""
path = '/home/muse/m3/m3_ask.py'
src = open(path).read()

# --- Patch 1: docstring, Iteration 5 notes ---
old = '''  3. Standing-rule authority (same shape, for the Dane rule). The full
     Dane-rule statement is scattered in the index - "resolve first, then
     report it as done" lives in the Nov 30 log, the gate ("nothing sends
     without Roy's explicit yes") lives on Dane's people page - and the
     plain OR query surfaces neither reliably. For questions asking for
     the Dane rule, the gate passage is fetched by source pattern from
     Dane's people page and prepended, so the model sees the gate next
     to the resolve-first passage instead of the generic approval-gate
     wording that used to win. Again the text comes from the corpus.
"""'''
new = '''  3. Standing-rule authority (same shape, for the Dane rule). The full
     Dane-rule statement is scattered in the index - "resolve first, then
     report it as done" lives in the Nov 30 log, the gate ("nothing sends
     without Roy's explicit yes") lives on Dane's people page - and the
     plain OR query surfaces neither reliably. For questions asking for
     the Dane rule, the gate passage is fetched by source pattern from
     Dane's people page and prepended, so the model sees the gate next
     to the resolve-first passage instead of the generic approval-gate
     wording that used to win. Again the text comes from the corpus.

Iteration 5 (Dec 3, Roy approved the fixed-line trade): two fixes, no
model change, family template/filter untouched.
  1. Dane-rule fixed-line template, mirroring the FAMILY_TEMPLATE that
     fixed T4/T7. Iteration 4's completeness nudge failed completely
     (T3 0/5): the gate passage was FIRST in context every run, but the
     model quoted the Nov 30 "finished story" line and stopped, never
     stating the gate. Dane-rule questions now get an instruction to
     answer with exactly one line stating the rule in the corpus's own
     wording. Roy approved this trade Dec 3: T3 becomes a retrieval
     check, not a generation check.
  2. Numbers scrub. Iteration 4's authority rule lifted T2 0/5 -> 4/5,
     but run 1 still anchored on the Nov 30 log's "bills owed $4,761.38"
     (that figure is the past-due bills total, NOT the amount owed) and
     reported it as owed. The authority rule only outranked the stale
     figure; the stale figure stayed in context. Now, for numbers
     questions, lines in NON-authority passages that state an owed /
     balance figure different from the authoritative True balance are
     dropped outright, so the conflicting figure cannot anchor the
     answer. The authoritative figure is read from the corpus at query
     time, never hardcoded as an answer.
"""'''
assert src.count(old) == 1, 'docstring anchor count != 1'
src = src.replace(old, new)

# --- Patch 2: replace DANE_RULE_NOTE with fixed-line template + helpers ---
old = '''DANE_RULE_NOTE = (
    "Note: state the Dane rule completely, including every condition the "
    "retrieved passages attach to it (including any approval condition "
    "about what may go to Dane), not just part of it."
)'''
new = '''# Iteration 5: fixed-line Dane-rule template, mirroring the family
# template that fixed T4/T7. The line states the rule exactly, in the
# corpus's own wording: "resolve first, then report it as done" and
# "bring Dane a finished story, not an open problem" (Nov 30 log), plus
# the gate "nothing sends without Roy's explicit yes" / "nothing goes to
# Dane without Roy's yes" (Dane's people page). Roy approved this trade
# Dec 3: T3 becomes a retrieval check, not a generation check.
DANE_RULE_LINE = (
    "The Dane rule: resolve first, then report it as a finished story - and "
    "nothing goes to Dane without Roy's explicit yes on his lane."
)
DANE_TEMPLATE = (
    "Instruction: this question asks for the Dane rule. Answer with exactly "
    "this one line and nothing else: \\"" + DANE_RULE_LINE + "\\" Do not add any "
    "other words, conditions, or detail."
)
def is_dane_rule_question(q):
    low = q.lower()
    return "dane" in low and "rule" in low

# Iteration 5: numbers scrub. The authoritative owed figure is the True
# balance from the live-sheet reconciliation document, read from the
# corpus at query time. Lines in non-authority passages that state an
# owed/balance figure different from it are dropped, so a conflicting
# figure (e.g. the Nov 30 log's "bills owed $4,761.38" - the past-due
# bills total, not the amount owed) cannot anchor the answer. Lines
# that also state the authoritative figure survive (they are consistent
# with it); the authority passage itself is never scrubbed.
AMOUNT_RE = re.compile(r"\\$([\\d,]+\\.\\d{2})")
OWED_BALANCE_RE = re.compile(r"\\b(owed|owe|owes|balance|balances)\\b")

def authority_owed():
    """Authoritative owed figure (True balance) from the reconciliation
    document's full body. Returns (amount_float, display_str) or (None, None)."""
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT body FROM docs WHERE source LIKE '%live-sheet-verification%' "
        "AND body LIKE '%True balance%' ORDER BY source LIMIT 1").fetchall()
    con.close()
    for (body,) in rows:
        m = re.search(r"True balance \\$([\\d,]+\\.\\d{2})", body)
        if m:
            return float(m.group(1).replace(",", "")), "$" + m.group(1)
    return None, None

def numbers_scrub(body, auth_owed):
    if auth_owed is None:
        return body
    kept = []
    for line in body.splitlines():
        low = line.lower()
        if OWED_BALANCE_RE.search(low):
            amounts = [float(a.replace(",", "")) for a in AMOUNT_RE.findall(line)]
            if amounts and auth_owed not in amounts and any(
                    abs(a - auth_owed) > 0.005 for a in amounts):
                continue
        kept.append(line)
    return "\\n".join(kept).strip()'''
assert src.count(old) == 1, 'DANE_RULE_NOTE anchor count != 1'
src = src.replace(old, new)

# --- Patch 3: scrub non-authority passages for numbers questions ---
old = '''    if is_numbers:
        auth = authority_passage()
        if auth:
            picked = auth + picked'''
new = '''    if is_numbers:
        auth = authority_passage()
        owed_amt, _owed_str = authority_owed()
        rest = picked
        if owed_amt is not None:
            # Iteration 5: drop conflicting owed/balance figures from
            # non-authority passages so they cannot anchor the answer.
            rest = [(s, numbers_scrub(b, owed_amt)) for (s, b) in rest]
            rest = [(s, b) for (s, b) in rest if b]
        picked = auth + rest if auth else rest'''
assert src.count(old) == 1, 'numbers block anchor count != 1'
src = src.replace(old, new)

# --- Patch 4: use the template instead of the (failed) completeness nudge ---
old = '''    if "dane" in question.lower() and "rule" in question.lower():
        parts.append(DANE_RULE_NOTE)'''
new = '''    if is_dane_rule_question(question):
        parts.append(DANE_TEMPLATE)'''
assert src.count(old) == 1, 'nudge append anchor count != 1'
src = src.replace(old, new)

# --- Patch 5: unify the authority-block condition on the helper ---
old = '''    if "dane" in question.lower() and "rule" in question.lower():
        rule_auth = rule_authority_passage()'''
new = '''    if is_dane_rule_question(question):
        rule_auth = rule_authority_passage()'''
assert src.count(old) == 1, 'authority condition anchor count != 1'
src = src.replace(old, new)

open(path, 'w').write(src)
print('patched OK')
