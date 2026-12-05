import sqlite3
con = sqlite3.connect('/home/muse/m3/index.db')
for (src,) in con.execute("SELECT source FROM docs WHERE body LIKE '%12,067%'"):
    print('12067 in:', src)
print('---')
for (src,) in con.execute("SELECT source FROM docs WHERE body LIKE '%10,567%'"):
    print('10567 in:', src)
print('--- reconciliation doc due windows ---')
rows = con.execute("SELECT source, body FROM docs WHERE source LIKE '%live-sheet-verification%' AND body LIKE '%True balance%' ORDER BY source LIMIT 1").fetchall()
for src, body in rows:
    print('SRC:', src)
    for kw in ('12,067', 'Total due', 'due by December 15', '1,500'):
        i = body.find(kw)
        if i >= 0:
            print('--- around %r @%d ---' % (kw, i))
            print(body[max(0, i-150):i+300].replace('\n', ' | '))
            break
    # also print every line containing 'due' (case-insensitive) up to 8 lines
    print('--- all due lines ---')
    n = 0
    for line in body.splitlines():
        if 'due' in line.lower() and n < 8:
            print(repr(line[:200]))
            n += 1
con.close()
