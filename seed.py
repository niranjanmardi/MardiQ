from main import db
with db() as c:
 if not c.execute('SELECT 1 FROM polls LIMIT 1').fetchone():
  p=c.execute('INSERT INTO polls(question) VALUES(?)',('Which technology should we learn next?',)).lastrowid
  c.executemany('INSERT INTO options(poll_id,label) VALUES(?,?)',[(p,x) for x in ['Python','React','SQL']])
