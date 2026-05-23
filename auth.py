"""
auth.py — register/login with bcrypt-hashed passwords.
"""
import bcrypt
from db import run_query


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def register_user(name: str, email: str, password: str, role: str) -> tuple[bool, str]:
    """Create a user + matching empty profile row. Returns (ok, message)."""
    if role not in ("student", "professor"):
        return False, "Invalid role."

    existing = run_query("SELECT id FROM users WHERE email=%s", (email,), fetch="one")
    if existing:
        return False, "An account with that email already exists."

    user_id = run_query(
        "INSERT INTO users (name, email, password_hash, role) VALUES (%s, %s, %s, %s)",
        (name.strip(), email.strip().lower(), hash_password(password), role),
        fetch=None, commit=True,
    )

    if role == "student":
        run_query(
            "INSERT INTO student_profiles "
            "(user_id, college, major, skills, desired_job_type, availability, bio) "
            "VALUES (%s, '', '', '', '', '', '')",
            (user_id,), fetch=None, commit=True,
        )
    else:
        run_query(
            "INSERT INTO professor_profiles "
            "(user_id, department, preferred_college, preferred_major, looking_for, bio) "
            "VALUES (%s, '', '', '', '', '')",
            (user_id,), fetch=None, commit=True,
        )

    return True, "Account created. You can now log in."


def login_user(email: str, password: str) -> dict | None:
    """Return the user row dict on success, else None."""
    user = run_query(
        "SELECT id, name, email, password_hash, role FROM users WHERE email=%s",
        (email.strip().lower(),),
        fetch="one",
    )
    if user and verify_password(password, user["password_hash"]):
        del user["password_hash"]
        return user
    return None
