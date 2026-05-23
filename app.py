"""
app.py — Campus Skill Matching (Streamlit frontend)

Run with:
    streamlit run app.py
"""
import streamlit as st
import pandas as pd

from auth import register_user, login_user
from models import (
    get_student_profile, update_student_profile,
    get_professor_profile, update_professor_profile,
    create_job, list_active_jobs, list_jobs_by_professor, get_job, toggle_job_active,
    apply_to_job, list_student_applications, list_applications_for_job,
    update_application_status,
    normalize_skills, skills_to_str, match_score,
)

st.set_page_config(page_title="Campus Skill Match", page_icon="🎓", layout="wide")


# ---------------- session helpers ----------------

def init_session():
    st.session_state.setdefault("user", None)


def logout():
    st.session_state.user = None
    st.rerun()


# ---------------- auth pages ----------------

def auth_page():
    st.title("🎓 Campus Skill Match")
    st.caption("Connect students with the campus jobs that fit their skills.")

    tab_login, tab_register = st.tabs(["Log in", "Sign up"])

    with tab_login:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            user = login_user(email, password)
            if user:
                st.session_state.user = user
                st.success(f"Welcome back, {user['name']}!")
                st.rerun()
            else:
                st.error("Invalid email or password.")

    with tab_register:
        with st.form("register_form"):
            name = st.text_input("Full name")
            email = st.text_input("Email", key="reg_email")
            password = st.text_input("Password", type="password", key="reg_pw")
            role = st.radio("I am a…", ["student", "professor"], horizontal=True)
            submitted = st.form_submit_button("Create account")
        if submitted:
            if not (name and email and password):
                st.warning("Please fill all fields.")
            elif len(password) < 6:
                st.warning("Password must be at least 6 characters.")
            else:
                ok, msg = register_user(name, email, password, role)
                (st.success if ok else st.error)(msg)


# ---------------- student portal ----------------

def student_portal(user):
    st.sidebar.title(f"👨‍🎓 {user['name']}")
    st.sidebar.caption("Student")
    page = st.sidebar.radio("Navigate", ["My Profile", "Browse Jobs", "My Applications"])
    if st.sidebar.button("Log out"):
        logout()

    if page == "My Profile":
        student_profile_page(user)
    elif page == "Browse Jobs":
        student_browse_page(user)
    else:
        student_applications_page(user)


def student_profile_page(user):
    st.header("My Profile")
    profile = get_student_profile(user["id"]) or {}

    with st.form("profile_form"):
        col1, col2 = st.columns(2)
        with col1:
            year = st.selectbox(
                "Year of study",
                ["", "Freshman", "Sophomore", "Junior", "Senior", "Graduate"],
                index=(["", "Freshman", "Sophomore", "Junior", "Senior", "Graduate"]
                       .index(profile.get("year_of_study") or "")),
            )
            desired_job = st.text_input(
                "Type of job you want on campus",
                value=profile.get("desired_job_type") or "",
                placeholder="e.g. Research Assistant, Teaching Assistant, Lab Tech",
            )
        with col2:
            skills_raw = st.text_area(
                "Your skills (comma-separated)",
                value=profile.get("skills") or "",
                placeholder="python, statistics, public speaking, latex",
                height=100,
            )
            bio = st.text_area("Short bio", value=profile.get("bio") or "", height=100)

        submitted = st.form_submit_button("Save profile")

    if submitted:
        cleaned_skills = skills_to_str(normalize_skills(skills_raw))
        update_student_profile(user["id"], cleaned_skills, desired_job.strip(),
                               year, bio.strip())
        st.success("Profile saved.")
        st.rerun()

    skills_list = normalize_skills(profile.get("skills") or "")
    if skills_list:
        st.subheader("Your skill tags")
        st.write(" ".join(f"`{s}`" for s in skills_list))


def student_browse_page(user):
    st.header("Browse Campus Jobs")
    profile = get_student_profile(user["id"]) or {}
    my_skills = normalize_skills(profile.get("skills") or "")

    if not my_skills:
        st.info("Add some skills on the **My Profile** page to see match scores.")

    jobs = list_active_jobs()
    if not jobs:
        st.write("No active job postings yet — check back later!")
        return

    # filter UI
    job_types = sorted({j["job_type"] for j in jobs if j["job_type"]})
    cols = st.columns([2, 1, 1])
    search = cols[0].text_input("Search title / description / skill", "")
    type_filter = cols[1].selectbox("Job type", ["All"] + job_types)
    sort_by = cols[2].selectbox("Sort", ["Best match", "Newest"])

    # filter
    def keep(job):
        if type_filter != "All" and job["job_type"] != type_filter:
            return False
        if search:
            blob = " ".join(filter(None, [
                job["title"], job["description"], job["required_skills"],
            ])).lower()
            if search.lower() not in blob:
                return False
        return True

    jobs = [j for j in jobs if keep(j)]

    # annotate with match score
    for j in jobs:
        req = normalize_skills(j["required_skills"] or "")
        pct, matched, missing = match_score(my_skills, req)
        j["_score"] = pct
        j["_matched"] = matched
        j["_missing"] = missing

    if sort_by == "Best match":
        jobs.sort(key=lambda j: (-j["_score"], j["title"]))

    st.write(f"**{len(jobs)} job(s) found**")
    for j in jobs:
        render_job_card(j, user)


def render_job_card(j, user):
    with st.container(border=True):
        top = st.columns([3, 1])
        top[0].subheader(j["title"])
        top[0].caption(
            f"Posted by **{j['professor_name']}**"
            + (f" · {j['department']}" if j.get("department") else "")
            + (f" · {j['job_type']}" if j.get("job_type") else "")
        )
        score = j.get("_score", 0)
        top[1].metric("Match", f"{score}%")
        top[1].progress(score / 100)

        if j.get("description"):
            st.write(j["description"])

        req_skills = normalize_skills(j["required_skills"] or "")
        if req_skills:
            st.write("**Required skills:** " + ", ".join(f"`{s}`" for s in req_skills))

        if j.get("_matched"):
            st.write("✅ You have: " + ", ".join(f"`{s}`" for s in j["_matched"]))
        if j.get("_missing"):
            st.write("➕ You're missing: " + ", ".join(f"`{s}`" for s in j["_missing"]))

        with st.expander("Apply to this job"):
            with st.form(f"apply_{j['id']}"):
                msg = st.text_area("Why are you a good fit? (optional)", height=80)
                if st.form_submit_button("Submit application"):
                    ok, info = apply_to_job(user["id"], j["id"], msg.strip())
                    (st.success if ok else st.warning)(info)


def student_applications_page(user):
    st.header("My Applications")
    apps = list_student_applications(user["id"])
    if not apps:
        st.write("You haven't applied to any jobs yet.")
        return

    df = pd.DataFrame([{
        "Job": a["title"],
        "Professor": a["professor_name"],
        "Type": a["job_type"],
        "Status": a["status"],
        "Applied": a["applied_at"].strftime("%Y-%m-%d %H:%M"),
    } for a in apps])
    st.dataframe(df, use_container_width=True, hide_index=True)


# ---------------- professor portal ----------------

def professor_portal(user):
    st.sidebar.title(f"👩‍🏫 {user['name']}")
    st.sidebar.caption("Professor")
    page = st.sidebar.radio("Navigate", ["My Profile", "Post a Job", "My Postings"])
    if st.sidebar.button("Log out"):
        logout()

    if page == "My Profile":
        professor_profile_page(user)
    elif page == "Post a Job":
        professor_post_job_page(user)
    else:
        professor_postings_page(user)


def professor_profile_page(user):
    st.header("My Profile")
    profile = get_professor_profile(user["id"]) or {}
    with st.form("prof_profile"):
        department = st.text_input("Department", value=profile.get("department") or "")
        bio = st.text_area("Short bio", value=profile.get("bio") or "", height=120)
        if st.form_submit_button("Save"):
            update_professor_profile(user["id"], department.strip(), bio.strip())
            st.success("Profile saved.")


def professor_post_job_page(user):
    st.header("Post a New Job")
    with st.form("new_job"):
        title = st.text_input("Job title", placeholder="e.g. Research Assistant — NLP Lab")
        job_type = st.text_input("Job type", placeholder="e.g. Research Assistant")
        description = st.text_area("Description", height=150)
        required = st.text_area(
            "Required skills (comma-separated)",
            placeholder="python, pytorch, linear algebra",
            height=80,
        )
        submitted = st.form_submit_button("Publish job")
    if submitted:
        if not (title and required):
            st.warning("Title and required skills are mandatory.")
        else:
            cleaned = skills_to_str(normalize_skills(required))
            jid = create_job(user["id"], title.strip(), description.strip(),
                             cleaned, job_type.strip())
            st.success(f"Posted! Job ID: {jid}")


def professor_postings_page(user):
    st.header("My Job Postings")
    jobs = list_jobs_by_professor(user["id"])
    if not jobs:
        st.write("You haven't posted any jobs yet.")
        return

    for j in jobs:
        with st.container(border=True):
            head = st.columns([3, 1, 1])
            head[0].subheader(j["title"])
            head[0].caption(
                f"{j['job_type'] or 'Job'} · {j['application_count']} applicants · "
                f"posted {j['created_at'].strftime('%Y-%m-%d')}"
            )
            status_label = "Active" if j["is_active"] else "Inactive"
            head[1].write(f"**{status_label}**")
            if head[2].button(
                "Deactivate" if j["is_active"] else "Reactivate",
                key=f"tog_{j['id']}",
            ):
                toggle_job_active(j["id"], not j["is_active"])
                st.rerun()

            if j["description"]:
                st.write(j["description"])

            req_skills = normalize_skills(j["required_skills"] or "")
            if req_skills:
                st.write("**Required:** " + ", ".join(f"`{s}`" for s in req_skills))

            with st.expander(f"Applicants ({j['application_count']})"):
                show_applicants(j["id"], req_skills)


def show_applicants(job_id, required_skills):
    apps = list_applications_for_job(job_id)
    if not apps:
        st.write("No applications yet.")
        return

    # rank by match score
    for a in apps:
        student_skills = normalize_skills(a["skills"] or "")
        pct, matched, missing = match_score(student_skills, required_skills)
        a["_score"] = pct
        a["_matched"] = matched
        a["_missing"] = missing
    apps.sort(key=lambda a: -a["_score"])

    for a in apps:
        with st.container(border=True):
            cols = st.columns([3, 1])
            cols[0].write(f"**{a['student_name']}** · {a['email']}")
            cols[0].caption(
                (a["year_of_study"] or "—")
                + (f" · wants: {a['desired_job_type']}" if a["desired_job_type"] else "")
            )
            cols[1].metric("Match", f"{a['_score']}%")

            if a["bio"]:
                cols[0].write(a["bio"])
            if a["message"]:
                cols[0].write(f"💬 _{a['message']}_")

            student_skills = normalize_skills(a["skills"] or "")
            if student_skills:
                st.caption("Skills: " + ", ".join(f"`{s}`" for s in student_skills))
            if a["_missing"]:
                st.caption("Missing: " + ", ".join(f"`{s}`" for s in a["_missing"]))

            st.write(f"**Current status:** `{a['status']}`")
            action_cols = st.columns(3)
            if action_cols[0].button("Accept", key=f"acc_{a['id']}"):
                update_application_status(a["id"], "accepted")
                st.rerun()
            if action_cols[1].button("Reject", key=f"rej_{a['id']}"):
                update_application_status(a["id"], "rejected")
                st.rerun()
            if action_cols[2].button("Reset to pending", key=f"pen_{a['id']}"):
                update_application_status(a["id"], "pending")
                st.rerun()


# ---------------- main ----------------

def main():
    init_session()
    user = st.session_state.user
    if user is None:
        auth_page()
    elif user["role"] == "student":
        student_portal(user)
    else:
        professor_portal(user)


if __name__ == "__main__":
    main()
