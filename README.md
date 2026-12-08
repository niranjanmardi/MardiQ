# MardiQ
CodeNova Batch 02 — Task 3. A responsive polling platform with an original dark glass interface, light appearance option, multiple choices, session-based duplicate prevention and results refreshed every five seconds.

## Run
Python 3.10+ required. From this folder:
```
python -m pip install -r requirements.txt
python seed.py
python -m uvicorn main:app --reload
```
Open http://localhost:8000. No Node.js or paid services needed. SQLite initializes automatically.

## Architecture
Browser (HTML/CSS/JS) → FastAPI REST API → SQLite.

```mermaid
erDiagram
 POLLS ||--o{ OPTIONS : contains
 POLLS ||--o{ VOTES : receives
 OPTIONS ||--o{ VOTES : selected
```
Votes have a composite primary key (poll_id, session). The server checks that the option belongs to the poll. A browser cookie identifies the session; clearing cookies or switching browsers permits another vote. This is not identity verification. Results use largest-remainder rounding to sum to 100% when votes exist.

## API
- GET / : app and session cookie
- GET /api/polls : polls, options, counts and session voting status
- POST /api/polls : question and options array
- POST /api/polls/{id}/vote : option_id

## Demo checklist
Create a poll, vote, try a second vote, open another browser session, observe refreshed results, restart server and verify persistence. Capture genuine screenshots of creation, voting and results and add them here before submission. Do not commit polls.db.

## Branding
Made by Mardi. Original vector app icon included at `static/logo.svg`.
