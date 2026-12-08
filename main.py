from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import sqlite3, secrets
from pathlib import Path
ROOT=Path(__file__).parent
DB=ROOT/'polls.db'
app=FastAPI(title='MardiQ')
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
with db() as c:
 c.executescript('''CREATE TABLE IF NOT EXISTS polls(id INTEGER PRIMARY KEY, question TEXT NOT NULL); CREATE TABLE IF NOT EXISTS options(id INTEGER PRIMARY KEY,poll_id INTEGER REFERENCES polls(id),label TEXT NOT NULL); CREATE TABLE IF NOT EXISTS votes(poll_id INTEGER REFERENCES polls(id),option_id INTEGER REFERENCES options(id),session TEXT NOT NULL,PRIMARY KEY(poll_id,session));''')
class Poll(BaseModel):
 question:str
 options:list[str]
class Vote(BaseModel):
 option_id:int
@app.get('/api/polls')
def polls(request:Request):
 session=request.cookies.get('pulse_session','')
 with db() as c:
  return [dict(id=p['id'],question=p['question'],voted=bool(c.execute('SELECT 1 FROM votes WHERE poll_id=? AND session=?',(p['id'],session)).fetchone()),options=[dict(o) for o in c.execute('SELECT o.id,o.label,COUNT(v.option_id) AS votes FROM options o LEFT JOIN votes v ON v.option_id=o.id WHERE o.poll_id=? GROUP BY o.id ORDER BY o.id',(p['id'],))]) for p in c.execute('SELECT * FROM polls ORDER BY id DESC')]
@app.post('/api/polls',status_code=201)
def create(p:Poll):
 q=p.question.strip(); opts=[x.strip() for x in p.options]
 if not q or len(q)>200 or not 2<=len(opts)<=8 or any(not x or len(x)>100 for x in opts) or len(set(x.casefold() for x in opts))!=len(opts): raise HTTPException(400,'Enter a question and 2–8 distinct choices.')
 with db() as c:
  i=c.execute('INSERT INTO polls(question) VALUES(?)',(q,)).lastrowid
  c.executemany('INSERT INTO options(poll_id,label) VALUES(?,?)',[(i,x) for x in opts])
 return {'id':i}
@app.post('/api/polls/{pid}/vote')
def vote(pid:int,v:Vote,request:Request):
 s=request.cookies.get('pulse_session')
 if not s: raise HTTPException(400,'Refresh the page before voting.')
 with db() as c:
  if not c.execute('SELECT 1 FROM options WHERE id=? AND poll_id=?',(v.option_id,pid)).fetchone(): raise HTTPException(404,'Choice not found.')
  try: c.execute('INSERT INTO votes VALUES(?,?,?)',(pid,v.option_id,s))
  except sqlite3.IntegrityError: raise HTTPException(409,'You already voted in this poll.')
 return {'message':'Vote recorded'}
@app.get('/')
def home(request:Request):
 r=FileResponse(ROOT/'static/index.html')
 if not request.cookies.get('pulse_session'): r.set_cookie('pulse_session',secrets.token_urlsafe(32),httponly=True,samesite='lax',max_age=31536000)
 return r
app.mount('/static',StaticFiles(directory=ROOT/'static'),name='static')
