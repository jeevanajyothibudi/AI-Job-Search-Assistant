
# AI Job Search Assistant 🚀

An intelligent platform designed to help job seekers discover opportunities, manage job applications, and organize their job search journey.

## 📌 Project Overview

The AI Job Search Assistant aims to simplify the job search process through a centralized platform.

Users will be able to create accounts, securely log in, and manage their job search activities.

## 🛠️ Technology Stack

### Frontend
- HTML5
- CSS3
- JavaScript

### Backend
- Python
- FastAPI
- SQLAlchemy
- JWT Authentication
- Bcrypt Password Hashing

### Database
- PostgreSQL

## ✨ Features

### Completed
- [x] FastAPI backend setup
- [x] PostgreSQL database connection
- [x] SQLAlchemy user model
- [x] User registration API
- [x] Password hashing using bcrypt
- [x] User login API
- [x] JWT access token generation
- [x] JWT token verification
- [x] Protected user profile endpoint
- [x] API testing using Swagger UI

### Upcoming
- [ ] Frontend registration and login integration
- [ ] Job search functionality
- [x] Job application tracking
- [ ] Resume upload and parsing
- [ ] AI-powered job recommendations
- [ ] Application dashboard

## 📂 Project Structure

```text
AI-Job-Search-Assistant/
│
├── frontend/
│   ├── assets/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── index.html
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── auth.py
│   │   │   └── deps.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   └── security.py
│   │   ├── models/
│   │   │   └── user.py
│   │   ├── schemas/
│   │   │   └── user.py
│   │   └── main.py
│   │
│   ├── requirements.txt
│   ├── create_tables.py
│   └── test_db.py
│
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/jeevanajyothibudi/AI-Job-Search-Assistant.git
cd AI-Job-Search-Assistant
```

### 2. Create a virtual environment

```bash
cd backend
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file inside the backend folder.

```env
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=job_assistant

SECRET_KEY=your_secure_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Never upload your `.env` file or expose your secret key.

### 5. Create the PostgreSQL database

Create a database named:

```sql
CREATE DATABASE job_assistant;
```

### 6. Create database tables

```powershell
python create_tables.py
```

### 7. Run the backend server

```powershell
python -m uvicorn app.main:app --reload
```

## 🔗 API Documentation

Once the backend server is running, access:

- Swagger UI: http://127.0.0.1:8000/docs
- Health Check: http://127.0.0.1:8000/health

### Authentication Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Authenticate a user |
| GET | `/auth/me` | Get logged-in user details |

## 👩‍💻 Author

**Jeevana Jyothi Budi**

GitHub: [@jeevanajyothibudi](https://github.com/jeevanajyothibudi)

---

*This project is currently under development.*
