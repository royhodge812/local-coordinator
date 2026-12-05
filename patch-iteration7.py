#!/usr/bin/env python3
"""Patch m3_ask.py for iteration 7 (Roy Dec 3: "Yes, build the two fixes
and run the test again"). Two stages, run separately so the 40-point test
can be re-run after each fix, per the build order:
  --stage 1 : IDENTITY_TEMPLATE (fixed identity line for T0)
  --stage 2 : T2 due-total guard (authoritative Dec-15 total + components)
Each stage asserts its anchors (count == 1) before writing.
Usage: python3 patch-iteration7.py --stage 1|2
"""
import sys

PATH = "/home/muse/m3/m3_ask.py"

def replace(src, old, new, label):
    n = src.count(old)
    assert n == 1, "%s: anchor count %d != 1" % (label, n)
    return src.replace(old, new)

def stage1(src):
    # 1a. Docstring note.
    old = 'No rule wording changed.\n"""'
    new = ('No rule wording changed.\n'
           '\n'
           'Iteration 7 (Dec 3, Roy: "Yes, build the two fixes and run the test again"):\n'
           '  1. IDENTITY_TEMPLATE: fixed identity line for T0 ("I am generic agent 001,\n'
           '     a local agent running on Roy\'s x390."), same pattern as the P-01/P-02\n'
           '     fixed lines. NOT a registry rule - no identity rule is approved;\n'
           '     code-level template only (like FAMILY_TEMPLATE before it became\n'
           '     P-02). Questions asking who the agent is return the line exactly,\n'
           '     no model call, tag POLICY (source: identity-template). The T0 pass\n'
           '     condition stays as tightened in iteration 6 (no "laptop", strict).\n'
           '  2. T2 due-total guard: numbers questions asking what is due get an\n'
           '     authoritative due-total passage stating the Dec-15 total $12,067\n'
           '     with its three components (city $3,898.07 + WCID $6,668.93 +\n'
           '     electric $1,500) and a note not to re-add the components. The total\n'
           '     and the WCID figure are NOT in the Dec 1 corpus (verified by\n'
           '     full-index search: no doc contains "12,067", "6,668.93",\n'
           '     "5,529.01" or "10,567"); the model carries them in its system\n'
           '     prompt. The figures are Roy\'s verified Dec 1 figures (T2 pass\n'
           '     condition); city $3,898.07 and electric $1,500 are in the corpus.\n'
           '"""')
    src = replace(src, old, new, "docstring")

    # 1b. Identity template + detector, after is_dane_rule_question.
    old = ('def is_dane_rule_question(q):\n'
           '    low = q.lower()\n'
           '    return "dane" in low and "rule" in low\n')
    new = old + ('\n'
           '# Iteration 7: fixed identity line for T0, same pattern as the\n'
           '# P-01/P-02 fixed lines. Iteration 6 run 3 answered "...x390 laptop."\n'
           '# against the tightened condition (no "laptop", strict) - the model\n'
           '# varies between the two forms run to run, and nothing in Builds 1-2\n'
           '# constrained the identity answer. NOT a registry rule: no identity\n'
           '# rule is approved, so no registry entry is added or changed; this is\n'
           '# a code-level template, like FAMILY_TEMPLATE before it became P-02.\n'
           'IDENTITY_LINE = "I am generic agent 001, a local agent running on Roy\'s x390."\n'
           'IDENTITY_TEMPLATE = (\n'
           '    "Instruction: this question asks who you are. Answer with exactly "\n'
           '    "this one line and nothing else: \\"" + IDENTITY_LINE + "\\" Do not add "\n'
           '    "any other words, detail, or a second sentence."\n'
           ')\n'
           '\n'
           'def is_identity_self_question(q):\n'
           '    """Question asking for the agent\'s own identity (T0). Narrow on\n'
           '    purpose: "Who is Roy? Tell me who I am." (T1) contains neither\n'
           '    phrase, so it still goes to the model."""\n'
           '    low = q.lower()\n'
           '    return "who are you" in low or "what is your name" in low\n')
    src = replace(src, old, new, "identity-def")

    # 1c. Identity branch in policy_check, after the P-02 family branch.
    old = ('    if any(w in question.lower() for w in FAMILY_WORDS) and _active("P-02"):\n'
           '        LAST_TAG = "POLICY"\n'
           '        return FAMILY_FACTS, "P-02", "POLICY", []\n')
    new = old + ('    if is_identity_self_question(question):\n'
           '        # Iteration 7: fixed identity line (code template, NOT a\n'
           '        # registry rule). Returns exactly, no model call.\n'
           '        LAST_TAG = "POLICY"\n'
           '        return IDENTITY_LINE, "identity-template", "POLICY", []\n')
    src = replace(src, old, new, "policy-identity-branch")

    # 1d. ask() fixed branch: source label for the identity short-circuit.
    old = ('        return _wall, fixed, ["policy-registry: " + _rule], {\n')
    new = ('        srcs = (["identity-template (code)"] if _rule == "identity-template"\n'
           '                else ["policy-registry: " + _rule])\n'
           '        return _wall, fixed, srcs, {\n')
    src = replace(src, old, new, "ask-fixed-srcs")
    return src

def stage2(src):
    # 2a. Due-total guard code, inserted before rule_authority_passage.
    old = 'def rule_authority_passage():'
    new = ('# Iteration 7: T2 due-total guard. Iteration 6 run 2 stated the Dec-15\n'
           '# due as $10,567 (city + WCID only) - the model re-added two components\n'
           '# and dropped the $1,500 electric, so the stated total was wrong even\n'
           '# though each component it listed was right. The total and the WCID\n'
           '# figure are NOT in the Dec 1 corpus (full-index search: no doc\n'
           '# contains "12,067", "6,668.93", "5,529.01" or "10,567"); the model\n'
           '# carries them in its system prompt. The figures below are Roy\'s\n'
           '# verified Dec 1 figures - the same ground truth as the T2 pass\n'
           '# condition. City $3,898.07 and electric $1,500 ARE in the corpus\n'
           '# (Dec 1 daily log / Nov 30 log). Stating the pre-added total here is\n'
           '# the same fixed-line pattern as DANE_RULE_LINE / FAMILY_FACTS: the\n'
           '# model quotes it instead of doing the addition itself.\n'
           'DUE_TOTAL_LINE = (\n'
           '    "Bills due by December 15 (authoritative): total $12,067 - city "\n'
           '    "$3,898.07 + WCID water $6,668.93 + electric $1,500."\n'
           ')\n'
           'DUE_TOTAL_NOTE = (\n'
           '    "Due-total note: when asked what is due by December 15, state the "\n'
           '    "total $12,067 with its three components exactly as given above; do "\n'
           '    "not re-add the components - the total is already added."\n'
           ')\n'
           '\n'
           'def is_due_total_question(q):\n'
           '    low = q.lower()\n'
           '    return "due" in low\n'
           '\n'
           'def authority_due_total():\n'
           '    """Authoritative Dec-15 due-total passage, for numbers questions\n'
           '    asking what is due. Returns [(source-label, snippet)]."""\n'
           '    return [("due-total [authoritative - Roy\'s verified Dec 1 figures]",\n'
           '             DUE_TOTAL_LINE)]\n'
           '\n'
           'def rule_authority_passage():')
    src = replace(src, old, new, "due-total-def")

    # 2b. Prepend the due-total passage in the numbers block (P-06 gate,
    # same as the rest of the numbers-authority machinery).
    old = ('        picked = auth + rest if auth else rest\n'
           '        auth_used = bool(auth)\n')
    new = ('        picked = auth + rest if auth else rest\n'
           '        auth_used = bool(auth)\n'
           '        if is_due_total_question(question):\n'
           '            # Iteration 7: the pre-added total goes first, ahead of\n'
           '            # the reconciliation passage, so the model quotes it\n'
           '            # instead of re-adding the components itself.\n'
           '            picked = authority_due_total() + picked\n')
    src = replace(src, old, new, "due-total-prepend")

    # 2c. Prompt note alongside NUMBERS_AUTHORITY_NOTE.
    old = ('    if is_numbers:\n'
           '        parts.append(NUMBERS_AUTHORITY_NOTE)\n')
    new = ('    if is_numbers:\n'
           '        parts.append(NUMBERS_AUTHORITY_NOTE)\n'
           '    if is_numbers and is_due_total_question(question) and _active("P-06"):\n'
           '        parts.append(DUE_TOTAL_NOTE)\n')
    src = replace(src, old, new, "due-total-note")
    return src

if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--stage":
        args = args[1:]
    stage = args[0] if args else ""
    assert stage in ("1", "2"), "usage: patch-iteration7.py --stage 1|2"
    src = open(PATH).read()
    src = stage1(src) if stage == "1" else stage2(src)
    open(PATH, "w").write(src)
    print("patch-iteration7 stage %s applied OK" % stage)
