"""
Filename: db_analyzer.py
Author: Travisha Mills
Date: 2026-11-22
Project: Foundation Characteristics & Consumer Demand
Description: Performs read-only database quality assessments, including
schema inspection, missing-value analysis, value validation, record integrity,
research design validation, and analytical readiness checks. Generates
quality reports to support dataset verification and reproducibility.
Dependencies:
    - pandas
    - sqlite3
"""

import sqlite3
from pathlib import Path
import pandas as pd
import re
import unicodedata
from difflib import SequenceMatcher
import hashlib
import io
from contextlib import redirect_stdout
from datetime import datetime, timezone

PROJECT_DIR = Path(__file__).resolve().parent

# Approved values for Foundation Dataset variables.
VALID_CATEGORIES = {
    "packaging_material": {"glass", "plastic"},
    "finish_type": {"matte", "natural", "satin", "radiant", "dewy"},
    "coverage_level": {
        "light", "light_to_medium", "medium",
        "medium_to_full", "full"
    },
    "source": {"ulta", "sephora"},
    "verification_status": {
        "pending", "verified", "rejected"
    }
}
BOOLEAN_COLUMNS = {
    "non_comedogenic",
    "skincare_benefits",
    "spf_present",
    "bestseller_list"
}
NUMERIC_RANGES = {
    "size_oz": (0, None, False),
    "shade_count": (0, None, False),
    "undertone_count": (0, 3, True),
    "wear_claim_hours": (0, None, False),
    "price_usd": (0, None, True),
    "review_count": (0, None, True),
    "avg_rating": (0, 5, True)
}

# Normalize product names for comparison without changing stored data.
def normalize_name(value):
    text = unicodedata.normalize("NFKD", str(value)).casefold()

    text = "".join(
        char for char in text
        if not unicodedata.combining(char)
    )

    text = re.sub(r"\bnew\b", " ", text)

    return " ".join(
        re.sub(r"[^a-z0-9]+", " ", text).split()
    )
# Find project databases, excluding backups and test files
def discover_databases():
    databases = sorted(
        path for path in PROJECT_DIR.glob("*.db")
        if not path.name.startswith(
            ("foundation_backup_", "test_", "backup_")
        )
        and not path.name.endswith(("_backup.db", "_test.db"))
    )
    return databases

# Display available databases and let the user select one.
def select_database():
    databases = discover_databases()
    if not databases:
        print("\nNo project databases found.")
        return None
    print("\n" + "=" * 50)
    print("AVAILABLE PROJECT DATABASES")
    print("=" * 50)
    for index, path in enumerate(databases, start=1):
        print(f"{index}. {path.name}")
    print("0. Exit")
    choice = input("\nSelect database: ").strip()
    if choice == "0":
        return None
    if not choice.isdigit():
        print("Invalid selection.")
        return None
    index = int(choice)
    if not 1 <= index <= len(databases):
        print("Invalid selection.")
        return None
    return databases[index - 1]

# Check data types and missing values for any database table.
def audit_table(df, table_name):
    print("\n" + "=" * 50)
    print(f"DATA QUALITY: {table_name.upper()}")
    print("=" * 50)
    print(f"Records: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    # Identify missing values.
    missing = df.isna().sum()
    # Identify blank strings and unknown labels.
    blank = pd.Series(0, index=df.columns, dtype=int)
    unknown = pd.Series(0, index=df.columns, dtype=int)
    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns
    for col in text_columns:
        values = df[col].astype("string").str.strip()
        blank[col] = int(
            values.eq("").fillna(False).sum()
        )
        unknown[col] = int(
            values.str.casefold()
            .isin(["unknown", "n/a", "na", "none", "null"])
            .sum()
        )
    # Calculate missing value percentages.
    if len(df) > 0:
        missing_pct = (missing / len(df) * 100).round(1)
    else:
        missing_pct = pd.Series(0.0, index=df.columns)
    report = pd.DataFrame({
        "NULL": missing,
        "Blank": blank,
        "Unknown": unknown,
        "Missing %": missing_pct
    })
    # Summary first output.
    affected = report[
        (report["NULL"] > 0)
        | (report["Blank"] > 0)
        | (report["Unknown"] > 0)
    ]
    print("\nMissing Data Summary")
    if affected.empty:
        print("No missing or unknown values detected.")
    else:
        print(affected.to_string())
    print("\nData Types:")
    print(df.dtypes.to_string())
    return report

# Identify invalid categories, boolean values, and numeric ranges.
def validate_values(df):
    issues = []
    # Validate categorical values.
    for column, allowed in VALID_CATEGORIES.items():
        if column not in df.columns:
            continue
        invalid = df[
            df[column].notna()
            & ~df[column].isin(allowed)
        ]
        for index in invalid.index:
            issues.append({
                "column": column,
                "row": index,
                "value": df.at[index, column],
                "issue": "Invalid category"
            })
    # Validate boolean fields.
    for column in BOOLEAN_COLUMNS:
        if column not in df.columns:
            continue
        invalid = df[
            df[column].notna()
            & ~df[column].isin([0, 1])
        ]
        for index in invalid.index:
            issues.append({
                "column": column,
                "row": index,
                "value": df.at[index, column],
                "issue": "Invalid boolean"
            })
    # Validate numeric ranges.
    for column, (minimum, maximum, allow_minimum) in NUMERIC_RANGES.items():
        if column not in df.columns:
            continue
        values = pd.to_numeric(df[column], errors="coerce")
        invalid = df[column].notna() & values.isna()
        if allow_minimum:
            invalid |= values.lt(minimum)
        else:
            invalid |= values.le(minimum)
        if maximum is not None:
            invalid |= values.gt(maximum)
        for index in df.index[invalid]:
            issues.append({
                "column": column,
                "row": index,
                "value": df.at[index, column],
                "issue": "Invalid numeric value"
            })
    print("\nVALUE VALIDATION")
    if not issues:
        print("No invalid values detected.")
        return pd.DataFrame(
            columns=["column", "row", "value", "issue"]
        )
    report = pd.DataFrame(issues)
    print(report.to_string(index=False))
    return report

# Check identifiers, product identities, and repeated retailer records.
def audit_record_integrity(df, table_name):
    print("\n" + "=" * 50)
    print(f"RECORD INTEGRITY: {table_name.upper()}")
    print("=" * 50)

    # Check identifier uniqueness.
    for column in ("product_id", "observation_id"):
        if column not in df.columns:
            continue
        # product_id may repeat when products have multiple observations.
        if column == "product_id" and table_name != "products":
            continue
        duplicates = df[column].duplicated().sum()
        print(f"Repeated {column}: {duplicates}")

    # Check repeated product-retailer pairs.
    if {"product_id", "source"}.issubset(df.columns):
        groups = (
            df.groupby(["product_id", "source"])
            .agg(
                observation_count=("product_id", "size")
            )
            .reset_index()
        )
        repeated = groups[
            groups["observation_count"] > 1
        ]
        print(f"Unique product-retailer pairs: {len(groups)}")
        print(f"Repeated pairs: {len(repeated)}")
        if not repeated.empty:
            print("\nRepeated pairs:")
            print(repeated.to_string(index=False))
            if table_name == "selected_observations":
                print("FAIL: Selected sample contains repeated analytical units.")
            else:
                print("REVIEW: Repeated historical observations detected.")

        # Check conflicting bestseller classifications.
        if "bestseller_list" in df.columns:
            conflicts = (
                df.groupby(["product_id", "source"])
                ["bestseller_list"]
                .nunique()
            )
            conflicts = conflicts[conflicts > 1]
            print(f"\nConflicting bestseller classifications: {len(conflicts)}")
            if not conflicts.empty:
                print(conflicts.to_string())

    # Identify possible duplicate product identities.
    if {"product_id", "brand", "product_name"}.issubset(df.columns):
        products = df[
            ["product_id", "brand", "product_name", "size_oz"]
        ].drop_duplicates(subset=["product_id"])
        records = products.to_dict("records")
        possible_duplicates = []
        for i, first in enumerate(records):
            for second in records[i + 1:]:
                if normalize_name(first["brand"]) != normalize_name(
                    second["brand"]
                ):
                    continue
                if pd.notna(first["size_oz"]) and pd.notna(
                    second["size_oz"]
                ):
                    if abs(
                        float(first["size_oz"])
                        - float(second["size_oz"])
                    ) > 0.02:
                        continue
                similarity = SequenceMatcher(
                    None,
                    normalize_name(first["product_name"]),
                    normalize_name(second["product_name"])
                ).ratio()
                if similarity >= 0.85:
                    possible_duplicates.append({
                        "product_id_1": first["product_id"],
                        "product_id_2": second["product_id"],
                        "similarity": round(similarity, 2)
                    })
        print(f"\nPossible duplicate product identities: {len(possible_duplicates)}")
        if possible_duplicates:
            print(pd.DataFrame(possible_duplicates).to_string(index=False))
    print("\nRecord integrity check complete. No records changed.")

# Evaluate retailer inventory and sampling requirements.
def audit_research_design(df, table_name):
    required = {"product_id", "source", "bestseller_list"}
    if not required.issubset(df.columns):
        print("\nRESEARCH DESIGN: N/A for this table.")
        return
    print("\n" + "=" * 50)
    print("RESEARCH DESIGN VALIDATION")
    print("=" * 50)
    # One analytical candidate per product retailer pair.
    candidates = df.copy()
    if table_name == "product_observations":
        candidates["_date"] = pd.to_datetime(
            candidates["collection_date"],
            format="mixed",
            errors="coerce"
        )
        candidates = (
            candidates.sort_values(
                ["_date", "observation_id"]
            )
            .drop_duplicates(
                ["product_id", "source"],
                keep="last"
            )
        )
    candidates = candidates[
        candidates["source"].isin(["ulta", "sephora"])
    ]
    counts = pd.crosstab(
        candidates["source"],
        candidates["bestseller_list"]
    ).reindex(
        index=["ulta", "sephora"],
        columns=[0, 1],
        fill_value=0
    )
    counts.columns = ["Unlisted", "Listed"]
    counts["Total"] = counts.sum(axis=1)
    print("\nRetailer distribution:")
    print(counts.to_string())
    print(f"\nUnique product retailer pairs: {len(candidates)}")
    if table_name == "product_observations":
        sufficient = (
            (counts["Unlisted"] >= 25)
            & (counts["Listed"] >= 25)
        ).all()
        print(
            "Candidate availability:",
            "PASS" if sufficient else "FAIL"
        )
        print("Sampling seed: N/A — source inventory")
    elif table_name == "selected_observations":
        expected = (
            (counts["Unlisted"] == 25)
            & (counts["Listed"] == 25)
        ).all()
        unique = not candidates.duplicated(
            ["product_id", "source"]
        ).any()
        correct_size = len(candidates) == 100
        correct_seed = (
            "sampling_seed" in candidates.columns
            and candidates["sampling_seed"].eq(6022026).all()
        )
        print(f"\nSample size: {'PASS' if correct_size else 'FAIL'}")
        print(f"Unique analytical units: {'PASS' if unique else 'FAIL'}")
        print(f"25/25 retailer distribution: {'PASS' if expected else 'FAIL'}")
        print(f"Random seed: {'PASS' if correct_seed else 'FAIL'}")

        if "verification_status" in candidates.columns:
            print("\nVerification status:")
            print(
                candidates["verification_status"]
                .value_counts(dropna=False)
                .to_string()
            )
    print("\nResearch design check complete.")

# Determine whether selected data is ready for EDA.
def audit_analytical_readiness(df, table_name):
    print("\n" + "=" * 50)
    print("ANALYTICAL READINESS")
    print("=" * 50)

    # Source inventory and correction history are not final datasets.
    if table_name != "selected_observations":
        print("N/A — Not an analytical dataset.")
        return
    checks = {}
    # Fields required for our research.
    required_fields = [
        "product_id",
        "product_name",
        "brand",
        "source",
        "bestseller_list",
        "price_usd",
        "review_count",
        "avg_rating",
        "shade_count"
    ]

    # Check that required columns exist and contain values.
    for field in required_fields:
        if field not in df.columns:
            checks[f"{field} complete"] = False
            continue
        values = df[field]
        complete = values.notna().all()
        if pd.api.types.is_string_dtype(values):
            complete = complete and values.astype(
                "string"
            ).str.strip().ne("").fillna(False).all()
        checks[f"{field} complete"] = bool(complete)

    # Each selected product-retailer pair must be unique.
    if {"product_id", "source"}.issubset(df.columns):
        checks["Unique analytical units"] = (
            not df.duplicated(["product_id", "source"]).any()
        )
    else:
        checks["Unique analytical units"] = False

    # Verify the approved sampling design.
    checks["Sample size: 100"] = len(df) == 100
    if {"source", "bestseller_list"}.issubset(df.columns):
        groups = df.groupby(
            ["source", "bestseller_list"]
        ).size()
        checks["Balanced sampling"] = all(
            groups.get((retailer, label), 0) == 25
            for retailer in ("ulta", "sephora")
            for label in (0, 1)
        ) and len(df) == 100
    else:
        checks["Balanced sampling"] = False

    # Check verification status.
    if "verification_status" in df.columns:
        status = df["verification_status"]
        print("\nVerification status:")
        print(status.value_counts(dropna=False).to_string())
        checks["All records verified"] = (
            status.eq("verified").all() and len(df) > 0
        )
    else:
        checks["All records verified"] = False

    # Display individual results.
    print("\nReadiness checks:")
    for name, passed in checks.items():
        result = "PASS" if passed else "REVIEW"
        print(f"{result} — {name}")

    # Final assessment.
    print("\n" + "-" * 50)
    if all(checks.values()):
        print("STATUS: PRELIMINARY READY")
        print("Required fields, sampling, and verification status passed.")
        print("Other quality checks must also pass before final approval.")
    else:
        print("STATUS: NOT READY FOR FINAL EDA")
        print("Resolve or document outstanding requirements.")
    print("\nNo database changes were made.")

# Read the database structure without making changes.
def inspect_database(db_path):
    print("\n" + "=" * 50)
    print(f"DATABASE STRUCTURE: {db_path.name}")
    print("=" * 50)
    # Read-only connection prevents accidental modifications.
    with sqlite3.connect(
        db_path.resolve().as_uri() + "?mode=ro",
        uri=True
    ) as conn:
        tables = pd.read_sql_query("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """, conn)
        if tables.empty:
            print("No user-defined tables found.")
            return
        for table_name in tables["name"]:
            print(f"\nTABLE: {table_name}")
            columns = pd.read_sql_query(
                f'PRAGMA table_info("{table_name}")',
                conn
            )
            print(
                columns[
                    ["name", "type", "notnull", "pk"]
                ].to_string(index=False)
            )
            count = conn.execute(
                f'SELECT COUNT(*) FROM "{table_name}"'
            ).fetchone()[0]
            print(f"Total records: {count}")
    print("\nStructure inspection complete.")
    print("No database changes were made.")

# Load all project tables from the selected database.
def load_tables(db_path):
    tables = {}
    with sqlite3.connect(
        db_path.resolve().as_uri() + "?mode=ro",
        uri=True
    ) as conn:
        names = [
            row[0]
            for row in conn.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                  AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """)
        ]
        for name in names:
            safe_name = name.replace('"', '""')
            tables[name] = pd.read_sql_query(
                f'SELECT * FROM "{safe_name}"',
                conn
            )
    return tables

# Export the existing read-only quality checks to a text report.
def export_quality_report(db_path, tables):
    report_dir = PROJECT_DIR / "reports"
    report_dir.mkdir(exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    report_path = report_dir / (
        f"{db_path.stem}_quality_{timestamp}.txt"
    )

    # Identify the exact database file used for this report.
    digest = hashlib.sha256()
    with db_path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    output = io.StringIO()

    # Capture output from the validation functions already implemented.
    with redirect_stdout(output):
        print("=" * 60)
        print("FOUNDATION DATASET — QUALITY REPORT")
        print("=" * 60)
        print(f"Database: {db_path.name}")
        print(f"Audit date (UTC): {datetime.now(timezone.utc).isoformat()}")
        print(f"Database SHA-256: {digest.hexdigest()}")
        print("Access: Read-only")
        print("\nTABLE SUMMARY")
        for name, df in tables.items():
            print(f"{name}: {len(df)} records, {len(df.columns)} columns")

        # Category 1: Database structure
        inspect_database(db_path)
        for name, df in tables.items():
            print("\n" + "=" * 60)
            print(f"QUALITY CHECKS — {name.upper()}")
            print("=" * 60)

            # Category 2: Data quality
            audit_table(df, name)
            validate_values(df)

            # Categories 3 and 4 apply to research records.
            if name in (
                "products",
                "product_observations",
                "selected_observations"
            ):
                audit_record_integrity(df, name)
                audit_research_design(df, name)

            # Category 5: Analytical readiness
            if name == "selected_observations":
                audit_analytical_readiness(df, name)
        print("\n" + "=" * 60)
        print("END OF QUALITY REPORT")
        print("=" * 60)
        print("Automated checks do not independently verify retailer data.")

    # Save the completed report.
    report_path.write_text(
        output.getvalue(),
        encoding="utf-8"
    )
    print(f"\nQuality report saved: {report_path}")
    print("No database changes were made.")

# Display records from a selected database table.
def view_dataset_records(db_path, tables):
    print("\n" + "=" * 50)
    print(f"VIEW DATASET RECORDS: {db_path.name}")
    print("=" * 50)
    table_names = list(tables.keys())
    for index, name in enumerate(table_names, start=1):
        print(f"{index}. {name}")
    print("0. Return to menu")
    choice = input("\nSelect table: ").strip()
    if choice == "0":
        return
    if not choice.isdigit() or not 1 <= int(choice) <= len(table_names):
        print("Invalid selection.")
        return
    table_name = table_names[int(choice) - 1]
    df = tables[table_name]
    print("\n" + "=" * 60)
    print(f"TABLE: {table_name.upper()}")
    print("=" * 60)
    if df.empty:
        print("No records found.")
        return
    # Display all rows and columns without truncation.
    with pd.option_context(
        "display.max_rows", None,
        "display.max_columns", None,
        "display.width", 250,
        "display.max_colwidth", 50
    ):
        print(df.to_string(index=False))
    print(f"\nTotal records: {len(df)}")
    print(f"Total columns: {len(df.columns)}")
    print("Read-only view — no changes made.")

# Project database analyzer.
def main():
    while True:
        db_path = select_database()
        if db_path is None:
            print("Exiting database analyzer.")
            break
        tables = load_tables(db_path)
        while True:
            print("\n" + "=" * 50)
            print(f"ANALYZING: {db_path.name}")
            print("=" * 50)
            print("1. Run complete quality audit")
            print("2. Database structure")
            print("3. Data quality")
            print("4. Record integrity")
            print("5. Research design")
            print("6. Analytical readiness")
            print("7. Export quality report")
            print("8. View Dataset Records")
            print("9. Change database")
            print("0. Exit")
            choice = input(
                "\nChoose an option: "
            ).strip()
            if choice == "1":
                inspect_database(db_path)
                for name, df in tables.items():
                    audit_table(df, name)
                    validate_values(df)
                    audit_record_integrity(df, name)
                    audit_research_design(df, name)
            elif choice == "2":
                inspect_database(db_path)
            elif choice == "3":
                for name, df in tables.items():
                    audit_table(df, name)
                    validate_values(df)
            elif choice == "4":
                for name, df in tables.items():
                    audit_record_integrity(df, name)
            elif choice == "5":
                for name, df in tables.items():
                    audit_research_design(df, name)
            elif choice == "6":
                for name, df in tables.items():
                    if name == "selected_observations":
                        audit_analytical_readiness(df, name)
                if "selected_observations" not in tables:
                    print("\nAnalytical readiness: N/A for this database.")
            elif choice == "7":
                export_quality_report(db_path, tables)
            elif choice == "8":
                view_dataset_records(db_path, tables)
            elif choice == "9":
                break
            elif choice == "0":
                print("Exiting database analyzer.")
                return
            else:
                print("Invalid option.")

if __name__ == "__main__":
    main()