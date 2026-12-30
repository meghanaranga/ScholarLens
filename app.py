import os
import hashlib
import secrets

import pandas as pd
import streamlit as st

from scholarship_recommendation import recommend_scholarships


# ==================================================
# 1. CONFIGURATION
# ==================================================
st.set_page_config(
    page_title="ScholarLens",
    page_icon="🎓",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
STUDENTS_FILE = os.path.join(DATA_DIR, "students.csv")


# ==================================================
# 2. SESSION STATE
# ==================================================
if "page" not in st.session_state:
    st.session_state.page = "home"

if "student" not in st.session_state:
    st.session_state.student = None

if "account_created" not in st.session_state:
    st.session_state.account_created = False


# ==================================================
# 3. PASSWORD FUNCTIONS
# ==================================================
def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()

    return salt, password_hash


def verify_password(password, salt, saved_hash):
    _, entered_hash = hash_password(password, salt)
    return secrets.compare_digest(entered_hash, saved_hash)


# ==================================================
# 4. STUDENT DATABASE
# ==================================================

def load_students():
    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(STUDENTS_FILE):
        return pd.DataFrame()

    try:
        return pd.read_csv(
            STUDENTS_FILE,
            dtype=str,
            keep_default_na=False
        )
    except pd.errors.EmptyDataError:
        return pd.DataFrame()



def save_students(data):
    os.makedirs(DATA_DIR, exist_ok=True)
    data.to_csv(STUDENTS_FILE, index=False)


def save_student(student):
    students = load_students()
    email = str(student["email"]).strip().lower()

    if students.empty or "email" not in students.columns:
        students = pd.DataFrame([student])
    else:
        matching = (
            students["email"].astype(str).str.strip().str.lower() == email
        )

        if matching.any():
            for column, value in student.items():
                if column not in students.columns:
                    students[column] = ""
                students.loc[matching, column] = value
        else:
            students = pd.concat(
                [students, pd.DataFrame([student])],
                ignore_index=True
            )

    save_students(students)


# ==================================================
# 5. PAGE-SPECIFIC BACKGROUNDS
# ==================================================
if st.session_state.page == "home":
    page_background = """
    radial-gradient(circle at 12% 18%, rgba(255,255,255,0.95) 0%, transparent 28%),
    radial-gradient(circle at 88% 20%, rgba(190,220,255,0.75) 0%, transparent 30%),
    radial-gradient(circle at 75% 85%, rgba(220,210,255,0.70) 0%, transparent 30%),
    linear-gradient(135deg, #dff4ff, #edf2ff 55%, #e8e4ff)
    """
elif st.session_state.page in ["register", "login"]:
    page_background = """
    radial-gradient(circle at 15% 15%, rgba(255,255,255,0.95) 0%, transparent 30%),
    radial-gradient(circle at 90% 80%, rgba(255,215,195,0.70) 0%, transparent 30%),
    radial-gradient(circle at 80% 15%, rgba(220,205,255,0.75) 0%, transparent 28%),
    linear-gradient(135deg, #fff3e8, #f4edff 55%, #e9edff)
    """
elif st.session_state.page == "details":
    page_background = """
    radial-gradient(circle at 12% 15%, rgba(255,255,255,0.95) 0%, transparent 28%),
    radial-gradient(circle at 90% 80%, rgba(205,225,255,0.75) 0%, transparent 30%),
    linear-gradient(135deg, #e8f4ff, #eef2ff 55%, #e9f7f4)
    """
else:
    page_background = """
    radial-gradient(circle at 10% 15%, rgba(255,255,255,0.95) 0%, transparent 30%),
    radial-gradient(circle at 90% 15%, rgba(190,245,220,0.75) 0%, transparent 28%),
    radial-gradient(circle at 80% 85%, rgba(195,225,255,0.75) 0%, transparent 30%),
    linear-gradient(135deg, #e5fff3, #e7f5ff 55%, #f1f8ff)
    """


# ==================================================
# 6. DESIGN AND ANIMATIONS
# ==================================================
st.markdown(
    f"""
    <style>
    .stApp {{
        background: {page_background};
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}

    [data-testid="stHeader"] {{ background: transparent; }}
    [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
        background: transparent;
    }}

    [data-testid="stHeaderActionElements"],
    [data-testid="stHeadingWithActionElements"] a,
    h1 a, h2 a, h3 a, h4 a {{
        display: none !important;
        visibility: hidden !important;
    }}

    .block-container {{
        max-width: 1100px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
        animation: pageEntrance 0.75s ease-out;
    }}

    h1, h2, h3, h4, p, label,
    [data-testid="stMarkdownContainer"] p {{ color: #203451; }}

    @keyframes pageEntrance {{
        from {{ opacity: 0; transform: translateY(16px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}

    @keyframes successPop {{
        0% {{ transform: scale(0.3); opacity: 0; }}
        70% {{ transform: scale(1.15); opacity: 1; }}
        100% {{ transform: scale(1); opacity: 1; }}
    }}

    h1 {{
        animation: pageEntrance 0.9s ease-out;
        color: #193b65 !important;
        font-weight: 800 !important;
    }}
    h2, h3 {{ color: #254a75 !important; }}

    /* Keep Streamlit info/success/warning/error messages readable in every theme. */
    [data-testid="stAlert"],
    div[data-testid="stAlert"],
    div[data-testid="stAlert"] > div {{
        background: rgba(255,255,255,0.97) !important;
        background-color: rgba(255,255,255,0.97) !important;
        color: #203451 !important;
        border: 1px solid rgba(110,150,200,0.35) !important;
        border-radius: 16px !important;
        box-shadow: 0 5px 18px rgba(50,80,130,0.07) !important;
        animation: pageEntrance 1s ease-out;
    }}
    [data-testid="stAlert"] *,
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] div,
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {{
        color: #203451 !important;
        -webkit-text-fill-color: #203451 !important;
        opacity: 1 !important;
    }}
    [data-testid="stAlert"] svg {{
        fill: #315b86 !important;
        color: #315b86 !important;
    }}
    .feature-card {{
        min-height: 142px;
        padding: 22px 20px;
        border-radius: 15px;
        background: rgba(255,255,255,0.94) !important;
        border: 1px solid rgba(120,155,195,0.28);
        box-shadow: 0 7px 20px rgba(35,65,105,0.09);
        color: #203451 !important;
    }}
    .feature-card h3 {{
        margin: 0 0 13px 0;
        color: #193b65 !important;
        font-size: 1.08rem;
        font-weight: 750;
    }}
    .feature-card p {{
        margin: 0;
        color: #344b60 !important;
        line-height: 1.55;
    }}

    [data-testid="stForm"] {{
        background: rgba(255,255,255,0.88);
        padding: 26px;
        border-radius: 20px;
        border: 1px solid rgba(160,170,210,0.35);
        box-shadow: 0 10px 30px rgba(55,75,115,0.10);
        backdrop-filter: blur(8px);
        animation: pageEntrance 0.8s ease-out;
    }}

    /* Keep form controls readable in light, dark and system themes. */
    div[data-testid="stTextInput"] input,
    div[data-testid="stNumberInput"] input,
    div[data-testid="stTextArea"] textarea,
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
        background-color: #ffffff !important;
        color: #203451 !important;
        -webkit-text-fill-color: #203451 !important;
        border-radius: 10px;
        border: 1px solid #b9c9dc !important;
    }}
    div[data-testid="stSelectbox"] [data-baseweb="select"] *,
    div[data-testid="stTextInput"] input::placeholder,
    div[data-testid="stNumberInput"] input::placeholder,
    div[data-testid="stTextArea"] textarea::placeholder {{
        color: #52657c !important;
        -webkit-text-fill-color: #52657c !important;
        opacity: 1 !important;
    }}
    [data-baseweb="popover"] [role="listbox"],
    [data-baseweb="popover"] [role="option"] {{
        background-color: #ffffff !important;
        color: #203451 !important;
    }}
    [data-testid="stWidgetLabel"] *,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stCaptionContainer"] {{ color: #203451 !important; }}
    input:focus, textarea:focus {{
        border-color: #438bd5 !important;
        box-shadow: 0 0 0 2px rgba(67,139,213,0.18) !important;
    }}

    .stButton button, .stFormSubmitButton button, .stLinkButton a {{
        background: linear-gradient(110deg, #438bd5, #7770d9);
        color: white !important;
        border: none;
        border-radius: 11px;
        font-weight: 700;
        min-height: 45px;
        transition: all 0.25s ease;
        box-shadow: 0 4px 12px rgba(70,100,170,0.15);
    }}

    .stButton button:hover, .stFormSubmitButton button:hover,
    .stLinkButton a:hover {{
        background: linear-gradient(110deg, #326fba, #625ac5);
        transform: translateY(-2px);
        box-shadow: 0 7px 16px rgba(70,100,170,0.22);
        border: 1px solid #ffffff;
    }}

    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: rgba(255,255,255,0.90);
        border: 1px solid rgba(150,190,190,0.35);
        border-radius: 17px;
        padding: 12px;
        box-shadow: 0 7px 22px rgba(45,90,100,0.08);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
        animation: pageEntrance 0.7s ease-out;
    }}

    [data-testid="stVerticalBlockBorderWrapper"] h3 {{ color: #204c68 !important; }}
    [data-testid="stVerticalBlockBorderWrapper"] p {{ color: #344b60 !important; }}
    hr {{ border-color: rgba(90,120,160,0.22); }}
    footer {{ visibility: hidden; }}

    .success-animation {{
        text-align: center;
        padding: 18px 12px 24px 12px;
        margin: 8px 0 20px 0;
        animation: pageEntrance 0.8s ease-out;
    }}
    .success-circle {{
        width: 76px;
        height: 76px;
        background: #d9fbe8;
        border: 3px solid #28a66a;
        border-radius: 50%;
        margin: 0 auto 12px auto;
        display: flex;
        align-items: center;
        justify-content: center;
        animation: successPop 0.65s ease-out;
    }}
    .success-circle span {{
        color: #16834e;
        font-size: 45px;
        font-weight: bold;
        line-height: 1;
    }}
    .success-animation h2 {{ color: #16834e !important; margin-bottom: 4px; }}
    .success-animation p {{ color: #36536b; }}

    @media (prefers-reduced-motion: reduce) {{
        *, *::before, *::after {{ animation: none !important; transition: none !important; }}
    }}
    </style>
    """,
    unsafe_allow_html=True
)


# ==================================================
# 7. WEBSITE HEADER
# ==================================================
def show_header():
    st.title("🎓 ScholarLens")
    st.caption("DISCOVER • QUALIFY • APPLY")
    st.write(
        "Discover scholarship opportunities "
        "that support your engineering journey."
    )
    st.divider()


# ==================================================
# 8. HOME PAGE
# ==================================================
if st.session_state.page == "home":
    show_header()
    st.title("Welcome to ScholarLens")
    st.subheader("Your journey towards better opportunities starts here.")
    st.write(
        "ScholarLens helps engineering students discover "
        "scholarships based on their academic profile, "
        "personal details and eligibility requirements."
    )

    st.write("### Why use ScholarLens?")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """<div class="feature-card">
            <h3>Discover Opportunities</h3>
            <p>Explore scholarships from different providers.</p>
            </div>""",
            unsafe_allow_html=True
        )
    with col2:
        st.markdown(
            """<div class="feature-card">
            <h3>Personalised Matching</h3>
            <p>Find potential scholarships based on your profile.</p>
            </div>""",
            unsafe_allow_html=True
        )
    with col3:
        st.markdown(
            """<div class="feature-card">
            <h3>Official Application Links</h3>
            <p>Access the official scholarship websites.</p>
            </div>""",
            unsafe_allow_html=True
        )

    st.divider()
    st.subheader("Get Started")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Register", use_container_width=True):
            st.session_state.page = "register"
            st.rerun()
    with col2:
        if st.button("Login", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()


# ==================================================
# 9. REGISTRATION PAGE
# ==================================================
elif st.session_state.page == "register":
    show_header()
    st.title("Create Your Account")
    st.write("Enter your basic details to create your account.")

    with st.form("registration_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        password = st.text_input("Create Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        submitted = st.form_submit_button(
            "Create Account",
            use_container_width=True
        )

    if submitted:
        try:
            if not name.strip():
                raise ValueError("Enter your full name.")
            if not email.strip() or "@" not in email:
                raise ValueError("Enter a valid email address.")
            if len(password) < 8:
                raise ValueError("Password must have at least 8 characters.")
            if password != confirm_password:
                raise ValueError("Passwords do not match.")

            students = load_students()
            if (
                not students.empty
                and "email" in students.columns
                and students["email"].astype(str).str.strip().str.lower().eq(
                    email.strip().lower()
                ).any()
            ):
                raise ValueError("This email is already registered. Please log in.")

            salt, password_hash = hash_password(password)
            student = {
                "name": name.strip(),
                "email": email.strip(),
                "password_salt": salt,
                "password_hash": password_hash,
                "education_level": "Undergraduate",
                "course": "",
                "state": "",
                "category": "",
                "study_year": "",
                "gender": "",
                "family_income": None,
                "disability_status": ""
            }

            save_student(student)
            st.session_state.student = student
            st.session_state.account_created = True
            st.session_state.page = "details"
            st.rerun()

        except ValueError as error:
            st.error(str(error))
        except Exception as error:
            st.error(f"Registration error: {error}")

    if st.button("Back to Welcome Page"):
        st.session_state.page = "home"
        st.rerun()


# ==================================================
# 10. LOGIN PAGE
# ==================================================
elif st.session_state.page == "login":
    show_header()
    st.title("Welcome Back")
    st.write("Log in to access your ScholarLens account.")

    with st.form("login_form"):
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")
        login_clicked = st.form_submit_button("Login", use_container_width=True)

    if login_clicked:
        students = load_students()
        if students.empty:
            st.error("No accounts found. Please register first.")
        elif not {"email", "password_salt", "password_hash"}.issubset(students.columns):
            st.error("Account data is incomplete. Please register a new account.")
        else:
            account = students[
                students["email"].astype(str).str.strip().str.lower()
                == email.strip().lower()
            ]

            if account.empty:
                st.error("Email address not found.")
            else:
                saved = account.iloc[0]
                try:
                    valid = verify_password(
                        password,
                        str(saved["password_salt"]),
                        str(saved["password_hash"])
                    )
                except Exception:
                    valid = False

                if valid:
                    student = saved.to_dict()
                    st.session_state.student = student
                    st.session_state.account_created = False

                    if (
                        not str(student.get("course", "")).strip()
                        or not str(student.get("state", "")).strip()
                    ):
                        st.session_state.page = "details"
                    else:
                        st.session_state.page = "results"
                    st.rerun()
                else:
                    st.error("Incorrect password.")

    if st.button("Back to Welcome Page"):
        st.session_state.page = "home"
        st.rerun()


# ==================================================
# 11. STUDENT ACADEMIC DETAILS PAGE
# ==================================================
elif st.session_state.page == "details":
    show_header()

    # This success message appears once after a new account is created.
    if st.session_state.account_created:
        st.markdown(
            """
            <div class="success-animation">
                <div class="success-circle"><span>✓</span></div>
                <h2>Account Created Successfully!</h2>
                <p>Welcome to ScholarLens. Let's get started!</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.session_state.account_created = False

    student = st.session_state.student
    if student is None:
        st.warning("Please register or log in first.")
        if st.button("Go to Welcome Page"):
            st.session_state.page = "home"
            st.rerun()
    else:
        st.title("Complete Your Student Profile")
        st.write(
            "Provide the details required to find "
            "scholarships matching your profile."
        )

        with st.form("student_details_form"):
            st.subheader("Student Information")

            # Empty initial selections ensure students actively choose their details.
            col1, col2, col3 = st.columns(3)
            with col1:
                course = st.selectbox(
                    "Branch",
                    [
                        "Computer Science and Engineering",
                        "Information Technology",
                        "Artificial Intelligence and Machine Learning",
                        "Data Science",
                        "Electronics and Communication Engineering",
                        "Electrical and Electronics Engineering",
                        "Mechanical Engineering",
                        "Civil Engineering",
                        "Chemical Engineering",
                        "Biotechnology",
                        "Automobile Engineering",
                        "Aerospace Engineering",
                        "Other Engineering Branch"
                    ],
                    index=None,
                    placeholder="Select your branch"
                )
            with col2:
                state = st.selectbox(
                    "State",
                    [
                        "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar",
                        "Chhattisgarh", "Goa", "Gujarat", "Haryana",
                        "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala",
                        "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
                        "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan",
                        "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
                        "Uttar Pradesh", "Uttarakhand", "West Bengal"
                    ],
                    index=None,
                    placeholder="Select your state"
                )
            with col3:
                study_year = st.selectbox(
                    "Current Year of Study",
                    ["First Year", "Second Year", "Third Year", "Fourth Year", "Final Year"],
                    index=None,
                    placeholder="Select your year"
                )

            col1, col2 = st.columns(2)
            with col1:
                category = st.selectbox(
                    "Category",
                    ["General", "OBC", "BC", "EBC", "SC", "ST", "EWS", "Other"],
                    index=None,
                    placeholder="Select your category",
                    key="profile_category"
                )
            with col2:
                gender = st.selectbox(
                    "Gender",
                    ["Female", "Male", "Other", "Prefer not to say"],
                    index=None,
                    placeholder="Select your gender",
                    key="profile_gender"
                )

            st.divider()
            st.subheader("Additional Eligibility Information")
            family_income = st.text_input(
                "Annual Family Income (₹) - Optional",
                placeholder="Enter annual family income"
            )
            disability_status = st.selectbox(
                "Do you have a disability?",
                ["No", "Yes", "Prefer not to say"],
                index=None,
                placeholder="Select an option"
            )
            details_submitted = st.form_submit_button(
                "Save Profile & Find Scholarships",
                use_container_width=True
            )

        if details_submitted:
            try:
                required_values = {
                    "Branch": course,
                    "State": state,
                    "Current Year of Study": study_year,
                    "Category": category,
                    "Gender": gender,
                    "Disability information": disability_status
                }
                missing = [label for label, value in required_values.items() if not value]
                if missing:
                    raise ValueError("Please select: " + ", ".join(missing) + ".")

                income_value = None
                if family_income.strip():
                    income_value = float(family_income)
                    if income_value < 0:
                        raise ValueError("Income cannot be negative.")

                student.update({
                    "education_level": "Undergraduate",
                    "course": course,
                    "state": state,
                    "study_year": study_year,
                    "category": category,
                    "gender": gender,
                    "family_income": income_value,
                    "disability_status": disability_status
                })

                save_student(student)
                st.session_state.student = student
                st.session_state.page = "results"
                st.rerun()

            except ValueError as error:
                st.error(str(error) if str(error) else "Enter a valid income.")
            except Exception as error:
                st.error(f"Unable to save profile: {error}")


# ==================================================
# 12. SCHOLARSHIP RESULTS PAGE
# ==================================================
elif st.session_state.page == "results":
    show_header()
    student = st.session_state.student

    if student is None:
        st.warning("Please log in to continue.")
        if st.button("Go to Login"):
            st.session_state.page = "login"
            st.rerun()
    else:
        st.title("Your Scholarship Recommendations")
        st.write(f"Welcome, {student.get('name', 'Student')}!")
        st.info(
            "ScholarLens displays potential matches based on "
            "your profile. Always verify the complete eligibility "
            "conditions on the official scholarship website."
        )

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Edit Student Profile", use_container_width=True):
                st.session_state.page = "details"
                st.rerun()
        with col2:
            if st.button("Logout", use_container_width=True):
                st.session_state.student = None
                st.session_state.account_created = False
                st.session_state.page = "home"
                st.rerun()

        st.divider()

        try:
            results = recommend_scholarships(student)
            if results is None or results.empty:
                st.warning("No potential matching scholarships found.")
            else:
                st.success(f"{len(results)} potential scholarship matches found.")

                for _, row in results.iterrows():
                    with st.container(border=True):
                        st.subheader(row.get("scholarship_name", "Scholarship"))
                        st.write("**Provider:**", row.get("provider", "Not specified"))

                        status = row.get("application_status")
                        if pd.isna(status) or not str(status).strip():
                            status = "Check official website"
                        st.write("**Application Status:**", status)

                        deadline = row.get("deadline")
                        if pd.isna(deadline) or not str(deadline).strip():
                            st.write("**Deadline:** Check official website")
                        else:
                            st.write("**Deadline:**", str(deadline))

                        # Prefer a dedicated scholarship page over a general portal.
                        direct_url = ""
                        link_label = "Open Scholarship / Apply Now"

                        for column in [
                            "application_url",
                            "display_url",
                            "application_link",
                            "official_url"
                        ]:
                            candidate = row.get(column, "")
                            if pd.notna(candidate) and str(candidate).strip():
                                direct_url = str(candidate).strip()
                                if column == "official_url":
                                    link_label = "View on Official Website"
                                break

                        if direct_url.startswith(("https://", "http://")):
                            st.link_button(
                                link_label,
                                direct_url,
                                use_container_width=False
                            )
                        else:
                            st.warning(
                                "A valid scholarship link is not available yet. "
                                "Please add the direct scholarship page URL to "
                                "the dataset when one is available."
                            )

                        st.caption(
                            "Check the official eligibility rules "
                            "and application dates before applying."
                        )

        except Exception as error:
            st.error(f"Unable to display scholarships: {error}")


# ==================================================
# 13. FOOTER
# ==================================================
st.divider()
st.caption("© 2026 ScholarLens | Engineering Scholarship Discovery Portal")
