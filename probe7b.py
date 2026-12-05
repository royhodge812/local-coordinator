import sqlite3, re
con = sqlite3.connect('/home/muse/m3/index.db')
for fig in ('3,898.07', '6,668.93'):
    print('=== %s ===' % fig)
    for (src,) in con.execute("SELECT source FROM docs WHERE body LIKE ?", ('%' + fig + '%',)):
        print('  in:', src)
print('=== 1,500 electric context ===')
for src, body in con.execute("SELECT source, body FROM docs WHERE body LIKE '%1,500%' LIMIT 20"):
    for line in body.splitlines():
        if '1,500' in line and ('electric' in line.lower() or 'due' in line.lower() or 'dec' in line.lower()):
            print('  %s :: %s' % (src, line.strip()[:180]))
print('=== 1,600 electric context ===')
for src, body in con.execute("SELECT source, body FROM docs WHERE body LIKE '%1,600%' LIMIT 20"):
    for line in body.splitlines():
        if '1,600' in line and 'electric' in line.lower():
            print('  %s :: %s' % (src, line.strip()[:180]))
print('=== lines with 12,067 anywhere (regex on all docs) ===')
n = 0
for src, body in con.execute("SELECT source, body FROM docs"):
    if '12,067' in body or '12067' in body:
        print('  FOUND:', src)
        n += 1
print('total docs with 12067:', n)
con.close()
