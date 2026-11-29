
# ================================================================
# CODING 1
# SCOPUS DATA PREPARATION, MERGING, DEDUPLICATION & PRISMA AUDIT
# PHA/PHB MICROORGANISM SYSTEMATIC REVIEW
# ================================================================

from pathlib import Path
import pandas as pd
import re
import sys

# ================================================================
# 1. PATH CONFIGURATION
# ================================================================

BASE_DIR = Path(
    r"E:\Document 2025\Yuan Ze University Taiwan S2\Prepare publication"
    r"\6th review paper\New revision\Review methodology"
)

INPUT_FILES = {
    "S1": BASE_DIR / "Scopus_S1.csv",
    "S2": BASE_DIR / "Scopus_S2.csv",
    "S3": BASE_DIR / "Scopus_S3.csv"
}

OUTPUT_DIR = BASE_DIR / "PHA_Literature_Review_Output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ================================================================
# 2. OUTPUT FILES
# ================================================================

OUTPUT_EXCEL = OUTPUT_DIR / "Coding1_Results.xlsx"
OUTPUT_MASTER = OUTPUT_DIR / "Coding1_Master_Database.csv"
OUTPUT_DUPLICATES = OUTPUT_DIR / "Coding1_Duplicate_Log.csv"

# ================================================================
# 3. HELPER FUNCTIONS
# ================================================================

def clean(value):
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def normalize_doi(value):
    value = clean(value).lower()

    value = re.sub(
        r"^https?://(dx\.)?doi\.org/",
        "",
        value
    )

    value = re.sub(r"^doi:\s*", "", value)

    return value.strip().rstrip(".,; ")


def normalize_eid(value):
    return clean(value).lower()


def normalize_title(value):
    value = clean(value).lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def detect_column(df, possible_names):

    columns = {
        str(c).strip().lower(): c
        for c in df.columns
    }

    for name in possible_names:

        if name.lower() in columns:
            return columns[name.lower()]

    for name in possible_names:

        for normalized, original in columns.items():

            if name.lower() in normalized:
                return original

    return None


def read_csv_file(path):

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {path}"
        )

    for encoding in [
        "utf-8-sig",
        "utf-8",
        "cp1252",
        "latin1"
    ]:

        try:

            df = pd.read_csv(
                path,
                encoding=encoding,
                dtype=str,
                keep_default_na=False,
                sep=None,
                engine="python",
                on_bad_lines="warn"
            )

            if len(df.columns) > 1:
                return df

        except Exception:
            continue

    raise ValueError(
        f"Cannot read CSV file: {path.name}"
    )


def best_value(series):

    values = [
        clean(x)
        for x in series
        if clean(x)
    ]

    if not values:
        return ""

    return max(values, key=len)


# ================================================================
# 4. IMPORT SCOPUS DATA
# ================================================================

def import_scopus():

    all_data = []
    audit = []

    for source, file_path in INPUT_FILES.items():

        print(f"Importing {source}...")

        df = read_csv_file(file_path)

        df.columns = [
            clean(c).replace("\ufeff", "")
            for c in df.columns
        ]

        doi_col = detect_column(df, ["DOI"])
        eid_col = detect_column(df, ["EID"])
        title_col = detect_column(df, ["Title"])
        year_col = detect_column(df, ["Year"])
        abstract_col = detect_column(df, ["Abstract"])

        author_kw_col = detect_column(
            df,
            ["Author Keywords", "Authors Keywords"]
        )

        index_kw_col = detect_column(
            df,
            ["Index Keywords"]
        )

        doc_type_col = detect_column(
            df,
            ["Document Type", "DOCTYPE"]
        )

        if title_col is None:

            raise ValueError(
                f"Title column not detected in {file_path.name}"
            )

        # Preserve original Scopus data
        df["Source_Set"] = source
        df["Source_File"] = file_path.name

        # Standardized metadata
        df["DOI_Standard"] = (
            df[doi_col].apply(normalize_doi)
            if doi_col else ""
        )

        df["EID_Standard"] = (
            df[eid_col].apply(normalize_eid)
            if eid_col else ""
        )

        df["Title_Standard"] = (
            df[title_col].apply(clean)
        )

        df["Title_Normalized"] = (
            df["Title_Standard"].apply(normalize_title)
        )

        df["Year_Standard"] = (
            df[year_col].apply(clean)
            if year_col else ""
        )

        df["Abstract_Standard"] = (
            df[abstract_col].apply(clean)
            if abstract_col else ""
        )

        df["Author_Keywords_Standard"] = (
            df[author_kw_col].apply(clean)
            if author_kw_col else ""
        )

        df["Index_Keywords_Standard"] = (
            df[index_kw_col].apply(clean)
            if index_kw_col else ""
        )

        df["Document_Type_Standard"] = (
            df[doc_type_col].apply(clean)
            if doc_type_col else ""
        )

        audit.append({

            "Search_Set": source,

            "Input_File": file_path.name,

            "Records_Imported": len(df),

            "DOI_Detected": doi_col is not None,

            "EID_Detected": eid_col is not None,

            "Abstract_Detected": abstract_col is not None,

            "Author_Keywords_Detected": (
                author_kw_col is not None
            )

        })

        all_data.append(df)

    combined = pd.concat(
        all_data,
        ignore_index=True,
        sort=False
    )

    return combined, pd.DataFrame(audit)


# ================================================================
# 5. CREATE DEDUPLICATION KEY
# ================================================================

def create_record_key(row):

    if row["DOI_Standard"]:

        return "DOI:" + row["DOI_Standard"]

    if row["EID_Standard"]:

        return "EID:" + row["EID_Standard"]

    if row["Title_Normalized"]:

        return "TITLE:" + row["Title_Normalized"]

    return "UNMATCHED:" + str(row.name)


# ================================================================
# 6. MERGE DUPLICATES
# ================================================================

def deduplicate_data(df):

    df = df.copy()

    df["Record_Key"] = df.apply(
        create_record_key,
        axis=1
    )

    # Completeness score determines preferred metadata row
    df["Metadata_Score"] = (

        df["Title_Standard"].str.len().gt(0).astype(int) * 2

        + df["Abstract_Standard"].str.len().gt(0).astype(int) * 5

        + df["Author_Keywords_Standard"].str.len().gt(0).astype(int) * 2

        + df["Index_Keywords_Standard"].str.len().gt(0).astype(int)

        + df["DOI_Standard"].str.len().gt(0).astype(int)

        + df["EID_Standard"].str.len().gt(0).astype(int)

    )

    df = df.sort_values(
        "Metadata_Score",
        ascending=False,
        kind="stable"
    )

    master_records = []
    duplicate_records = []

    for record_key, group in df.groupby(
        "Record_Key",
        sort=False
    ):

        base = group.iloc[0].copy()

        # Merge all available metadata
        for column in df.columns:

            if column in [
                "Source_Set",
                "Source_File",
                "Record_Key",
                "Metadata_Score"
            ]:
                continue

            base[column] = best_value(
                group[column]
            )

        sources = sorted(
            set(group["Source_Set"])
        )

        base["Search_Set_Provenance"] = "; ".join(
            sources
        )

        base["Search_Set_Count"] = len(sources)

        base["Duplicate_Rows_Merged"] = len(group) - 1

        base["Record_Key"] = record_key

        master_records.append(base)

        if len(group) > 1:

            duplicate_records.append({

                "Record_Key": record_key,

                "Title": base["Title_Standard"],

                "DOI": base["DOI_Standard"],

                "EID": base["EID_Standard"],

                "Rows_Merged": len(group),

                "Search_Set_Provenance": "; ".join(sources)

            })

    master = pd.DataFrame(
        master_records
    ).reset_index(drop=True)

    duplicates = pd.DataFrame(
        duplicate_records
    )

    # Combined text for Coding 2
    master["Screening_Text"] = (

        master["Title_Standard"].fillna("").astype(str)
        + ". "
        + master["Abstract_Standard"].fillna("").astype(str)
        + ". "
        + master["Author_Keywords_Standard"].fillna("").astype(str)
        + ". "
        + master["Index_Keywords_Standard"].fillna("").astype(str)

    )

    master.drop(
        columns=["Metadata_Score"],
        errors="ignore",
        inplace=True
    )

    return master, duplicates


# ================================================================
# 7. PRISMA AUDIT
# ================================================================

def generate_prisma_audit(
    raw_data,
    master,
    duplicates
):

    total_identified = len(raw_data)

    total_after_dedup = len(master)

    duplicate_removed = (
        total_identified - total_after_dedup
    )

    audit = [

        {
            "PRISMA_Stage": "Identification",
            "Metric": "Records identified",
            "Count": total_identified
        },

        {
            "PRISMA_Stage": "Deduplication",
            "Metric": "Duplicate records removed",
            "Count": duplicate_removed
        },

        {
            "PRISMA_Stage": "Deduplication",
            "Metric": "Records after deduplication",
            "Count": total_after_dedup
        },

        {
            "PRISMA_Stage": "Metadata",
            "Metric": "Records with DOI",
            "Count": master["DOI_Standard"].ne("").sum()
        },

        {
            "PRISMA_Stage": "Metadata",
            "Metric": "Records with EID",
            "Count": master["EID_Standard"].ne("").sum()
        },

        {
            "PRISMA_Stage": "Metadata",
            "Metric": "Records with abstract",
            "Count": master["Abstract_Standard"].ne("").sum()
        },

        {
            "PRISMA_Stage": "Metadata",
            "Metric": "Records with author keywords",
            "Count": master["Author_Keywords_Standard"].ne("").sum()
        },

        {
            "PRISMA_Stage": "Metadata",
            "Metric": "Records with index keywords",
            "Count": master["Index_Keywords_Standard"].ne("").sum()
        }

    ]

    return pd.DataFrame(audit)


# ================================================================
# 8. ADDITIONAL AUDIT TABLES
# ================================================================

def generate_additional_audits(master):

    # Publication year distribution
    year_table = (
        master["Year_Standard"]
        .replace("", "(blank)")
        .value_counts()
        .rename_axis("Publication_Year")
        .reset_index(name="Records")
    )

    # Document type distribution
    document_table = (
        master["Document_Type_Standard"]
        .replace("", "(blank)")
        .value_counts()
        .rename_axis("Document_Type")
        .reset_index(name="Records")
    )

    # Search-set overlap distribution
    overlap_table = (
        master["Search_Set_Count"]
        .value_counts()
        .sort_index()
        .rename_axis("Number_of_Search_Sets")
        .reset_index(name="Records")
    )

    return year_table, document_table, overlap_table


# ================================================================
# 9. EXPORT RESULTS
# ================================================================

def export_results(
    master,
    duplicates,
    prisma,
    source_audit
):

    year_table, document_table, overlap_table = (
        generate_additional_audits(master)
    )

    # CSV files
    master.to_csv(
        OUTPUT_MASTER,
        index=False,
        encoding="utf-8-sig"
    )

    duplicates.to_csv(
        OUTPUT_DUPLICATES,
        index=False,
        encoding="utf-8-sig"
    )

    # Excel workbook
    with pd.ExcelWriter(
        OUTPUT_EXCEL,
        engine="openpyxl"
    ) as writer:

        prisma.to_excel(
            writer,
            sheet_name="PRISMA_Audit",
            index=False
        )

        source_audit.to_excel(
            writer,
            sheet_name="Source_File_Audit",
            index=False
        )

        year_table.to_excel(
            writer,
            sheet_name="Publication_Years",
            index=False
        )

        document_table.to_excel(
            writer,
            sheet_name="Document_Types",
            index=False
        )

        overlap_table.to_excel(
            writer,
            sheet_name="Search_Set_Overlap",
            index=False
        )

        duplicates.to_excel(
            writer,
            sheet_name="Duplicate_Log",
            index=False
        )

        master.to_excel(
            writer,
            sheet_name="Master_Database",
            index=False
        )

        # Excel usability
        for ws in writer.book.worksheets:

            ws.freeze_panes = "A2"

            ws.auto_filter.ref = ws.dimensions

            for column_cells in ws.columns:

                max_length = 0

                column_letter = (
                    column_cells[0].column_letter
                )

                for cell in column_cells[:2000]:

                    value = str(cell.value or "")

                    max_length = max(
                        max_length,
                        len(value)
                    )

                ws.column_dimensions[
                    column_letter
                ].width = min(
                    max(max_length + 2, 12),
                    55
                )


# ================================================================
# 10. MAIN PIPELINE
# ================================================================

def main():

    print("\n" + "=" * 65)

    print("CODING 1: SCOPUS DATA PREPARATION")

    print("=" * 65)

    # Step 1
    raw_data, source_audit = import_scopus()

    print(
        f"\nTotal imported records: {len(raw_data):,}"
    )

    # Step 2
    master, duplicates = deduplicate_data(
        raw_data
    )

    print(
        f"Records after deduplication: {len(master):,}"
    )

    print(
        f"Duplicate records removed: "
        f"{len(raw_data) - len(master):,}"
    )

    # Step 3
    prisma = generate_prisma_audit(
        raw_data,
        master,
        duplicates
    )

    # Step 4
    export_results(
        master,
        duplicates,
        prisma,
        source_audit
    )

    print("\n" + "=" * 65)

    print("CODING 1 COMPLETED SUCCESSFULLY")

    print("=" * 65)

    print("\nOUTPUT FILES:")

    print(OUTPUT_EXCEL)

    print(OUTPUT_MASTER)

    print(OUTPUT_DUPLICATES)

    print("\nIMPORTANT NOTES:")

    print(
        "1. No relevance screening was performed."
    )

    print(
        "2. No article was excluded based on search-set overlap."
    )

    print(
        "3. All unique records are retained for Coding 2."
    )

    print(
        "4. Search_Set_Provenance preserves S1, S2, and S3 origins."
    )


# ================================================================
# 11. RUN
# ================================================================

if __name__ == "__main__":

    try:

        main()

    except Exception as error:

        print("\nPIPELINE ERROR:")

        print(error)

        sys.exit(1)
