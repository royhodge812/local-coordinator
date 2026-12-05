#!/usr/bin/env python3
"""Iteration 5 fix-up: the reconciliation figures have NO cents
("True balance $4,240", not "$4,240.00"), so the cents-required regexes
never matched and authority_owed() returned None - the scrub never
engaged. Make cents optional in both amount patterns."""
path = '/home/muse/m3/m3_ask.py'
src = open(path).read()

old = 'AMOUNT_RE = re.compile(r"\\$([\\d,]+\\.\\d{2})")'
new = 'AMOUNT_RE = re.compile(r"\\$([\\d,]+(?:\\.\\d{2})?)")'
assert src.count(old) == 1, 'AMOUNT_RE anchor count != 1'
src = src.replace(old, new)

old = '        m = re.search(r"True balance \\$([\\d,]+\\.\\d{2})", body)'
new = '        m = re.search(r"True balance \\$([\\d,]+(?:\\.\\d{2})?)", body)'
assert src.count(old) == 1, 'authority_owed regex anchor count != 1'
src = src.replace(old, new)

open(path, 'w').write(src)
print('fix-up OK')
