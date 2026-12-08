
import pandas as pd
from pathlib import Path

# ==========================================
# HEALTHCARE DATA GOVERNANCE AND CLEANING
# ==========================================

BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

INPUT_FILE = BASE_DIR / "healthcare_patients_sample.csv"

# Load original dataset
df = pd.read_csv(INPUT_FILE)

original_count = len(df)
issues = []

# Required columns
required_columns = [
    "PatientID", "Age", "Gender", "Diagnosis",
    "PrimaryMedication", "DosageMg",
    "TreatmentDurationDays", "Readmitted",
    "BloodPressure", "CholesterolLevel"
]

missing_columns = [c for c in required_columns if c not in df.columns]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

# Work on a copy; original dataset remains unchanged
data = df.copy()
data["_source_row"] = range(2, len(data) + 2)

# Convert numerical fields safely
numeric_columns = [
    "Age", "DosageMg",
    "TreatmentDurationDays", "CholesterolLevel"
]

for col in numeric_columns:
    converted = pd.to_numeric(data[col], errors="coerce")

    invalid = converted.isna() & data[col].notna()
    for idx in data.index[invalid]:
        issues.append({
            "SourceRow": data.loc[idx, "_source_row"],
            "PatientID": data.loc[idx, "PatientID"],
            "Field": col,
            "Issue": "Invalid numeric value",
            "Action": "Record excluded; value not invented"
        })

    data[col] = converted

# Missing-value checks
for col in required_columns:
    missing = data[col].isna() | (
        data[col].astype(str).str.strip() == ""
    )

    for idx in data.index[missing]:
        issues.append({
            "SourceRow": data.loc[idx, "_source_row"],
            "PatientID": data.loc[idx, "PatientID"],
            "Field": col,
            "Issue": "Missing value",
            "Action": "Record excluded; value not invented"
        })

# Age screening rule: 0 to 120 years
for idx in data.index[
    ~data["Age"].between(0, 120, inclusive="both")
]:
    issues.append({
        "SourceRow": data.loc[idx, "_source_row"],
        "PatientID": data.loc[idx, "PatientID"],
        "Field": "Age",
        "Issue": "Age outside configured range (0-120)",
        "Action": "Record excluded"
    })

# Non-negative dosage rule
for idx in data.index[data["DosageMg"] < 0]:
    issues.append({
        "SourceRow": data.loc[idx, "_source_row"],
        "PatientID": data.loc[idx, "PatientID"],
        "Field": "DosageMg",
        "Issue": "Negative dosage",
        "Action": "Record excluded"
    })

# Non-negative treatment duration
for idx in data.index[data["TreatmentDurationDays"] < 0]:
    issues.append({
        "SourceRow": data.loc[idx, "_source_row"],
        "PatientID": data.loc[idx, "PatientID"],
        "Field": "TreatmentDurationDays",
        "Issue": "Negative treatment duration",
        "Action": "Record excluded"
    })

# Positive cholesterol measurement
for idx in data.index[data["CholesterolLevel"] <= 0]:
    issues.append({
        "SourceRow": data.loc[idx, "_source_row"],
        "PatientID": data.loc[idx, "PatientID"],
        "Field": "CholesterolLevel",
        "Issue": "Value must be positive",
        "Action": "Record excluded"
    })

# Blood pressure format and logical checks
bp_pattern = r"^\s*(\d+)\s*/\s*(\d+)\s*$"
bp_parts = data["BloodPressure"].astype(str).str.extract(bp_pattern)

systolic = pd.to_numeric(bp_parts[0], errors="coerce")
diastolic = pd.to_numeric(bp_parts[1], errors="coerce")

invalid_bp = (
    systolic.isna()
    | diastolic.isna()
    | (systolic <= diastolic)
    | (systolic <= 0)
    | (diastolic <= 0)
)

for idx in data.index[invalid_bp]:
    issues.append({
        "SourceRow": data.loc[idx, "_source_row"],
        "PatientID": data.loc[idx, "PatientID"],
        "Field": "BloodPressure",
        "Issue": "Invalid blood pressure format or relationship",
        "Action": "Record excluded"
    })

# Duplicate patient ID check
duplicate_ids = (
    data["PatientID"].duplicated(keep=False)
    | data["PatientID"].isna()
)

for idx in data.index[duplicate_ids]:
    issues.append({
        "SourceRow": data.loc[idx, "_source_row"],
        "PatientID": data.loc[idx, "PatientID"],
        "Field": "PatientID",
        "Issue": "Missing or duplicate patient ID",
        "Action": "Record excluded"
    })

# Categorical checks
allowed_gender = ["Male", "Female"]
allowed_readmission = ["Yes", "No"]

for col, allowed in [
    ("Gender", allowed_gender),
    ("Readmitted", allowed_readmission)
]:
    invalid = ~data[col].isin(allowed)

    for idx in data.index[invalid]:
        issues.append({
            "SourceRow": data.loc[idx, "_source_row"],
            "PatientID": data.loc[idx, "PatientID"],
            "Field": col,
            "Issue": "Unexpected categorical value",
            "Action": "Record excluded"
        })

# Empty diagnosis and medication checks
for col in ["Diagnosis", "PrimaryMedication"]:
    invalid = data[col].astype(str).str.strip().eq("")

    for idx in data.index[invalid]:
        issues.append({
            "SourceRow": data.loc[idx, "_source_row"],
            "PatientID": data.loc[idx, "PatientID"],
            "Field": col,
            "Issue": "Empty text value",
            "Action": "Record excluded"
        })

# Collect all rows that have validation issues
invalid_rows = {
    item["SourceRow"] for item in issues
}

# Separate clean and rejected records
clean_data = data[
    ~data["_source_row"].isin(invalid_rows)
].copy()

rejected_data = data[
    data["_source_row"].isin(invalid_rows)
].copy()

# Remove internal tracking column
clean_data = clean_data.drop(columns=["_source_row"])
rejected_data = rejected_data.drop(columns=["_source_row"])

# Save cleaned dataset
clean_data.to_csv(
    OUTPUT_DIR / "cleaned_healthcare_patients.csv",
    index=False
)

# Save rejected records for review
rejected_data.to_csv(
    OUTPUT_DIR / "rejected_records.csv",
    index=False
)

# Save exception log
exception_df = pd.DataFrame(
    issues,
    columns=["SourceRow", "PatientID", "Field", "Issue", "Action"]
)

exception_df.to_csv(
    OUTPUT_DIR / "exception_log.csv",
    index=False
)

# Data dictionary
dictionary = [
    ["PatientID", "Identifier", "String", "Pseudonymous patient record ID"],
    ["Age", "Demographic", "Integer", "Patient age in years"],
    ["Gender", "Demographic", "String", "Recorded gender category"],
    ["Diagnosis", "Clinical", "String", "Recorded diagnosis"],
    ["PrimaryMedication", "Clinical", "String", "Primary medication name"],
    ["DosageMg", "Clinical", "Float", "Recorded medication dosage in mg"],
    ["TreatmentDurationDays", "Clinical", "Integer", "Treatment duration in days"],
    ["Readmitted", "Clinical", "String", "Readmission indicator"],
    ["BloodPressure", "Clinical", "String", "Blood pressure in systolic/diastolic format"],
    ["CholesterolLevel", "Clinical", "Integer", "Recorded cholesterol measurement; unit not specified"]
]

dictionary_df = pd.DataFrame(
    dictionary,
    columns=["Field", "Classification", "DataType", "Description"]
)

dictionary_df["PrivacyNotes"] = (
    "No direct name, address, phone number or email supplied; "
    "training data is labelled de-identified. "
    "Pseudonymous IDs and clinical data may still carry re-identification risk."
)

dictionary_df.to_csv(
    OUTPUT_DIR / "data_dictionary.csv",
    index=False
)

# Validation summary
summary = [
    ["Original records", original_count],
    ["Clean records", len(clean_data)],
    ["Rejected records", len(rejected_data)],
    ["Total exceptions", len(exception_df)],
    ["Missing values in original dataset", int(df.isna().sum().sum())],
    ["Duplicate patient IDs in original dataset",
     int(df["PatientID"].duplicated(keep=False).sum())]
]

pd.DataFrame(
    summary,
    columns=["Metric", "Result"]
).to_csv(
    OUTPUT_DIR / "validation_summary.csv",
    index=False
)

print("\nHEALTHCARE DATA CLEANING COMPLETED")
print("----------------------------------")
print(f"Original records : {original_count}")
print(f"Clean records    : {len(clean_data)}")
print(f"Rejected records : {len(rejected_data)}")
print(f"Exceptions       : {len(exception_df)}")
print(f"\nAll output files saved in: {OUTPUT_DIR}")
