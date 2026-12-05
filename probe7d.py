import sqlite3
con = sqlite3.connect('/home/muse/m3/index.db')
for frag in ('5529', '6668', '668.93', '529.01'):
    print('=== %s ===' % frag)
    found = 0
    for (src,) in con.execute("SELECT source FROM docs WHERE body LIKE ?", ('%' + frag + '%',)):
        print('  in:', src)
        found += 1
        if found > 6:
            break
    if found == 0:
        print('  (none)')
print('=== WCID due lines in Dec 1 docs ===')
for src, body in con.execute("SELECT source, body FROM docs WHERE source LIKE '%2026-12-01.md%'"):
    for line in body.splitlines():
        low = line.lower()
        if 'wcid' in low and ('due' in low or '$' in line):
            print('  %s :: %s' % (src.split('/')[-1], line.strip()[:200]))
con.close()
