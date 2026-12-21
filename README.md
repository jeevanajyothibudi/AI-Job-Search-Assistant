# AI Job Search Assistant 🚀

A full-stack job application tracker that parses your resume, scores how well you match each job, and turns your job hunt into an anime-style progression game, with XP, bounties and hunter ranks (E → S).

> **Status:** Phase 1 (foundation) complete. Phase 2 (smarter matching and deployment) is planned.

<!-- Add a dashboard screenshot or GIF here, for example: ![Dashboard](docs/dashboard.png) -->

## ✨ Features

- **Authentication:** registration and login with bcrypt-hashed passwords and JWT access tokens. Login is rate-limited.
- **Job tracking:** full CRUD for job applications (Saved, Applied, Interview, Offered, and more), scoped to the logged-in user.
- **Resume parsing:** upload a PDF resume (max 5 MB, validated by extension and file header). Skills are extracted with PyMuPDF and a curated skill list with aliases (ML, sklearn, DSA, and so on).
- **Resume-to-job matching:** paste a job description and get a match score, matched skills and missing skills.
- **Anime XP and bounty system:** each status change earns XP and bounty. Rewards are idempotent, so repeating an action never farms points.
- **Career dashboard:** level, hunter rank, rank progress, total XP and bounty.
- **Security hardening:** `SECRET_KEY` must be at least 32 bytes, CORS is restricted, and secrets live in `.env`.
- **Database migrations:** schema managed with Alembic.

## 🛠️ Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, Vite, React Router |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| Database | PostgreSQL, Alembic |
| Auth and security | JWT (python-jose), bcrypt (passlib), slowapi rate limiting |
| Resume parsing | PyMuPDF |

## 🧠 How matching works

1. The resume text is scanned for skills from a curated list (word-boundary regex, case-insensitive, with alias support; `C` is matched case-sensitively and never matches `C++` or `C#`).
2. The same extractor runs on the job description.
3. `match_score = matched skills / skills required by the job × 100`.

This is deterministic skill-based matching. Semantic matching is planned for Phase 2.

## 🎮 Reward rules

| Action | XP | Bounty |
|---|---|---|
| Saved | 10 | 1,000 |
| Applied | 50 | 5,000 |
| Interview | 100 | 10,000 |
| Offered | 500 | 50,000 |

Hunter ranks by total XP: **E** (0) → **D** (100) → **C** (250) → **B** (500) → **A** (1000) → **S** (2000). Level = XP ÷ 100 + 1.

## 🔗 API Overview

Interactive docs: `http://127.0.0.1:8000/docs`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Log in and receive a JWT |
| GET | `/auth/me` | Current user details |
| POST | `/jobs/` | Create a job application |
| GET | `/jobs/` | List your job applications |
| GET | `/jobs/{id}` | Get one job application |
| PATCH | `/jobs/{id}` | Update a job (status changes award XP) |
| DELETE | `/jobs/{id}` | Delete a job application |
| GET | `/jobs/{id}/match` | Match score against your resume |
| POST | `/resume/upload` | Upload a PDF resume and extract skills |
| GET | `/resume/me` | Get your parsed resume |
| GET | `/rewards/me` | XP, bounty, level and rank progress |
| GET | `/health` | Health check |

## 📂 Project Structure

```text
AI-Job-Search-Assistant/
├── backend/
│   ├── alembic/                # database migrations
│   ├── app/
│   │   ├── api/                # auth, job, resume, reward routes
│   │   ├── core/               # config, security, database, resume_parser, matcher, rate_limiter
│   │   ├── models/             # SQLAlchemy models
│   │   ├── schemas/            # Pydantic schemas
│   │   ├── services/           # reward_service
│   │   └── main.py
│   ├── alembic.ini
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/         # JobCard, CharacterStatus, SystemNotification, ProtectedRoute
│   │   ├── pages/              # Login, Register, Dashboard, JobForm, JobDetails, Resume
│   │   └── api.js
│   └── .env.example
└── README.md
```

## ⚙️ Setup

### Prerequisites
Python 3.11+, Node.js 18+, PostgreSQL.

### 1. Clone
```bash
git clone https://github.com/jeevanajyothibudi/AI-Job-Search-Assistant.git
cd AI-Job-Search-Assistant
```

### 2. Backend
```bash
cd backend
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1   |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create `backend/.env`:
```env
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=job_assistant

SECRET_KEY=generate_a_random_string_of_at_least_32_characters
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```
Generate a key with `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Never commit `.env`.

Create the database, run migrations and start the server:
```bash
# in psql: CREATE DATABASE job_assistant;
alembic upgrade head
python -m uvicorn app.main:app --reload
```

### 3. Frontend
```bash
cd frontend
cp .env.example .env     # VITE_API_URL=http://127.0.0.1:8000
npm install
npm run dev              # http://localhost:5173
```

## 🗺️ Roadmap

**Phase 1: Foundation ✅**
Auth, job management, resume upload and skill extraction, resume-to-job matching, anime XP system, security hardening, Alembic migrations.

**Phase 2: Planned**
- [ ] Semantic matching (TF-IDF cosine similarity) alongside skill overlap
- [ ] LLM-generated skill-gap advice and cover letter drafts
- [ ] Automated tests (pytest)
- [ ] Docker setup and live deployment

## 👩‍💻 Author

**Jeevana Jyothi Budi**
GitHub: [@jeevanajyothibudi](https://github.com/jeevanajyothibudi)