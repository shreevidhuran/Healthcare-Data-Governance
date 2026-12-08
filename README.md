
# Healthcare Data Governance and Cleaning

## Project Overview
This project demonstrates privacy-aware healthcare data governance and data cleaning using Python and Pandas.

The project uses a supplied synthetic, de-identified patient dataset to perform data validation, quality checks, and reproducible cleaning.

## Objectives
- Classify healthcare data fields.
- Document privacy and de-identification considerations.
- Validate data types and numerical ranges.
- Identify missing values and duplicate patient IDs.
- Detect invalid records.
- Clean records without inventing clinical values.
- Generate a data dictionary and exception log.

## Technologies Used
- Python 3.14.2
- Pandas
- CSV
- Visual Studio Code

## Project Structure

```text
Healthcare-Data-Governance/
│
├── healthcare_patients_sample.csv
├── clean_healthcare_data.py
├── README.md
│
└── output/
    ├── cleaned_healthcare_patients.csv
    ├── rejected_records.csv
    ├── exception_log.csv
    ├── data_dictionary.csv
    └── validation_summary.csv
```

## Validation Rules
1. Required columns are checked.
2. Numerical fields are validated.
3. Age is checked against the configured 0-120 range.
4. Negative dosage values are rejected.
5. Negative treatment durations are rejected.
6. Blood pressure format and logical relationships are checked.
7. Missing and duplicate patient IDs are identified.
8. Gender and readmission categories are validated.
9. Missing clinical values are not artificially filled.

## Execution

Install Pandas:

```bash
python -m pip install pandas
```

Run the program:

```bash
python clean_healthcare_data.py
```

The output folder is generated automatically.

## Execution Results

| Metric | Result |
|---|---:|
| Original records | 10 |
| Clean records | 10 |
| Rejected records | 0 |
| Exceptions | 0 |
| Duplicate patient IDs | 0 |

## Privacy and Data Governance

The supplied training dataset is labelled de-identified and does not contain direct identifiers such as patient names, addresses, phone numbers, or email addresses.

Patient IDs and clinical information may still carry re-identification risks. This project therefore treats the dataset as privacy-sensitive and does not claim that it is fully anonymous or suitable for unrestricted clinical use.

## Conclusion

The supplied dataset passed all implemented validation checks. All 10 records were retained in the cleaned dataset.

The cleaning process is reproducible and generates a cleaned dataset, rejected-record file, exception log, data dictionary, and validation summary.

## Disclaimer

This is an educational data analytics project using synthetic training data. It is not intended for clinical diagnosis or treatment decisions.
