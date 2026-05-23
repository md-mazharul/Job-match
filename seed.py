"""
seed.py — Insert demo data. Run once after containers are up:
    docker compose exec app python seed.py
"""
import bcrypt
from db import run_query

DEMO_PASSWORD = "demo1234"


def hash_pw(pw: str) -> str:
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()


PROFESSORS = [
    {
        "name": "Dr. Alice Chen",
        "email": "alice.chen@university.edu",
        "department": "Computer Science",
        "preferred_college": "State University",
        "preferred_major": "Computer Science",
        "looking_for": "Research Assistant",
        "bio": "AI/ML researcher with 10+ years experience. Working on NLP and computer vision projects.",
    },
    {
        "name": "Dr. Bob Martinez",
        "email": "bob.martinez@university.edu",
        "department": "Biology",
        "preferred_college": "",
        "preferred_major": "Biology",
        "looking_for": "Lab Technician",
        "bio": "Cell biology professor studying gene expression. Looking for detail-oriented lab assistants.",
    },
    {
        "name": "Dr. Sarah Johnson",
        "email": "sarah.johnson@university.edu",
        "department": "Mathematics",
        "preferred_college": "",
        "preferred_major": "Mathematics",
        "looking_for": "Teaching Assistant",
        "bio": "Professor of applied mathematics. Passionate about making math accessible to all students.",
    },
]

STUDENTS = [
    {
        "name": "John Smith",
        "email": "john.smith@student.edu",
        "college": "State University",
        "major": "Computer Science",
        "year_of_study": "Junior",
        "desired_job_type": "Research Assistant",
        "skills": "python, machine learning, pytorch, nlp, statistics",
        "availability": "Mon/Wed 2–5 pm, Fri all day",
        "bio": "Passionate about AI research, especially NLP. Looking for hands-on research experience.",
    },
    {
        "name": "Emily Davis",
        "email": "emily.davis@student.edu",
        "college": "State University",
        "major": "Biology",
        "year_of_study": "Sophomore",
        "desired_job_type": "Lab Technician",
        "skills": "lab techniques, microscopy, data analysis, pipetting, cell culture",
        "availability": "Tue/Thu 1–4 pm, weekends",
        "bio": "Biology student with hands-on lab experience from a high school research program.",
    },
    {
        "name": "Michael Lee",
        "email": "michael.lee@student.edu",
        "college": "State University",
        "major": "Computer Science",
        "year_of_study": "Senior",
        "desired_job_type": "Teaching Assistant",
        "skills": "python, statistics, R, teaching, communication, calculus",
        "availability": "MWF mornings, Tue/Thu afternoons",
        "bio": "Senior CS student with a strong math background. Has tutored peers for 2 years.",
    },
    {
        "name": "Priya Patel",
        "email": "priya.patel@student.edu",
        "college": "State University",
        "major": "Mathematics",
        "year_of_study": "Graduate",
        "desired_job_type": "Teaching Assistant",
        "skills": "calculus, linear algebra, statistics, matlab, python, teaching",
        "availability": "Mon–Thu 3–6 pm",
        "bio": "Graduate student in applied math. Experienced TA for undergraduate calculus courses.",
    },
]

JOBS = [
    {
        "professor_email": "alice.chen@university.edu",
        "title": "NLP Research Assistant",
        "description": (
            "Assist in developing and training language models for our ongoing NLP project. "
            "Involves data preprocessing, model training, and evaluation."
        ),
        "required_skills": "python, pytorch, nlp, statistics",
        "job_type": "Research Assistant",
    },
    {
        "professor_email": "alice.chen@university.edu",
        "title": "Machine Learning Research Assistant",
        "description": (
            "Join our computer vision team to work on image classification and object detection. "
            "Prior experience with deep learning frameworks required."
        ),
        "required_skills": "python, machine learning, statistics",
        "job_type": "Research Assistant",
    },
    {
        "professor_email": "bob.martinez@university.edu",
        "title": "Cell Biology Lab Assistant",
        "description": (
            "Support ongoing cell biology experiments. Tasks include sample preparation, "
            "microscopy imaging, and data recording."
        ),
        "required_skills": "lab techniques, microscopy, cell culture, data analysis",
        "job_type": "Lab Technician",
    },
    {
        "professor_email": "sarah.johnson@university.edu",
        "title": "Calculus I Teaching Assistant",
        "description": (
            "Lead weekly recitation sections, hold office hours, and grade assignments "
            "for Calculus I (~200 students)."
        ),
        "required_skills": "calculus, teaching, communication, statistics",
        "job_type": "Teaching Assistant",
    },
]

# (student_email, job_title, message, status)
APPLICATIONS = [
    (
        "john.smith@student.edu",
        "NLP Research Assistant",
        "I have hands-on experience with PyTorch and built transformer models for course projects.",
        "pending",
    ),
    (
        "john.smith@student.edu",
        "Machine Learning Research Assistant",
        "ML is my primary focus. I've completed Andrew Ng's specialization and applied it to real projects.",
        "accepted",
    ),
    (
        "emily.davis@student.edu",
        "Cell Biology Lab Assistant",
        "I have 2 years of wet lab experience and am comfortable with all standard lab protocols.",
        "pending",
    ),
    (
        "michael.lee@student.edu",
        "Calculus I Teaching Assistant",
        "I've tutored calculus for 2 years and earned an A+ in Calc I and II.",
        "pending",
    ),
    (
        "priya.patel@student.edu",
        "Calculus I Teaching Assistant",
        "As a grad student in math I've already TAed this course once and received great student feedback.",
        "accepted",
    ),
]


def get_user_id(email: str) -> int | None:
    row = run_query("SELECT id FROM users WHERE email=%s", (email,), fetch="one")
    return row["id"] if row else None


def get_job_id(title: str) -> int | None:
    row = run_query("SELECT id FROM job_postings WHERE title=%s", (title,), fetch="one")
    return row["id"] if row else None


def seed():
    print("Seeding demo data...\n")
    pw_hash = hash_pw(DEMO_PASSWORD)

    # Professors
    for p in PROFESSORS:
        if get_user_id(p["email"]):
            print(f"  skip (exists): {p['email']}")
            continue
        uid = run_query(
            "INSERT INTO users (name, email, password_hash, role) VALUES (%s,%s,%s,'professor')",
            (p["name"], p["email"], pw_hash), fetch=None, commit=True,
        )
        run_query(
            "INSERT INTO professor_profiles "
            "(user_id, department, preferred_college, preferred_major, looking_for, bio) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (uid, p["department"], p["preferred_college"], p["preferred_major"],
             p["looking_for"], p["bio"]),
            fetch=None, commit=True,
        )
        print(f"  professor: {p['name']}")

    # Students
    for s in STUDENTS:
        if get_user_id(s["email"]):
            print(f"  skip (exists): {s['email']}")
            continue
        uid = run_query(
            "INSERT INTO users (name, email, password_hash, role) VALUES (%s,%s,%s,'student')",
            (s["name"], s["email"], pw_hash), fetch=None, commit=True,
        )
        run_query(
            "INSERT INTO student_profiles "
            "(user_id, college, major, skills, desired_job_type, year_of_study, availability, bio) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
            (uid, s["college"], s["major"], s["skills"], s["desired_job_type"],
             s["year_of_study"], s["availability"], s["bio"]),
            fetch=None, commit=True,
        )
        print(f"  student:   {s['name']}")

    # Jobs
    for j in JOBS:
        prof_id = get_user_id(j["professor_email"])
        if not prof_id:
            print(f"  professor not found: {j['professor_email']}")
            continue
        existing = run_query(
            "SELECT id FROM job_postings WHERE title=%s AND professor_id=%s",
            (j["title"], prof_id), fetch="one",
        )
        if existing:
            print(f"  skip (exists): {j['title']}")
            continue
        run_query(
            "INSERT INTO job_postings (professor_id, title, description, required_skills, job_type) "
            "VALUES (%s,%s,%s,%s,%s)",
            (prof_id, j["title"], j["description"], j["required_skills"], j["job_type"]),
            fetch=None, commit=True,
        )
        print(f"  job:       {j['title']}")

    # Applications
    for student_email, job_title, message, status in APPLICATIONS:
        student_id = get_user_id(student_email)
        job_id = get_job_id(job_title)
        if not student_id or not job_id:
            continue
        existing = run_query(
            "SELECT id FROM applications WHERE student_id=%s AND job_id=%s",
            (student_id, job_id), fetch="one",
        )
        if existing:
            continue
        run_query(
            "INSERT INTO applications (student_id, job_id, message, status) VALUES (%s,%s,%s,%s)",
            (student_id, job_id, message, status), fetch=None, commit=True,
        )
        print(f"  applied:   {student_email} → {job_title} [{status}]")

    print("\n✓ Done! All accounts use password: demo1234\n")
    print("Professors:")
    for p in PROFESSORS:
        print(f"  {p['email']}")
    print("\nStudents:")
    for s in STUDENTS:
        print(f"  {s['email']}")


if __name__ == "__main__":
    seed()
