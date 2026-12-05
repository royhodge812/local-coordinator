import sqlite3
con = sqlite3.connect('/home/muse/m3/index.db')
print('=== 5,529.01 ===')
for (src,) in con.execute("SELECT source FROM docs WHERE body LIKE '%5,529.01%'"):
    print('  in:', src)
print('=== Dec 1 daily log: lines with due / Dec 15 / 3,898 / WCID ===')
rows = con.execute("SELECT source, body FROM docs WHERE source LIKE '%2026-12-01.md%' ORDER BY source").fetchall()
for src, body in rows:
    print('--- SRC:', src)
    for line in body.splitlines():
        low = line.lower()
        if ('dec 15' in low or 'december 15' in low or '3,898' in line or 'wcid' in low or '6,668' in line or '12,067' in line):
            print('  ', line.strip()[:220])
con.close()
