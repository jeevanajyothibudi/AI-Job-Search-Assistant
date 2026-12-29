# AI Job Search Assistant 🚀

A full-stack job search and application tracking platform that discovers job opportunities, extracts resume skills, calculates resume-to-job match scores, and gamifies the job search experience with anime-inspired themes, XP, bounties and hunter ranks.

> **Status:** Core application, job discovery, resume matching and gamified dashboard implemented. Further enhancements and deployment planned.

## ✨ Features

- **Authentication:** Registration and login with bcrypt-hashed passwords, JWT access tokens and login rate limiting.
- **Live Job Discovery:** Discover external job opportunities using public Greenhouse, Lever, Ashby, Jobicy and Himalayas job boards.
- **Job Filtering:** Search opportunities and filter by experience.
- **Application Tracking:** Create, view, update and delete job applications.
- **Resume Parsing:** Upload PDF resumes and extract technical skills using PyMuPDF.
- **Skill Matching:** Calculate match scores and identify matched and missing skills using deterministic keyword-based matching.
- **Anime Dashboard:** Switch between Arise and Grand Line themes.
- **Gamification:** Earn XP, bounties, levels and hunter ranks based on application progress.
- **Duplicate Prevention:** External job identity tracking helps prevent duplicate saved opportunities.
- **Security:** Restricted CORS, environment-based secrets and authenticated endpoints.
- **Database Migrations:** Schema management using Alembic.

## 📸 Dashboard Preview

### ⚔️ Arise Mode

![Arise Dashboard](docs/arise-dashboard.png)



### 🔍 Job Discovery

![Job Discovery](docs/job-discovery.png)

## 🛠️ Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, Vite, React Router |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| Database | PostgreSQL, Alembic |
| Authentication | JWT, bcrypt, passlib |
| Rate Limiting | slowapi |
| Resume Parsing | PyMuPDF |
| Job Discovery | Greenhouse, Lever, Ashby, Jobicy and Himalayas public APIs |
| Skill Matching | Python, Regular Expressions, Skill Aliases |
| Version Control | Git, GitHub |

## 🧠 How Matching Works

1. Extract text from the uploaded PDF resume.
2. Identify technical skills using a curated skill list, regular expressions and aliases.
3. Extract required skills from the job description.
4. Compare resume skills against job requirements.
5. Calculate the match score and display matched and missing skills.

**Match Score = (Matched Skills / Required Skills) × 100**

The current implementation uses deterministic keyword-based matching. Machine learning, semantic matching and LLM integration are future enhancements.

## 🎮 Reward System

| Action | XP | Bounty |
|---|---:|---:|
| Saved | 10 | 1,000 |
| Applied | 50 | 5,000 |
| Interview | 100 | 10,000 |
| Offered | 500 | 50,000 |

Rewards are idempotent, preventing repeated actions from generating duplicate rewards.

### Hunter Ranks

| Rank | Required XP |
|---|---:|
| E | 0 |
| D | 100 |
| C | 250 |
| B | 500 |
| A | 1,000 |
| S | 2,000 |

## 🔗 API Overview

Interactive API documentation: http://127.0.0.1:8000/docs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | Login and receive JWT |
| GET | `/auth/me` | Current user details |
| GET | `/discover/jobs` | Discover external job opportunities |
| POST | `/jobs/` | Create or save a job |
| GET | `/jobs/` | List tracked jobs |
| GET | `/jobs/{id}` | Retrieve job details |
| PATCH | `/jobs/{id}` | Update job application |
| DELETE | `/jobs/{id}` | Delete a job |
| GET | `/jobs/{id}/match` | Resume-to-job match score |
| POST | `/resume/upload` | Upload and parse resume |
| GET | `/resume/me` | Retrieve parsed resume |
| GET | `/rewards/me` | Retrieve XP, bounty and rank |
| GET | `/health` | Health check |

## 📂 Project Structure

```text
AI-Job-Search-Assistant/
├── backend/
│   ├── alembic/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── alembic.ini
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   └── anime/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── api.js
│   └── .env.example
├── docs/
└── README.md
```

## ⚙️ Local Setup

### Prerequisites

- Python 3.11+
- Node.js compatible with the installed Vite version
- PostgreSQL

### 1. Clone the Repository

```bash
git clone https://github.com/jeevanajyothibudi/AI-Job-Search-Assistant.git
cd AI-Job-Search-Assistant
```

### 2. Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

For macOS/Linux, activate the virtual environment using:

```bash
source .venv/bin/activate
```

Create a `backend/.env` file:

```env
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=job_assistant

SECRET_KEY=your_generated_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

```

Generate a secure secret key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```


Never commit actual API keys, database passwords or `.env` files.

Create the PostgreSQL database:

```sql
CREATE DATABASE job_assistant;
```

Run migrations and start the backend:

```bash
alembic upgrade head
python -m uvicorn app.main:app --reload
```

Backend: http://127.0.0.1:8000

### 3. Frontend Setup

Open a new terminal from the project root:

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Ensure the frontend environment contains:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Frontend: http://localhost:5173

## 🧪 Testing

Current validation includes:

- Frontend production build
- Frontend lint checks
- Job discovery test scripts
- Experience filtering test scripts

Live API and database integration testing should also be performed before production deployment.

## 🗺️ Roadmap

### Implemented

- [x] Authentication and authorization
- [x] Job application management
- [x] PDF resume parsing
- [x] Keyword-based skill matching
- [x] Anime-themed dashboard
- [x] XP and bounty reward system
- [x] PostgreSQL database integration
- [x] Alembic migrations
- [x] External job discovery
- [x] Experience filtering
- [x] Duplicate job prevention

### Future Enhancements

- [ ] Improve skill extraction accuracy
- [ ] Strengthen registration validation
- [ ] Semantic resume matching
- [ ] AI-generated skill-gap recommendations
- [ ] AI-generated cover letter drafts
- [ ] Assisted job application workflows
- [ ] Comprehensive automated testing
- [ ] Docker containerization
- [ ] Cloud deployment

## 👩‍💻 Author

**Jeevana Jyothi Budi**

GitHub: [@jeevanajyothibudi](https://github.com/jeevanajyothibudi)

---

Built with Python, React and a love for anime. ⚔️🏴‍☠️
### Multi-provider discovery and alerts

The default public boards are Twilio, Cloudflare, Rubrik and Stripe. Set
`GREENHOUSE_BOARDS` to a comma-separated list of board tokens to override them.
Lever starts with Sprinto (`LEVER_BOARDS=Sprinto`), and Ashby starts with
Sarvam (`ASHBY_BOARDS=sarvam`). These are free, read-only public APIs for
configured employer boards, not global job search APIs. Set either board
variable to a comma-separated list of employer board names, or an empty string
to disable that provider. No API key is required. Only public, listed Ashby
postings are included.

Search combines the available boards and matches title words and a location
substring. The date filter uses Greenhouse `first_published` and Ashby
`publishedAt` (last publication, which can be a republication). Lever's
`createdAt` does not establish publication time; Lever and any other undated
jobs appear only with Any time (the default). The hourly alert excludes undated
postings and prevents repeat alerts using the provider and external job ID.
New providers open the employer's application form for manual completion;
the Chrome autofill extension remains Greenhouse-only.
The worker checks only the previous hour at 10:00, 14:30, 18:00 and 22:30 IST.
Jobs outside those windows remain searchable. No new listings means no alert.
A match requires at least 60% coverage of recognized job skills.

### Remote jobs (India / APAC)

Choose **Remote — India / APAC** in Discover Jobs, or enter `Remote India` as
the location. A blank location or India also includes the remote providers;
city-specific searches do not request the remote feeds. Generic `Remote`
includes the same curated feeds plus remote employer-board jobs worldwide.

- **Jobicy**: free public `/api/jobs` feed, targeting APAC and Anywhere
  (there is no India-only geography slug). Refresh at most once per hour per
  running backend process, with up to three cursor pages of 100 per refresh.
  No scheduled polling. Publication dates are real but the feed has a three-hour
  delay and a seven-day window. Confirm employer eligibility for India.
- **Himalayas**: free targeted keyword search with `country=IN`, up to three
  pages of 20 results, cached for one hour per query. Country and timezone
  restrictions are checked locally and expired listings are excluded. Its
  `pubDate` is a last-update timestamp, so these jobs only appear with
  **Any time**, not strict publication-date filters. No key is needed for
  testing; an optional free read-only `HIMALAYAS_API_KEY` can be stored in
  the backend environment for higher limits.
- Set `JOBICY_ENABLED=false` or `HIMALAYAS_ENABLED=false` to disable either.
  Both sources preserve original listing/application links and attribution.
  Job excerpts are displayed; full text is used internally for skill and
  experience matching. Saved application history retains the excerpt.
- The existing one-hour Telegram worker does not query these feeds: Jobicy's
  delay and Himalayas' update timestamps cannot reliably support that window.
  Remote sources are available in Discover Jobs, with manual application flows.
- The cache is in-process (not shared across restarts or replicas). Results
  are bounded coverage, not a complete inventory of all remote jobs.

### Application profile and Chrome extension

For the existing cloud schema at revision `75502c9994f1`, run
`python setup_application_profile.py` from backend with the existing cloud
database configuration before deploying. It creates only the profile table
and preserves migration history. Do not stamp the database back to an older
revision. For new databases use the included Alembic migration.

1. In Chrome open `chrome://extensions`, enable Developer mode, choose
   Load unpacked and select the repository's `extension` folder.
2. Reload CareerQuest. Sign in, open Application profile, check your name
   and details, and upload a PDF once. Older uploads kept only parsed text.
3. Click Apply on a hosted Greenhouse result. For a direct Telegram link,
   keep the signed-in CareerQuest tab open and click the extension on the
   application page. Supported hosts are job-boards.greenhouse.io and
   boards.greenhouse.io. Employer-hosted pages open normally.
4. Check the PDF attachment, phone country, education dropdowns and remaining
   questions. Greenhouse can receive file uploads as soon as a file is attached.
   Existing answers, consent and screening choices are left alone. Only you submit.
