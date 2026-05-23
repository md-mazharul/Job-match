# 🎓 Campus Skill Match

A platform where **students** list their skills and the kind of campus job they want, **professors** post job openings with required skills, and the system **matches** them with a percentage score.

## Stack
- **Frontend & backend:** Python + Streamlit
- **Database:** MySQL 8.0
- **Auth:** bcrypt password hashing
- **Containerized:** Docker + Docker Compose

---

## Run with Docker (recommended)

### Requirements
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

### Steps

**1. Clone the repository:**
```bash
git clone https://github.com/mdmazharulislamomit/campuslink.git
cd campuslink
```

**2. Start the app:**
```bash
docker compose up -d
```

**3. Wait 30 seconds, then load demo data:**
```bash
docker compose exec app python seed.py
```

**4. Open your browser:**
```
http://localhost:8501
```

### Demo login credentials (all use password `demo1234`)

| Role | Email |
|------|-------|
| Professor | alice.chen@university.edu |
| Professor | bob.martinez@university.edu |
| Professor | sarah.johnson@university.edu |
| Student | john.smith@student.edu |
| Student | emily.davis@student.edu |
| Student | michael.lee@student.edu |
| Student | priya.patel@student.edu |

### Stop the app
```bash
docker compose down
```

### Wipe database and start fresh
```bash
docker compose down -v
docker compose up -d
```

---

## Run without Docker (manual setup)

### 1. Clone the repository
```bash
git clone https://github.com/mdmazharulislamomit/campuslink.git
cd campuslink
```

### 2. Install MySQL and create the database
Make sure MySQL is running, then:
```bash
mysql -u root -p < schema.sql
```

### 3. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 4. Set environment variables
```bash
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=your_password
export DB_NAME=campus_match
```
Windows:
```powershell
set DB_HOST=localhost
set DB_USER=root
set DB_PASSWORD=your_password
set DB_NAME=campus_match
```

### 5. Run the app
```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## File overview

| File | Purpose |
|------|---------|
| `app.py` | Streamlit UI (student + professor portals) |
| `models.py` | Profile, job, application logic + skill-matching algorithm |
| `auth.py` | Register / login (bcrypt) |
| `db.py` | MySQL connection helper (reads env vars) |
| `schema.sql` | Database & table definitions |
| `seed.py` | Loads demo data for professors, students, jobs, applications |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Builds the app image |
| `docker-compose.yml` | Runs app + MySQL together |

---

## Features

**Students**
- Profile: college, major, year, skills, availability, resume upload (PDF/DOCX)
- Browse jobs with real-time skill match % score
- See ✅/ℹ️ indicators for college, major, and role preference match
- Apply with an optional message
- Track application statuses

**Professors**
- Profile: department, preferred student college, preferred major, role type
- Post jobs with required skills
- View applicants ranked by skill match score
- See college/major/role match indicators per applicant
- Download student resumes
- Accept / reject applicants

## How matching works
Skills are normalized (lowercased, trimmed, comma-split). For a job with N required skills and a student matching M of them, the score is `round(100 * M / N)`. Missing skills are surfaced so both sides know exactly what's lacking.

## Security
- Passwords stored as bcrypt hashes, never plain text
- Email is the unique login identifier
