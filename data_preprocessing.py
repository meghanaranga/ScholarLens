import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
INPUT_FILE = os.path.join(DATA_DIR, "scholarships.csv")
OUTPUT_FILE = os.path.join(DATA_DIR, "cleaned_scholarships.csv")

REQUIRED_COLUMNS = [
    "scholarship_id", "scholarship_name", "provider", "education_level",
    "state", "category", "min_percentage", "min_cgpa", "max_family_income",
    "amount_inr", "course", "deadline", "official_url", "application_status",
    "eligibility_notes"
]
OPTIONAL_COLUMNS = [
    "gender", "disability_required", "min_disability_percentage",
    "disability_certificate_required", "study_year", "aicte_approved_required",
    "application_url", "display_url", "application_link", "description"
]


def main():
    print("=" * 52)
    print("SCHOLARLENS - DATA PREPROCESSING")
    print("=" * 52)
    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(f"Input dataset not found: {INPUT_FILE}")
    df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False)
    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))

    for column in OPTIONAL_COLUMNS:
        if column not in df.columns:
            df[column] = ""

    # Trim text without converting empty fields into the literal word 'nan'.
    for column in df.columns:
        df[column] = df[column].astype(str).str.strip()
    df = df.drop_duplicates(subset=["scholarship_id"], keep="first")
    df = df[(df["scholarship_id"] != "") & (df["scholarship_name"] != "")].copy()

    for column in ["min_percentage", "min_cgpa", "max_family_income", "amount_inr", "min_disability_percentage"]:
        df[column] = pd.to_numeric(df[column].str.replace(",", "", regex=False).str.replace("₹", "", regex=False), errors="coerce")
    parsed_deadline = pd.to_datetime(df["deadline"], errors="coerce", dayfirst=True)
    # Keep unparseable original text so the source information is not silently lost.
    df["deadline"] = parsed_deadline.dt.strftime("%Y-%m-%d").fillna(df["deadline"])

    # Keep both general official portal and any supplied direct scholarship URLs.
    for column in ["official_url", "application_url", "display_url", "application_link"]:
        df[column] = df[column].astype(str).str.strip()
        invalid = df[column].ne("") & ~df[column].str.startswith(("https://", "http://"), na=False)
        if invalid.any():
            print(f"Warning: {invalid.sum()} non-http(s) value(s) in {column}.")

    df.to_csv(OUTPUT_FILE, index=False)
    print("Original records:", len(pd.read_csv(INPUT_FILE)))
    print("Cleaned records:", len(df))
    print("Saved:", OUTPUT_FILE)
    print("Direct-link columns available:", [c for c in ["application_url", "display_url", "application_link"] if c in df.columns])


if __name__ == "__main__":
    main()
