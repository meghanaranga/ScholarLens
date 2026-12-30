import os
import re
import pandas as pd


def _blank(value):
    if value is None:
        return True
    try:
        if pd.isna(value):
            return True
    except (TypeError, ValueError):
        pass
    return str(value).strip().lower() in {"", "nan", "none", "null"}


def _norm(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value).lower()).strip()


def _number(value):
    if _blank(value):
        return None
    try:
        return float(str(value).replace(",", "").replace("₹", "").strip())
    except (TypeError, ValueError):
        return None


def _is_all(value):
    return _norm(value) in {"all", "any", "all categories", "not applicable", "na", "n a"}


def _same_or_all(required, actual):
    return _blank(required) or _is_all(required) or _norm(required) == _norm(actual)


def _course_matches(required, actual):
    if _same_or_all(required, actual):
        return True
    req, act = _norm(required), _norm(actual)
    engineering_terms = ("engineering", "technology", "b tech", "b e", "degree courses")
    # Broad engineering scheme descriptions should include specific engineering branches.
    if any(term in req for term in engineering_terms) and any(term in act for term in engineering_terms):
        return True
    aliases = {
        "computer science and engineering": ["computer science", "cse"],
        "information technology": ["information technology", "it"],
        "electronics and communication engineering": ["ece", "electronics communication"],
        "electrical and electronics engineering": ["eee", "electrical electronics"],
        "artificial intelligence and machine learning": ["aiml", "artificial intelligence", "machine learning"],
        "data science": ["data science", "ds"],
    }
    for branch, terms in aliases.items():
        if act == _norm(branch) or act in terms:
            return req == _norm(branch) or req in terms or any(term in req for term in terms)
    return False


def _gender_requirement(row):
    explicit = row.get("gender", "")
    if not _blank(explicit) and not _is_all(explicit):
        value = _norm(explicit)
        if value in {"female", "women", "woman", "girl"}:
            return "female"
        if value in {"male", "men", "man", "boy"}:
            return "male"
    text = " ".join(str(row.get(c, "")) for c in ["scholarship_name", "eligibility_notes", "description", "scheme_name"] if not _blank(row.get(c)))
    text = _norm(text)
    # Detect explicit women/girls-only eligibility wording, not incidental mentions.
    if re.search(r"\b(only for|for) (girl students|girls|female students|women|woman|female candidates)\b", text) or re.search(r"\b(women|girls|female students) only\b", text):
        return "female"
    if re.search(r"\b(only for|for) (boy students|boys|male students|men|male candidates)\b", text) or re.search(r"\b(men|boys|male students) only\b", text):
        return "male"
    return None


def _disability_specific(row):
    flag = row.get("disability_required", "")
    if not _blank(flag) and _norm(flag) in {"yes", "true", "1", "required"}:
        return True
    text = " ".join(str(row.get(c, "")) for c in ["scholarship_name", "eligibility_notes", "description", "scheme_name"] if not _blank(row.get(c)))
    text = _norm(text)
    return bool(re.search(r"\b(persons with disabilities|person with disability|students with disabilities|disabled students|differently abled|disability scholarship|benchmark disabilities)\b", text))


def recommend_scholarships(student):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, "data", "cleaned_scholarships.csv")
    if not os.path.exists(file_path):
        print("Scholarship dataset not found:", file_path)
        return pd.DataFrame()
    try:
        scholarships = pd.read_csv(file_path).fillna("")
    except Exception as error:
        print("Error reading scholarship dataset:", error)
        return pd.DataFrame()

    matches = []
    student_gender = _norm(student.get("gender", ""))
    student_disability = _norm(student.get("disability_status", ""))
    for _, row in scholarships.iterrows():
        # Basic profile matching
        checks = [
            _same_or_all(row.get("education_level", ""), student.get("education_level", "")),
            _same_or_all(row.get("state", ""), student.get("state", "")),
            _same_or_all(row.get("category", ""), student.get("category", "")),
            _course_matches(row.get("course", ""), student.get("course", "")),
            _same_or_all(row.get("study_year", ""), student.get("study_year", "")),
        ]
        if not all(checks):
            continue

        # Gender restrictions: female-only and male-only schemes must not cross-match.
        required_gender = _gender_requirement(row)
        if required_gender == "female" and student_gender != "female":
            continue
        if required_gender == "male" and student_gender != "male":
            continue
        explicit_gender = _norm(row.get("gender", ""))
        if explicit_gender in {"female", "women", "woman", "girl"} and student_gender != "female":
            continue
        if explicit_gender in {"male", "men", "man", "boy"} and student_gender != "male":
            continue

        # Disability-specific scholarships are shown only to students who selected Yes.
        if _disability_specific(row) and student_disability != "yes":
            continue

        # Income and marks are checked only when the student supplied the value.
        max_income = _number(row.get("max_family_income", ""))
        student_income = _number(student.get("family_income", ""))
        if max_income is not None and student_income is not None and student_income > max_income:
            continue
        min_cgpa = _number(row.get("min_cgpa", ""))
        student_cgpa = _number(student.get("cgpa", ""))
        if min_cgpa is not None and student_cgpa is not None and student_cgpa < min_cgpa:
            continue
        min_percentage = _number(row.get("min_percentage", ""))
        student_percentage = _number(student.get("percentage", ""))
        if min_percentage is not None and student_percentage is not None and student_percentage < min_percentage:
            continue

        matches.append(row)
    return pd.DataFrame(matches).reset_index(drop=True)


if __name__ == "__main__":
    sample = {
        "education_level": "Undergraduate", "course": "Computer Science and Engineering",
        "state": "Telangana", "category": "OBC", "study_year": "First Year",
        "gender": "Male", "disability_status": "No", "family_income": 100000,
    }
    result = recommend_scholarships(sample)
    print("Potential matching scholarships:", len(result))
    if not result.empty:
        print(result[[c for c in ["scholarship_name", "provider", "gender", "disability_required"] if c in result.columns]].to_string(index=False))
