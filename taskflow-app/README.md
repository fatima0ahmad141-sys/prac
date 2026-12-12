# TaskFlow

A task board with accounts: register, log in, and move your tasks from **To Do** to **Doing** to **Done**.
Every user sees only their own board, and an AI coach can summarize it for you.

**App:** https://taskflow-suhaib.pages.dev
**API docs:** https://taskflow-api-3oeb.onrender.com/docs

> The API runs on Render's free plan: after 15 minutes idle it sleeps, so the first request can take about a minute.

![CI](https://github.com/fatima0ahmad141-sys/prac/actions/workflows/ci.yml/badge.svg)

## Features

- Register and log in (passwords hashed with argon2, JWT tokens)
- Two users, two separate boards: someone else's task is a 404
- Add, move, edit and delete tasks, with a priority for each
- Search titles, filter by status or priority, and paginate with `?skip` and `?limit`
- **Summarize my board**: an AI coach (Groq) gives a 2-sentence summary, the next task and tips
- Tests for every endpoint, run by GitHub Actions on every push

## Architecture

```mermaid
flowchart LR
    B[Browser<br/>laptop or phone] -->|HTTPS| CF[Cloudflare Pages<br/>React + Vite]
    B -->|fetch + Bearer token| R[Render<br/>FastAPI in Docker]
    R -->|SQLAlchemy| DB[(Supabase<br/>PostgreSQL)]
    R -->|POST /ai/summary| G[Groq<br/>gpt-oss-20b]
    GH[GitHub] -->|push / PR| CI[Actions<br/>ruff · pytest · build]
    CI -->|green on main| R
    CI -->|green on main| CF
```

The AI key lives only on the server: React talks to our API, and the API talks to Groq.

## Run it locally

You need Python 3.12+ and Node.js 20+.

### 1. Backend (port 8000)

```bash
cd taskflow-app/backend
python -m venv .venv
.venv\Scripts\activate          # macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # then fill in the values
fastapi dev main.py
```

Open http://localhost:8000/docs to try every endpoint.

**`.env` values** (names only, never commit the real values):

| Name | What it is |
|---|---|
| `DATABASE_URL` | Supabase connection string. For a quick try without Supabase: `sqlite:///./taskflow.db` |
| `SECRET_KEY` | A long random string: `python -c "import secrets; print(secrets.token_hex(32))"` |
| `GROQ_API_KEY` | From console.groq.com → API Keys. Only needed for the AI summary |
| `ALLOWED_ORIGINS` | Frontend URLs allowed to call the API, comma-separated. Default `http://localhost:5173` |

### 2. Frontend (port 5173)

In a second terminal:

```bash
cd taskflow-app/frontend
npm install
npm run dev
```

Open http://localhost:5173, register, and start adding tasks.

### 3. Tests

```bash
cd taskflow-app/backend
pip install pytest
pytest -v
```

The tests use a SQLite file and a fake AI, so they need no internet, no Supabase and no keys.

### With Docker (optional)

```bash
cd taskflow-app/backend
docker build -t taskflow-api .
docker run -p 8000:8000 --env-file .env taskflow-api

# or the API + a local Postgres together:
docker compose up
```

## API

All `/tasks`, `/stats` and `/ai` endpoints need the header `Authorization: Bearer <token>`.

| Method | Path | Body | Success | Errors |
|---|---|---|---|---|
| GET | `/health` | -- | 200 | -- |
| POST | `/auth/register` | `UserCreate` (email, name, password) | 201 | 409, 422 |
| POST | `/auth/login` | form fields: `username`, `password` | 200 | 401 |
| GET | `/auth/me` | -- | 200 | 401 |
| GET | `/tasks?status=&priority=&q=&skip=&limit=` | -- | 200 | 401, 422 |
| GET | `/tasks/{id}` | -- | 200 | 401, 404 |
| POST | `/tasks` | `TaskCreate` (title, priority) | 201 | 401, 422 |
| PUT | `/tasks/{id}` | `TaskCreate` | 200 | 401, 404, 422 |
| PATCH | `/tasks/{id}` | `TaskUpdate` (any of title, priority, status) | 200 | 401, 404, 422 |
| DELETE | `/tasks/{id}` | -- | 204 | 401, 404 |
| POST | `/tasks/{id}/move` | -- (todo → doing → done) | 200 | 401, 404, 409 |
| GET | `/stats` | -- (count per status, SQL `GROUP BY`) | 200 | 401 |
| POST | `/ai/summary` | -- | 200 | 400, 401, 429, 502 |

### Every endpoint from the terminal

Real output from a local run. In Git Bash, `$TOKEN` is the `access_token` from the login answer: `TOKEN=eyJhbGciOi...`

```text
$ curl.exe -X POST http://localhost:8000/auth/register -H "Content-Type: application/json" -d '{"email":"sara@mail.com","name":"Sara","password":"secret123"}'
{"id":1,"email":"sara@mail.com","name":"Sara"}

$ curl.exe -X POST http://localhost:8000/auth/login -d "username=sara@mail.com&password=secret123"
{"access_token":"eyJhbGciOi...","token_type":"bearer"}

$ curl.exe http://localhost:8000/auth/me -H "Authorization: Bearer $TOKEN"
{"id":1,"email":"sara@mail.com","name":"Sara"}

$ curl.exe -X POST http://localhost:8000/tasks -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"title":"Write tests","priority":"high"}'
{"title":"Write tests","priority":"high","id":1,"status":"todo","created_at":"2026-12-12T16:06:21"}

$ curl.exe http://localhost:8000/tasks -H "Authorization: Bearer $TOKEN"
[{"title":"Write tests","priority":"high","id":1,"status":"todo","created_at":"2026-12-12T16:06:21"}]

$ curl.exe http://localhost:8000/tasks/1 -H "Authorization: Bearer $TOKEN"
{"title":"Write tests","priority":"high","id":1,"status":"todo","created_at":"2026-12-12T16:06:21"}

$ curl.exe -X PUT http://localhost:8000/tasks/1 -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"title":"Write more tests","priority":"medium"}'
{"title":"Write more tests","priority":"medium","id":1,"status":"todo","created_at":"2026-12-12T16:06:21"}

$ curl.exe -X PATCH http://localhost:8000/tasks/1 -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"status":"doing"}'
{"title":"Write more tests","priority":"medium","id":1,"status":"doing","created_at":"2026-12-12T16:06:21"}

$ curl.exe -X POST http://localhost:8000/tasks/1/move -H "Authorization: Bearer $TOKEN"
{"title":"Write more tests","priority":"medium","id":1,"status":"done","created_at":"2026-12-12T16:06:21"}

$ curl.exe "http://localhost:8000/tasks?q=TEST" -H "Authorization: Bearer $TOKEN"
[{"title":"Write more tests","priority":"medium","id":1,"status":"done","created_at":"2026-12-12T16:06:21"}]

$ curl.exe http://localhost:8000/stats -H "Authorization: Bearer $TOKEN"
{"todo":0,"doing":0,"done":1}

$ curl.exe -i -X DELETE http://localhost:8000/tasks/1 -H "Authorization: Bearer $TOKEN"
HTTP/1.1 204 No Content

$ curl.exe http://localhost:8000/tasks/1 -H "Authorization: Bearer $TOKEN"
{"detail":"Task not found"}

$ curl.exe -X POST http://localhost:8000/tasks -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"title":""}'
{"detail":[{"type":"string_too_short","loc":["body","title"],"msg":"String should have at least 1 character","input":"","ctx":{"min_length":1}}]}

$ curl.exe http://localhost:8000/tasks
{"detail":"Not authenticated"}
```

## Deploy

1. **API on Render**: New → Web Service → this repo. Root Directory `taskflow-app/backend`, Language Docker,
   Health Check Path `/health`. Environment: `DATABASE_URL`, `SECRET_KEY`, `GROQ_API_KEY`, `ALLOWED_ORIGINS`.
   Settings → Auto-Deploy → **After CI Checks Pass**.
2. **Frontend on Cloudflare Pages**: Root directory `taskflow-app/frontend`, preset React (Vite),
   build `npm run build`, output `dist`. Environment: `VITE_API_URL` = the Render URL (https, no trailing `/`).
   Without access to the repo's GitHub account, use **Direct Upload** instead: build with
   `VITE_API_URL=https://taskflow-api-3oeb.onrender.com npm run build`, then upload the `dist` folder
   (Workers & Pages → the project → Create deployment).
3. **Close the loop**: add the `pages.dev` URL to `ALLOWED_ORIGINS` on Render, then put both links at the top of this README.

## Project structure

```
taskflow-app/
├── backend/
│   ├── main.py            # the API: auth, tasks, stats, AI
│   ├── ai.py              # the Groq call and its answer schema
│   ├── models.py          # SQLAlchemy tables: users, tasks
│   ├── schemas.py         # Pydantic: what goes in and out
│   ├── security.py        # password hashing and JWT
│   ├── database.py        # the engine and sessions
│   ├── conftest.py        # test settings and the client fixture
│   ├── tests/             # pytest: auth, tasks, AI, security
│   ├── sql-practice.sql   # Day 8: ten SQL queries on this data
│   ├── Dockerfile · compose.yaml · .env.example
│   └── requirements.txt
└── frontend/
    └── src/
        ├── App.jsx        # Login or the board, depending on the token
        ├── api.js         # fetch + Bearer token
        ├── TasksPage.jsx  # loads, adds, moves and deletes tasks
        ├── AiSummary.jsx  # the "Summarize my board" button
        └── Login.jsx · Board.jsx · Column.jsx · TaskCard.jsx · TaskForm.jsx · Header.jsx
```
