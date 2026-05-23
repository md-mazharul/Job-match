"""
models.py — higher-level data operations for profiles, jobs, applications,
plus the skill-matching algorithm.
"""
from db import run_query


# ---------- skill helpers ----------

def normalize_skills(raw: str) -> list[str]:
    """Split a comma/newline-separated string into a clean, deduped, lowercase list."""
    if not raw:
        return []
    parts = raw.replace("\n", ",").split(",")
    cleaned = []
    seen = set()
    for p in parts:
        s = p.strip().lower()
        if s and s not in seen:
            seen.add(s)
            cleaned.append(s)
    return cleaned


def skills_to_str(skills: list[str]) -> str:
    return ", ".join(skills)


def match_score(student_skills: list[str], required_skills: list[str]) -> tuple[int, list[str], list[str]]:
    """Return (percent_match, matched_skills, missing_skills)."""
    if not required_skills:
        return 0, [], []
    student_set = set(student_skills)
    required_set = set(required_skills)
    matched = sorted(student_set & required_set)
    missing = sorted(required_set - student_set)
    pct = round(100 * len(matched) / len(required_set))
    return pct, matched, missing


# ---------- student profiles ----------

def get_student_profile(user_id: int) -> dict | None:
    return run_query(
        """SELECT u.id, u.name, u.email,
                  sp.college, sp.major, sp.skills, sp.desired_job_type,
                  sp.year_of_study, sp.availability, sp.bio, sp.resume_filename
           FROM users u
           JOIN student_profiles sp ON sp.user_id = u.id
           WHERE u.id = %s""",
        (user_id,), fetch="one",
    )


def update_student_profile(user_id: int, college: str, major: str, skills: str,
                           desired_job_type: str, year_of_study: str,
                           availability: str, bio: str):
    run_query(
        """UPDATE student_profiles
           SET college=%s, major=%s, skills=%s, desired_job_type=%s,
               year_of_study=%s, availability=%s, bio=%s
           WHERE user_id=%s""",
        (college, major, skills, desired_job_type, year_of_study, availability, bio, user_id),
        fetch=None, commit=True,
    )


def update_student_resume(user_id: int, filename: str, data: bytes):
    run_query(
        "UPDATE student_profiles SET resume_filename=%s, resume_data=%s WHERE user_id=%s",
        (filename, data, user_id), fetch=None, commit=True,
    )


def get_student_resume(user_id: int) -> dict | None:
    return run_query(
        "SELECT resume_filename, resume_data FROM student_profiles WHERE user_id=%s",
        (user_id,), fetch="one",
    )


# ---------- professor profiles ----------

def get_professor_profile(user_id: int) -> dict | None:
    return run_query(
        """SELECT u.id, u.name, u.email,
                  pp.department, pp.preferred_college, pp.preferred_major,
                  pp.looking_for, pp.bio
           FROM users u
           JOIN professor_profiles pp ON pp.user_id = u.id
           WHERE u.id = %s""",
        (user_id,), fetch="one",
    )


def update_professor_profile(user_id: int, department: str, preferred_college: str,
                             preferred_major: str, looking_for: str, bio: str):
    run_query(
        """UPDATE professor_profiles
           SET department=%s, preferred_college=%s, preferred_major=%s,
               looking_for=%s, bio=%s
           WHERE user_id=%s""",
        (department, preferred_college, preferred_major, looking_for, bio, user_id),
        fetch=None, commit=True,
    )


# ---------- job postings ----------

def create_job(professor_id: int, title: str, description: str,
               required_skills: str, job_type: str) -> int:
    return run_query(
        """INSERT INTO job_postings
           (professor_id, title, description, required_skills, job_type)
           VALUES (%s, %s, %s, %s, %s)""",
        (professor_id, title, description, required_skills, job_type),
        fetch=None, commit=True,
    )


def list_active_jobs() -> list[dict]:
    return run_query(
        """SELECT j.id, j.title, j.description, j.required_skills, j.job_type,
                  j.created_at, u.name AS professor_name, u.id AS professor_id,
                  pp.department, pp.preferred_college, pp.preferred_major, pp.looking_for
           FROM job_postings j
           JOIN users u ON u.id = j.professor_id
           LEFT JOIN professor_profiles pp ON pp.user_id = u.id
           WHERE j.is_active = TRUE
           ORDER BY j.created_at DESC""",
    )


def list_jobs_by_professor(professor_id: int) -> list[dict]:
    return run_query(
        """SELECT j.id, j.title, j.description, j.required_skills, j.job_type,
                  j.is_active, j.created_at,
                  (SELECT COUNT(*) FROM applications a WHERE a.job_id = j.id) AS application_count,
                  pp.preferred_college, pp.preferred_major, pp.looking_for
           FROM job_postings j
           LEFT JOIN professor_profiles pp ON pp.user_id = j.professor_id
           WHERE j.professor_id = %s
           ORDER BY j.created_at DESC""",
        (professor_id,),
    )


def get_job(job_id: int) -> dict | None:
    return run_query(
        """SELECT j.*, u.name AS professor_name
           FROM job_postings j JOIN users u ON u.id = j.professor_id
           WHERE j.id = %s""",
        (job_id,), fetch="one",
    )


def toggle_job_active(job_id: int, is_active: bool):
    run_query(
        "UPDATE job_postings SET is_active=%s WHERE id=%s",
        (is_active, job_id), fetch=None, commit=True,
    )


# ---------- applications ----------

def apply_to_job(student_id: int, job_id: int, message: str) -> tuple[bool, str]:
    existing = run_query(
        "SELECT id FROM applications WHERE student_id=%s AND job_id=%s",
        (student_id, job_id), fetch="one",
    )
    if existing:
        return False, "You've already applied to this job."
    run_query(
        "INSERT INTO applications (student_id, job_id, message) VALUES (%s, %s, %s)",
        (student_id, job_id, message), fetch=None, commit=True,
    )
    return True, "Application submitted."


def list_student_applications(student_id: int) -> list[dict]:
    return run_query(
        """SELECT a.id, a.status, a.message, a.applied_at,
                  j.title, j.job_type, j.required_skills,
                  u.name AS professor_name
           FROM applications a
           JOIN job_postings j ON j.id = a.job_id
           JOIN users u ON u.id = j.professor_id
           WHERE a.student_id = %s
           ORDER BY a.applied_at DESC""",
        (student_id,),
    )


def list_applications_for_job(job_id: int) -> list[dict]:
    return run_query(
        """SELECT a.id, a.status, a.message, a.applied_at,
                  u.id AS student_id, u.name AS student_name, u.email,
                  sp.skills, sp.desired_job_type, sp.year_of_study, sp.bio,
                  sp.college, sp.major, sp.availability,
                  sp.resume_filename, sp.resume_data
           FROM applications a
           JOIN users u ON u.id = a.student_id
           JOIN student_profiles sp ON sp.user_id = u.id
           WHERE a.job_id = %s
           ORDER BY a.applied_at DESC""",
        (job_id,),
    )


def update_application_status(application_id: int, status: str):
    run_query(
        "UPDATE applications SET status=%s WHERE id=%s",
        (status, application_id), fetch=None, commit=True,
    )
