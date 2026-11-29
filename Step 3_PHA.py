
from pathlib import Path
import pandas as pd
import numpy as np
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_DIR = Path(
    r"E:\Document 2025\Yuan Ze University Taiwan S2\Prepare publication"
    r"\6th review paper\New revision\Review methodology"
)

OUTPUT_DIR = BASE_DIR / "PHA_Literature_Review_Output"

INPUT_FILE = OUTPUT_DIR / "Coding2_Triple_Search_Candidates.csv"

MANUAL_FILE = OUTPUT_DIR / "Coding3_Manual_Screening.xlsx"

# ============================================================
# 2. SCREENING CONFIGURATION
# ============================================================

RQ_COLUMNS = {
    "RQ1": "Microbial platforms",
    "RQ2": "Biological and process factors",
    "RQ3": "AI and computational methods",
    "RQ4": "PHA applications",
    "RQ5": "TEA, LCA and industrial feasibility"
}

MANUAL_COLUMNS = [
    "Human_Label",
    "Selection_Reason",
    "Exclusion_Reason",
    "Reviewer_Notes",
    "RQ1",
    "RQ2",
    "RQ3",
    "RQ4",
    "RQ5"
]

# ============================================================
# 3. LOAD CODING 2 CANDIDATES
# ============================================================

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Coding 2 candidate file not found:\n{INPUT_FILE}"
    )

source_df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig",
    low_memory=False
)

if source_df.empty:
    raise ValueError(
        "No triple-search candidates were found. "
        "Check Coding 2 output."
    )

if "Record_Key" not in source_df.columns:
    raise ValueError(
        "Record_Key column is missing from Coding 2 candidates."
    )

if source_df["Record_Key"].isna().any():
    raise ValueError(
        "Missing Record_Key values detected. "
        "Please correct the input before screening."
    )

if source_df["Record_Key"].duplicated().any():
    raise ValueError(
        "Duplicate Record_Key values detected in Coding 2 candidates."
    )

print("\n========== CODING 3 ==========")
print(f"Triple-search candidates: {len(source_df)}")

# ============================================================
# 4. CREATE MANUAL SCREENING WORKBOOK
# ============================================================

if not MANUAL_FILE.exists():

    manual_df = source_df.copy()

    for column in MANUAL_COLUMNS:
        manual_df[column] = ""

    instructions = pd.DataFrame({
        "Item": [
            "Purpose",
            "Input",
            "Human_Label",
            "Selection_Reason",
            "Exclusion_Reason",
            "Reviewer_Notes",
            "RQ1-RQ5",
            "RQ assignment",
            "Uncertain",
            "Important"
        ],
        "Instructions": [
            "One-time manual screening of all triple-search candidates.",
            "Only records found in S1, S2 and S3 are included.",
            "Choose Include, Exclude or Uncertain.",
            "Briefly explain why the article is included.",
            "Provide a reason when the article is excluded.",
            "Optional additional comments.",
            "Choose Yes or No for each research question.",
            "An included article should contribute to at least one RQ.",
            "Use when title and abstract do not provide sufficient information.",
            "Do not change Record_Key or original bibliographic metadata."
        ]
    })

    with pd.ExcelWriter(
        MANUAL_FILE,
        engine="openpyxl"
    ) as writer:

        instructions.to_excel(
            writer,
            sheet_name="Instructions",
            index=False
        )

        manual_df.to_excel(
            writer,
            sheet_name="Manual_Screening",
            index=False
        )

    # Add dropdowns and formatting
    wb = load_workbook(MANUAL_FILE)
    ws = wb["Manual_Screening"]

    header_map = {
        cell.value: cell.column
        for cell in ws[1]
    }

    label_col = header_map["Human_Label"]

    label_validation = DataValidation(
        type="list",
        formula1='"Include,Exclude,Uncertain"',
        allow_blank=True
    )

    ws.add_data_validation(label_validation)

    label_validation.add(
        f"{ws.cell(2, label_col).coordinate}:"
        f"{ws.cell(ws.max_row, label_col).coordinate}"
    )

    for rq in RQ_COLUMNS:
        col = header_map[rq]

        validation = DataValidation(
            type="list",
            formula1='"Yes,No"',
            allow_blank=True
        )

        ws.add_data_validation(validation)

        validation.add(
            f"{ws.cell(2, col).coordinate}:"
            f"{ws.cell(ws.max_row, col).coordinate}"
        )

    # Header formatting
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            fill_type="solid",
            fgColor="1F4E78"
        )
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True
        )

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    for column_cells in ws.columns:
        letter = column_cells[0].column_letter
        ws.column_dimensions[letter].width = 20

    for name in [
        "Selection_Reason",
        "Exclusion_Reason",
        "Reviewer_Notes"
    ]:
        col = header_map[name]
        ws.column_dimensions[
            ws.cell(1, col).column_letter
        ].width = 35

    wb.save(MANUAL_FILE)

    print("\nManual screening workbook created.")
    print(f"File: {MANUAL_FILE}")
    print(f"Records to screen: {len(manual_df)}")
    print("\nFill in the Excel file and save it.")
    print("Then run this script again to process your decisions.")

    raise SystemExit

# ============================================================
# 5. READ COMPLETED MANUAL SCREENING
# ============================================================

manual_df = pd.read_excel(
    MANUAL_FILE,
    sheet_name="Manual_Screening",
    dtype={"Record_Key": str}
)

if len(manual_df) != len(source_df):
    raise ValueError(
        "The number of records in the manual workbook "
        "does not match Coding 2 candidates."
    )

if manual_df["Record_Key"].duplicated().any():
    raise ValueError(
        "Duplicate Record_Key values detected in manual workbook."
    )

# Check exact candidate identity
source_keys = set(source_df["Record_Key"].astype(str))
manual_keys = set(manual_df["Record_Key"].astype(str))

if source_keys != manual_keys:
    raise ValueError(
        "Record_Key values do not match Coding 2 candidates. "
        "Do not modify or remove candidate records."
    )

# ============================================================
# 6. VALIDATE HUMAN DECISIONS
# ============================================================

manual_df["Human_Label"] = (
    manual_df["Human_Label"]
    .astype("string")
    .str.strip()
)

valid_labels = ["Include", "Exclude", "Uncertain"]

invalid_labels = manual_df[
    ~manual_df["Human_Label"].isin(valid_labels)
]

if not invalid_labels.empty:
    raise ValueError(
        f"{len(invalid_labels)} records have missing or invalid "
        "Human_Label values. Complete all screening decisions."
    )

# Validate RQ values
for rq in RQ_COLUMNS:

    manual_df[rq] = (
        manual_df[rq]
        .astype("string")
        .str.strip()
    )

    invalid_rq = manual_df[
        ~manual_df[rq].isin(["Yes", "No"])
    ]

    if not invalid_rq.empty:
        raise ValueError(
            f"{rq}: {len(invalid_rq)} missing or invalid values. "
            "Use Yes or No."
        )

# Validate inclusion reasons
included = manual_df[
    manual_df["Human_Label"] == "Include"
]

if included["Selection_Reason"].isna().any() or (
    included["Selection_Reason"].astype(str).str.strip() == ""
).any():
    raise ValueError(
        "Every included article must have a Selection_Reason."
    )

# Validate exclusion reasons
excluded = manual_df[
    manual_df["Human_Label"] == "Exclude"
]

if excluded["Exclusion_Reason"].isna().any() or (
    excluded["Exclusion_Reason"].astype(str).str.strip() == ""
).any():
    raise ValueError(
        "Every excluded article must have an Exclusion_Reason."
    )

# Included articles must contribute to at least one RQ
included_rq = included[list(RQ_COLUMNS.keys())].eq("Yes").any(axis=1)

if not included_rq.all():
    raise ValueError(
        "Some included articles have no assigned research question. "
        "Assign at least one RQ to every included article."
    )

# ============================================================
# 7. SEPARATE FINAL DECISIONS
# ============================================================

included = manual_df[
    manual_df["Human_Label"] == "Include"
].copy()

excluded = manual_df[
    manual_df["Human_Label"] == "Exclude"
].copy()

uncertain = manual_df[
    manual_df["Human_Label"] == "Uncertain"
].copy()

# ============================================================
# 8. EXPORT ALL DECISIONS
# ============================================================

manual_df.to_csv(
    OUTPUT_DIR / "Coding3_All_Manual_Decisions.csv",
    index=False,
    encoding="utf-8-sig"
)

included.to_csv(
    OUTPUT_DIR / "Coding3_Included.csv",
    index=False,
    encoding="utf-8-sig"
)

excluded.to_csv(
    OUTPUT_DIR / "Coding3_Excluded.csv",
    index=False,
    encoding="utf-8-sig"
)

uncertain.to_csv(
    OUTPUT_DIR / "Coding3_Uncertain.csv",
    index=False,
    encoding="utf-8-sig"
)

# ============================================================
# 9. PRISMA SCREENING SUMMARY
# ============================================================

total_candidates = len(manual_df)
n_included = len(included)
n_excluded = len(excluded)
n_uncertain = len(uncertain)

prisma_summary = pd.DataFrame({
    "Screening_Stage": [
        "Records identified in Coding 1",
        "Records selected by triple-search intersection",
        "Records manually screened",
        "Records included",
        "Records excluded",
        "Records uncertain / unresolved"
    ],
    "Number_of_Records": [
        len(pd.read_csv(
            OUTPUT_DIR / "Coding2_All_Records.csv",
            encoding="utf-8-sig",
            low_memory=False
        )),
        total_candidates,
        total_candidates,
        n_included,
        n_excluded,
        n_uncertain
    ]
})

# ============================================================
# 10. RQ SUMMARY
# ============================================================

rq_summary_rows = []

for rq, description in RQ_COLUMNS.items():

    count = (
        included[rq] == "Yes"
    ).sum()

    rq_summary_rows.append({
        "Research_Question": rq,
        "Description": description,
        "Included_Articles": count
    })

rq_summary = pd.DataFrame(rq_summary_rows)

# ============================================================
# 11. RQ COMBINATION SUMMARY
# ============================================================

rq_columns = list(RQ_COLUMNS.keys())

included["RQ_Combination"] = included[
    rq_columns
].apply(
    lambda row: "+".join(
        rq for rq in rq_columns
        if row[rq] == "Yes"
    ),
    axis=1
)

rq_combinations = (
    included["RQ_Combination"]
    .value_counts()
    .rename_axis("RQ_Combination")
    .reset_index(name="Article_Count")
)

# ============================================================
# 12. EXPORT PRISMA AND RQ REPORT
# ============================================================

with pd.ExcelWriter(
    OUTPUT_DIR / "Coding3_PRISMA_and_RQ_Summary.xlsx",
    engine="openpyxl"
) as writer:

    prisma_summary.to_excel(
        writer,
        sheet_name="PRISMA_Summary",
        index=False
    )

    rq_summary.to_excel(
        writer,
        sheet_name="RQ_Summary",
        index=False
    )

    rq_combinations.to_excel(
        writer,
        sheet_name="RQ_Combinations",
        index=False
    )

    included.to_excel(
        writer,
        sheet_name="Final_Included",
        index=False
    )

    excluded.to_excel(
        writer,
        sheet_name="Final_Excluded",
        index=False
    )

    uncertain.to_excel(
        writer,
        sheet_name="Uncertain",
        index=False
    )

# ============================================================
# 13. FINAL TERMINAL REPORT
# ============================================================

print("\n========== CODING 3 RESULTS ==========")

print(f"Triple-search candidates: {total_candidates}")
print(f"Manually screened: {total_candidates}")
print(f"Included: {n_included}")
print(f"Excluded: {n_excluded}")
print(f"Uncertain: {n_uncertain}")

if n_uncertain > 0:
    print("\nWARNING:")
    print(
        "Some records remain uncertain. "
        "Resolve them before declaring the final review dataset."
    )
else:
    print("\nAll records have final Include/Exclude decisions.")

print("\nRQ SUMMARY")

for _, row in rq_summary.iterrows():
    print(
        f"{row['Research_Question']}: "
        f"{row['Included_Articles']}"
    )

print("\nOutput folder:")
print(OUTPUT_DIR)

print("\nCODING 3 COMPLETED")
print("====================================")
