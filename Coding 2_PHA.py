
from pathlib import Path
import pandas as pd
import re

# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_DIR = Path(
    r"E:\Document 2025\Yuan Ze University Taiwan S2\Prepare publication"
    r"\6th review paper\New revision\Review methodology"
)

OUTPUT_DIR = BASE_DIR / "PHA_Literature_Review_Output"

INPUT_FILE = OUTPUT_DIR / "Coding1_Master_Database.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# 2. LOAD DATA
# ============================================================

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Coding 1 master database not found:\n{INPUT_FILE}"
    )

df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig",
    low_memory=False
)

if "Search_Set_Provenance" not in df.columns:
    raise ValueError(
        "Search_Set_Provenance column is missing. "
        "Please check Coding 1 output."
    )

print("\n========== CODING 2 ==========")
print(f"Total records from Coding 1: {len(df)}")

# ============================================================
# 3. EXTRACT SEARCH SET PROVENANCE
# ============================================================

def extract_search_sets(value):

    if pd.isna(value):
        return tuple()

    text = str(value).upper()

    found = set(
        re.findall(
            r"(?<![A-Z0-9])S[123](?![A-Z0-9])",
            text
        )
    )

    return tuple(sorted(found))


df["Search_Sets"] = df["Search_Set_Provenance"].apply(
    extract_search_sets
)

df["Number_of_Search_Sets"] = df["Search_Sets"].apply(len)

# ============================================================
# 4. CLASSIFY SEARCH SET COMBINATIONS
# ============================================================

def classify_group(search_sets):

    if search_sets == ("S1",):
        return "S1_only"

    elif search_sets == ("S2",):
        return "S2_only"

    elif search_sets == ("S3",):
        return "S3_only"

    elif search_sets == ("S1", "S2"):
        return "S1_S2_only"

    elif search_sets == ("S1", "S3"):
        return "S1_S3_only"

    elif search_sets == ("S2", "S3"):
        return "S2_S3_only"

    elif search_sets == ("S1", "S2", "S3"):
        return "S1_S2_S3"

    return "Unknown_or_Missing"


df["Overlap_Group"] = df["Search_Sets"].apply(classify_group)

# ============================================================
# 5. EXCLUSIVE GROUP COUNTS
# ============================================================

groups = [
    "S1_only",
    "S2_only",
    "S3_only",
    "S1_S2_only",
    "S1_S3_only",
    "S2_S3_only",
    "S1_S2_S3",
    "Unknown_or_Missing"
]

exclusive_summary = pd.DataFrame({
    "Search_Set_Group": groups,
    "Article_Count": [
        (df["Overlap_Group"] == group).sum()
        for group in groups
    ]
})

# ============================================================
# 6. INCLUSIVE INTERSECTION COUNTS
# ============================================================

inclusive_summary = pd.DataFrame({
    "Intersection": [
        "S1 ∩ S2",
        "S1 ∩ S3",
        "S2 ∩ S3",
        "S1 ∩ S2 ∩ S3"
    ],
    "Article_Count": [
        df["Search_Sets"].apply(
            lambda x: "S1" in x and "S2" in x
        ).sum(),

        df["Search_Sets"].apply(
            lambda x: "S1" in x and "S3" in x
        ).sum(),

        df["Search_Sets"].apply(
            lambda x: "S2" in x and "S3" in x
        ).sum(),

        df["Search_Sets"].apply(
            lambda x: set(x) == {"S1", "S2", "S3"}
        ).sum()
    ]
})

# ============================================================
# 7. SELECT ONLY TRIPLE-SEARCH RECORDS
# ============================================================

candidates = df[
    df["Search_Sets"].apply(
        lambda x: set(x) == {"S1", "S2", "S3"}
    )
].copy()

non_candidates = df[
    df["Search_Sets"].apply(
        lambda x: set(x) != {"S1", "S2", "S3"}
    )
].copy()

# ============================================================
# 8. PREPARE AUDIT SUMMARY
# ============================================================

summary = pd.DataFrame({
    "Metric": [
        "Total unique records from Coding 1",
        "Records found in S1 only",
        "Records found in S2 only",
        "Records found in S3 only",
        "Records found in exactly S1 and S2",
        "Records found in exactly S1 and S3",
        "Records found in exactly S2 and S3",
        "Records found in S1, S2 and S3",
        "Records selected for Coding 3",
        "Records not selected for Coding 3",
        "Records with unknown provenance"
    ],
    "Count": [
        len(df),
        (df["Overlap_Group"] == "S1_only").sum(),
        (df["Overlap_Group"] == "S2_only").sum(),
        (df["Overlap_Group"] == "S3_only").sum(),
        (df["Overlap_Group"] == "S1_S2_only").sum(),
        (df["Overlap_Group"] == "S1_S3_only").sum(),
        (df["Overlap_Group"] == "S2_S3_only").sum(),
        len(candidates),
        len(candidates),
        len(non_candidates),
        (df["Overlap_Group"] == "Unknown_or_Missing").sum()
    ]
})

# ============================================================
# 9. EXPORT CSV
# ============================================================

def export_ready(data):

    result = data.copy()

    result["Search_Sets"] = result["Search_Sets"].apply(
        lambda x: ";".join(x)
    )

    return result


all_records_export = export_ready(df)
candidate_export = export_ready(candidates)
non_candidate_export = export_ready(non_candidates)

all_records_export.to_csv(
    OUTPUT_DIR / "Coding2_All_Records.csv",
    index=False,
    encoding="utf-8-sig"
)

candidate_export.to_csv(
    OUTPUT_DIR / "Coding2_Triple_Search_Candidates.csv",
    index=False,
    encoding="utf-8-sig"
)

non_candidate_export.to_csv(
    OUTPUT_DIR / "Coding2_Not_Triple_Search.csv",
    index=False,
    encoding="utf-8-sig"
)

# ============================================================
# 10. EXPORT EXCEL AUDIT
# ============================================================

with pd.ExcelWriter(
    OUTPUT_DIR / "Coding2_Triple_Search_Analysis.xlsx",
    engine="openpyxl"
) as writer:

    summary.to_excel(
        writer,
        sheet_name="Overall_Summary",
        index=False
    )

    exclusive_summary.to_excel(
        writer,
        sheet_name="Exclusive_Groups",
        index=False
    )

    inclusive_summary.to_excel(
        writer,
        sheet_name="Inclusive_Intersections",
        index=False
    )

    candidate_export.to_excel(
        writer,
        sheet_name="Coding3_Candidates",
        index=False
    )

    non_candidate_export.to_excel(
        writer,
        sheet_name="Not_Selected",
        index=False
    )

# ============================================================
# 11. TERMINAL REPORT
# ============================================================

print("\n---------- EXCLUSIVE GROUPS ----------")

for _, row in exclusive_summary.iterrows():
    print(
        f"{row['Search_Set_Group']}: "
        f"{row['Article_Count']}"
    )

print("\n---------- INCLUSIVE INTERSECTIONS ----------")

for _, row in inclusive_summary.iterrows():
    print(
        f"{row['Intersection']}: "
        f"{row['Article_Count']}"
    )

print("\n---------- CODING 3 SELECTION ----------")

print(f"Total unique records: {len(df)}")
print(f"Triple-search candidates: {len(candidates)}")
print(f"Not selected: {len(non_candidates)}")

print("\nOutput folder:")
print(OUTPUT_DIR)

print("\nCODING 2 COMPLETED")
print("====================================")
