# 🎓 Campus Skill Match

A platform where **students** list their skills and the kind of campus job they want, **professors** post job openings with required skills, and the system **matches** them with a percentage score.

## Stack
- **Frontend & backend:** Python + Streamlit
- **Database:** MySQL
- **Auth:** bcrypt password hashing

## File overview
| File | Purpose |
|---|---|
| `schema.sql` | Database & table definitions |
| `db.py` | MySQL connection pool + query helper |
| `auth.py` | Register / login (bcrypt) |
| `models.py` | Profile, job, application logic + skill-matching algorithm |
| `app.py` | Streamlit UI (student + professor portals) |
| `requirements.txt` | Python dependencies |

## Setup

### 1. Install MySQL and create the database
Make sure MySQL is running, then load the schema:
```bash
mysql -u root -p < schema.sql
```

### 2. Install Python dependencies
```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure the database connection
Either edit `DB_CONFIG` in `db.py`, **or** set env vars:
```bash
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=your_password
export DB_NAME=campus_match
```

### 4. Run the app
```bash
streamlit run app.py
```
Open the URL it prints (usually http://localhost:8501).

## Using the app

**Students**
1. Sign up with role = *student*.
2. On **My Profile**, enter your skills (e.g. `python, statistics, public speaking`) and what kind of campus job you want.
3. On **Browse Jobs**, see every active posting with a real-time match percentage, the skills you have, and the ones you're missing. Apply to any with an optional message.
4. Track decisions on **My Applications**.

**Professors**
1. Sign up with role = *professor*.
2. Fill out your department on **My Profile**.
3. **Post a Job** with required skills.
4. On **My Postings**, expand each job to see applicants ranked by match score, then accept / reject them.

## How matching works
Skills are normalized (lowercased, trimmed, comma-split). For a job with N required skills and a student matching M of them, the score is `round(100 * M / N)`. Missing skills are also surfaced so both sides know exactly what's lacking.

## Notes
- The first time you run the app the connection pool is initialized lazily — if MySQL credentials are wrong you'll see an error on the login page.
- Passwords are stored as bcrypt hashes, never in plain text.
- Email is the unique login identifier.
