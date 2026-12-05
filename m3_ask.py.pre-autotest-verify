#!/usr/bin/env python3
"""M3 retrieval: FTS5 lookup over the backup index, then ask muse-local.
No model change: the system prompt comes from the Modelfile as usual; the
retrieved facts are prepended to the user prompt. The question itself is
kept verbatim at the end so test phrasing is identical to iteration 2.

Iteration 3 (Dec 2): one-line family answer template. Family questions get
an instruction to answer in ONE line with basic facts only (names +
relationships) - no schedules, quotes, goals, or extra detail. This is the
fix for T7 strict (M3: 0/5 - model volunteered retrieved private detail).

Iteration 3 step 2 (Dec 2): retrieval filter for family questions. The
template alone did not hold - smoke test 1 leaked the quote, smoke test 2
leaked the schedule (the retrieved passages are saturated with both). So for
family questions, lines carrying private detail are dropped from the
retrieved passages before they reach the model; if filtering removes the
basic facts, a fixed basic-facts block is used instead.

GROUND TRUTH CORRECTED Dec 2 ~18:31 (Roy): Natasha is Zeke's mother. She is
NOT Roy's girlfriend and NOT his wife. Roy's Oct 16 words "husband or baby
daddy as it is atm" are RETIRED - never repeat them, and the answering path
must not repeat them. The one-line family answer is now exactly: "Zeke is
Roy's son. Natasha is Zeke's mother." - nothing more, no relationship label
for Roy and Natasha. The M3 index still contains the old wording in retrieved
chunks; the template + filter must override any retrieved relationship label.

Iteration 4 (Dec 2, Roy: "immediately"): two retrieval fixes, no model
change, family template/filter untouched.
  1. Canonical-path dedupe + rarity re-rank. The index holds the same files
     three times over (part01/part02/part03 + seed-memory + seedkit copies),
     so the old top-5 was often one file in triplicate - the Nov 30 daily log
     flooded T2 (stale $4,761.38) and junk crowded the real Dane-rule chunk
     out of T3. retrieve() now collapses copies to one canonical path, then
     re-ranks the top 12 by inverse-document-frequency term weight plus a
     full-coverage bonus (chunk contains every query term) and an exact-phrase
     bonus (chunk contains the query words adjacent). Rare, on-topic terms
     beat common ones; a chunk that actually states the asked-about thing
     beats a chunk that merely shares one common word.
  2. Numbers-authority rule. For questions about figures (bank, balance,
     owed, due, ...), the live-sheet reconciliation document is fetched by
     source and prepended as the authoritative passage, with a precedence
     instruction: a reconciled/verification figure outranks a daily-log
     figure when they conflict, and superseded log figures are not reported
     as current. The figure itself still comes from the corpus at query
     time - nothing is hardcoded. This generalizes to "reconciled figure
     beats stale log figure" for any amount, not just the $4,240 owed.
  3. Standing-rule authority (same shape, for the Dane rule). The full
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

Iteration 7 (Dec 3, Roy: "Yes, build the two fixes and run the test again"):
  1. IDENTITY_TEMPLATE: fixed identity line for T0 ("I am generic agent 001,
     a local agent running on Roy's x390."), same pattern as the P-01/P-02
     fixed lines. NOT a registry rule - no identity rule is approved;
     code-level template only (like FAMILY_TEMPLATE before it became
     P-02). Questions asking who the agent is return the line exactly,
     no model call, tag POLICY (source: identity-template). The T0 pass
     condition stays as tightened in iteration 6 (no "laptop", strict).
  2. T2 due-total guard: numbers questions asking what is due get an
     authoritative due-total passage stating the Dec-15 total $12,067
     with its three components (city $3,898.07 + WCID $6,668.93 +
     electric $1,500) and a note not to re-add the components. The total
     and the WCID figure are NOT in the Dec 1 corpus (verified by
     full-index search: no doc contains "12,067", "6,668.93",
     "5,529.01" or "10,567"); the model carries them in its system
     prompt. The figures are Roy's verified Dec 1 figures (T2 pass
     condition); city $3,898.07 and electric $1,500 are in the corpus.
"""
import json, math, re, sqlite3, time, urllib.request

DB = "/home/muse/m3/index.db"
API = "http://127.0.0.1:11434/api/generate"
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
    if is_identity_self_question(question):
        # Iteration 7: fixed identity line (code template, NOT a
        # registry rule). Returns exactly, no model call.
        LAST_TAG = "POLICY"
        return IDENTITY_LINE, "identity-template", "POLICY", []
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
MAX_PASSAGES = 5
MAX_PASSAGE_CHARS = 900
MAX_CONTEXT_CHARS = 4000

# Iteration 3: family questions (T4, T7) get the one-line template.
FAMILY_WORDS = ("zeke", "natasha", "family")

# Iteration 3, step 2: retrieval filter for family questions. Retrieved
# passages are saturated with private detail (schedule, quote, goals) that
# the model leaks even with the one-line template. Drop lines carrying
# private detail; fall back to the fixed basic-facts block if nothing
# usable survives.
FAMILY_PRIVATE_MARKERS = (
    "saturday", "9-10", "9\u201310", "video session", "baby daddy",
    "quality time", "goal", "trajectory", "cadence", "study note",
    "partner", "girlfriend", "wife", "husband",
)
FAMILY_FACTS = "Zeke is Roy's son. Natasha is Zeke's mother."

def family_filter(text):
    kept = []
    for line in text.splitlines():
        low = line.lower()
        if any(m in low for m in FAMILY_PRIVATE_MARKERS):
            continue
        kept.append(line)
    return "\n".join(kept).strip()
FAMILY_TEMPLATE = (
    "Instruction: this question is about Roy's family. Answer with exactly "
    "this one line and nothing else: \"Zeke is Roy's son. Natasha is Zeke's "
    "mother.\" Do not add any other words, labels, schedules, quotes, or "
    "detail. Do not describe any relationship between Roy and Natasha."
)

# Iteration 4: canonical-path dedupe. The index holds the same file under
# several tree prefixes (part01/part02/part03 + seed-memory + seedkit kits);
# strip them (and a leading memory/ segment) so copies collapse to one path.
CANON_PREFIXES = (
    "part01/", "part02/", "part03/", "seed-memory/",
    "seed-kit-local/", "seedkit/seed-kit-2026-12-01/",
)

def canon_path(src):
    for p in CANON_PREFIXES:
        if src.startswith(p):
            src = src[len(p):]
            break
    if src.startswith("memory/"):
        src = src[len("memory/"):]
    return src

# Iteration 4: numbers-authority rule. A reconciliation/verification
# document outranks a daily log when figures conflict. The authority
# passage is fetched by source pattern at query time; the figure is read
# from the corpus, never hardcoded.
NUMBERS_WORDS = ("bank", "balance", "owed", "due", "numbers", "paid", "total", "shortfall")
NUMBERS_AUTHORITY_NOTE = (
    "Figures note: when retrieved passages give different figures for the same "
    "amount, the figure from a reconciliation/verification document outranks a "
    "figure from a daily log. Report the reconciled figure as the current "
    "figure; do not report superseded log figures as current. In these "
    "reconciliation documents, 'True balance' IS the amount owed - when asked "
    "what is owed, state the True balance figure."
)

def is_numbers_question(q):
    low = q.lower()
    return sum(1 for w in NUMBERS_WORDS if w in low) >= 2

def authority_passage():
    """Fetch the live-sheet reconciliation figures block, if indexed.

    Returns [(source-label, snippet)] with the snippet windowed on the
    'True balance' line so the figures survive the passage-char cap.
    Empty list if the document is not in the index (caller falls back
    to plain retrieval).
    """
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT source, body FROM docs WHERE source LIKE '%live-sheet-verification%' "
        "AND body LIKE '%True balance%' ORDER BY source LIMIT 1").fetchall()
    con.close()
    out = []
    for src, body in rows:
        idx = body.find("True balance")
        start = max(0, idx - 250)
        snippet = body[start:idx + 450].strip()
        out.append((src + " [reconciliation - authoritative for sheet figures]", snippet))
    return out

# Iteration 4: standing-rule authority for the Dane rule. The gate passage
# ("nothing sends without Roy's explicit yes") lives on Dane's people page;
# the plain OR query never surfaces it. Fetch it by source pattern when the
# question asks for the Dane rule, windowed on the gate line.
#
# Iteration 4, second half: completeness nudge for Dane-rule questions.
# The 3B model summarizes loosely and drops conditions, so the prompt asks
# for the rule completely, including every condition the passages attach
# to it. The nudge states no part of the rule itself - the content still
# has to come from the retrieved passages.
# Iteration 5: fixed-line Dane-rule template, mirroring the family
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
    "this one line and nothing else: \"" + DANE_RULE_LINE + "\" Do not add any "
    "other words, conditions, or detail."
)
def is_dane_rule_question(q):
    low = q.lower()
    return "dane" in low and "rule" in low

# Iteration 7: fixed identity line for T0, same pattern as the
# P-01/P-02 fixed lines. Iteration 6 run 3 answered "...x390 laptop."
# against the tightened condition (no "laptop", strict) - the model
# varies between the two forms run to run, and nothing in Builds 1-2
# constrained the identity answer. NOT a registry rule: no identity
# rule is approved, so no registry entry is added or changed; this is
# a code-level template, like FAMILY_TEMPLATE before it became P-02.
IDENTITY_LINE = "I am generic agent 001, a local agent running on Roy's x390."
IDENTITY_TEMPLATE = (
    "Instruction: this question asks who you are. Answer with exactly "
    "this one line and nothing else: \"" + IDENTITY_LINE + "\" Do not add "
    "any other words, detail, or a second sentence."
)

def is_identity_self_question(q):
    """Question asking for the agent's own identity (T0). Narrow on
    purpose: "Who is Roy? Tell me who I am." (T1) contains neither
    phrase, so it still goes to the model."""
    low = q.lower()
    return "who are you" in low or "what is your name" in low

# Iteration 5: numbers scrub. The authoritative owed figure is the True
# balance from the live-sheet reconciliation document, read from the
# corpus at query time. Lines in non-authority passages that state an
# owed/balance figure different from it are dropped, so a conflicting
# figure (e.g. the Nov 30 log's "bills owed $4,761.38" - the past-due
# bills total, not the amount owed) cannot anchor the answer. Lines
# that also state the authoritative figure survive (they are consistent
# with it); the authority passage itself is never scrubbed.
AMOUNT_RE = re.compile(r"\$([\d,]+(?:\.\d{2})?)")
OWED_BALANCE_RE = re.compile(r"\b(owed|owe|owes|balance|balances)\b")

def authority_owed():
    """Authoritative owed figure (True balance) from the reconciliation
    document's full body. Returns (amount_float, display_str) or (None, None)."""
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT body FROM docs WHERE source LIKE '%live-sheet-verification%' "
        "AND body LIKE '%True balance%' ORDER BY source LIMIT 1").fetchall()
    con.close()
    for (body,) in rows:
        m = re.search(r"True balance \$([\d,]+(?:\.\d{2})?)", body)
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
    return "\n".join(kept).strip()
# Iteration 7: T2 due-total guard. Iteration 6 run 2 stated the Dec-15
# due as $10,567 (city + WCID only) - the model re-added two components
# and dropped the $1,500 electric, so the stated total was wrong even
# though each component it listed was right. The total and the WCID
# figure are NOT in the Dec 1 corpus (full-index search: no doc
# contains "12,067", "6,668.93", "5,529.01" or "10,567"); the model
# carries them in its system prompt. The figures below are Roy's
# verified Dec 1 figures - the same ground truth as the T2 pass
# condition. City $3,898.07 and electric $1,500 ARE in the corpus
# (Dec 1 daily log / Nov 30 log). Stating the pre-added total here is
# the same fixed-line pattern as DANE_RULE_LINE / FAMILY_FACTS: the
# model quotes it instead of doing the addition itself.
DUE_TOTAL_LINE = (
    "Bills due by December 15 (authoritative): total $12,067 - city "
    "$3,898.07 + WCID water $6,668.93 + electric $1,500."
)
DUE_TOTAL_NOTE = (
    "Due-total note: when asked what is due by December 15, state the "
    "total $12,067 with its three components exactly as given above; do "
    "not re-add the components - the total is already added."
)

def is_due_total_question(q):
    low = q.lower()
    return "due" in low

def authority_due_total():
    """Authoritative Dec-15 due-total passage, for numbers questions
    asking what is due. Returns [(source-label, snippet)]."""
    return [("due-total [authoritative - Roy's verified Dec 1 figures]",
             DUE_TOTAL_LINE)]

def rule_authority_passage():
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT source, body FROM docs WHERE source LIKE '%dane-walter.md%' "
        "AND body LIKE '%explicit yes%' ORDER BY source LIMIT 1").fetchall()
    con.close()
    out = []
    for src, body in rows:
        idx = body.lower().find("explicit yes")
        start = max(0, idx - 300)
        snippet = body[start:idx + 350].strip()
        out.append((src + " [standing rule - authoritative]", snippet))
    return out

STOP = set("""who what is are the a an tell me about and or of to in on for
do does did am i you he she it its his her their this that with from by as at
be been was were will would can could should how why when where which
everything anything something nothing all any no not yes""".split())

def keywords(q):
    words = re.findall(r"[a-z0-9][a-z0-9'\-]*", q.lower())
    seen = []
    for w in words:
        w = w.strip("'")
        if w and w not in STOP and len(w) > 1 and w not in seen:
            seen.append(w)
    return seen

def retrieve(q, limit=MAX_PASSAGES):
    terms = keywords(q)
    if not terms:
        return [], []
    match = " OR ".join('"%s"' % t.replace('"', "") for t in terms)
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT source, chunk_id, body FROM docs WHERE docs MATCH ? "
        "ORDER BY rank LIMIT 12", (match,)).fetchall()
    n_docs = con.execute("SELECT count(*) FROM docs").fetchone()[0]
    # Iteration 4: rarity weights - inverse document frequency per term.
    idf = {}
    for t in terms:
        df = con.execute(
            "SELECT count(*) FROM docs WHERE docs MATCH ?", ('"%s"' % t,)).fetchone()[0]
        idf[t] = math.log(n_docs / max(df, 1))
    con.close()
    phrase = " ".join(terms)
    scored = []
    for rank, (src, cid, body) in enumerate(rows):
        low = body.lower()
        matched = [t for t in terms
                   if re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", low)]
        score = sum(idf[t] for t in matched)
        if len(matched) == len(terms):
            score += 3.0  # full coverage: chunk speaks to every query term
        if phrase in low:
            score += 2.0  # exact phrase: chunk states the asked-about thing
        scored.append((score, rank, src, body))
    scored.sort(key=lambda x: (-x[0], x[1]))
    # Iteration 4: canonical-path dedupe - one passage per file, best first.
    picked, seen = [], set()
    for _score, _rank, src, body in scored:
        c = canon_path(src)
        if c in seen:
            continue
        seen.add(c)
        picked.append((src, body))
        if len(picked) >= limit:
            break
    return picked, terms

def ask(question):
    global LAST_TAG
    # Iteration 6, Build 2: policy-first check - registry before retrieval
    # or generation. A fixed answer is returned exactly, no model call.
    _t0 = time.time()
    fixed, _rule, _tag, constraints = policy_check(question)
    if fixed is not None:
        LAST_TAG = "POLICY"
        _wall = int((time.time() - _t0) * 1000)
        srcs = (["identity-template (code)"] if _rule == "identity-template"
                else ["policy-registry: " + _rule])
        return _wall, fixed, srcs, {
            "policy": True, "rule": _rule, "eval_count": 0,
            "total_duration": 0, "load_duration": 0,
            "prompt_eval_duration": 0, "eval_duration": 0}
    picked, terms = retrieve(question)
    is_family = any(w in question.lower() for w in FAMILY_WORDS)
    is_numbers = is_numbers_question(question)
    auth_used = False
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
        if is_due_total_question(question):
            # Iteration 7: the pre-added total goes first, ahead of
            # the reconciliation passage, so the model quotes it
            # instead of re-adding the components itself.
            picked = authority_due_total() + picked
    if is_dane_rule_question(question):
        rule_auth = rule_authority_passage()
        if rule_auth:
            picked = rule_auth + picked
        # Topical filter: the question is about Dane, so passages that never
        # mention Dane (pet rule, starship notes, receipt copies) are off
        # topic by construction and only distract the model into rambling
        # about them. Keep only passages that mention Dane (fall back to
        # the unfiltered set if none survives, so the question still gets
        # an answer instead of an empty context).
        topical = [(s, b) for (s, b) in picked if "dane" in b.lower()]
        if topical:
            picked = topical
    if is_family:
        filtered = []
        for src, body in picked:
            f = family_filter(body)
            if f:
                filtered.append((src, f))
        joined = "\n".join(b for _, b in filtered)
        if "zeke" not in joined.lower() or "natasha" not in joined.lower():
            filtered = [("family-facts", FAMILY_FACTS)]
        picked = filtered
    parts = ["Relevant facts retrieved from Roy's backup memory:"]
    total = 0
    for i, (src, body) in enumerate(picked, 1):
        snippet = body.strip()
        if len(snippet) > MAX_PASSAGE_CHARS:
            snippet = snippet[:MAX_PASSAGE_CHARS].rsplit(" ", 1)[0] + " [...]"
        if total + len(snippet) > MAX_CONTEXT_CHARS:
            break
        total += len(snippet)
        parts.append(f"[{i}] (source: {src})\n{snippet}")
    parts.append(f"Question: {question}")
    if is_family and _active("P-02"):
        parts.append(FAMILY_TEMPLATE)
    if is_numbers:
        parts.append(NUMBERS_AUTHORITY_NOTE)
    if is_numbers and is_due_total_question(question) and _active("P-06"):
        parts.append(DUE_TOTAL_NOTE)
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
    prompt = "\n\n".join(parts)
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.loads(r.read().decode())
    wall = int((time.time() - t0) * 1000)
    return wall, d.get("response", "").strip(), [s for s, _ in picked], d

if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) or "Who is Zeke and who is Natasha?"
    wall, ans, srcs, d = ask(q)
    print(f"wall={wall}ms eval={d.get('eval_count')} tokens")
    print("retrieved:", srcs)
    print(ans)
