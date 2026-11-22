"""
Filename: db_cleaner.py
Author: Travisha Mills
Date: 2026-11-22
Project: Foundation Characteristics & Consumer Demand
Description: Cleans and prepares foundation datasets by correcting inaccurate
product characteristics, completing missing information, and standardizing
values. Supports both the collected inventory and selected analytical dataset
while documenting corrections, evidence, and change history.
Dependencies:
    - pandas
    - sqlite3
"""

import sqlite3
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
DB_PATH = PROJECT_DIR / "foundation.db"

# Allow users to cancel an operation or exit the program.
def get_cleanup_input(prompt):
    value = input(prompt).strip()
    if value.lower() == "q":
        print("Exiting database cleanup.")
        raise SystemExit(0)
    if value == "0":
        print("Operation cancelled. Returning to menu.")
        return None
    return value

# Record a verified correction in the same transaction.
def save_correction_log(conn, table, record_id, field,
                        old_value, new_value, reason, evidence_url):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS correction_log (
            correction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            correction_date TEXT NOT NULL DEFAULT (datetime('now')),
            table_name TEXT NOT NULL,
            record_id INTEGER NOT NULL,
            field_name TEXT NOT NULL,
            old_value TEXT,
            new_value TEXT,
            reason TEXT NOT NULL,
            evidence_url TEXT NOT NULL
        )
    """)
    conn.execute("""
        INSERT INTO correction_log (
            table_name, record_id, field_name,
            old_value, new_value, reason, evidence_url
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        table,
        record_id,
        field,
        None if old_value is None else str(old_value),
        None if new_value is None else str(new_value),
        reason,
        evidence_url
    ))

# Correct verified product characteristics without deleting records.
def edit_product_characteristics(db_path, product_id=None):
    if db_path.name == "foundation.db":
        table = "products"
    elif db_path.name == "sampling.db":
        table = "selected_observations"
    else:
        print("Unsupported database.")
        return
    fields = {
        "1": ("size_oz", "float"),
        "2": ("packaging_material", "choice"),
        "3": ("shade_count", "integer"),
        "4": ("undertone_count", "integer"),
        "5": ("finish_type", "choice"),
        "6": ("coverage_level", "choice"),
        "7": ("non_comedogenic", "boolean"),
        "8": ("skincare_benefits", "boolean"),
        "9": ("spf_present", "boolean"),
        "10": ("wear_claim_hours", "integer")
    }
    choices = {
        "packaging_material": {"glass", "plastic"},
        "finish_type": {
            "matte", "natural", "satin", "radiant", "dewy"
        },
        "coverage_level": {
            "light", "light_to_medium", "medium",
            "medium_to_full", "full"
        }
    }
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        # Display products to identify the record.
        products = pd.read_sql_query(f"""
            SELECT DISTINCT product_id, brand, product_name, size_oz
            FROM {table}
            ORDER BY product_id
        """, conn)
        if products.empty:
            print("No products found.")
            return
        if product_id is None:
            print("\nSaved Products")
            print(products.to_string(index=False))
            print("\nEnter 0 to return to menu or q to exit.")
            value = get_cleanup_input("\nProduct ID to edit: ")
            if value is None:
                return
            try:
                product_id = int(value)
            except ValueError:
                print("Invalid product ID.")
                return
        else:
            print(f"\nSelected Product ID: {product_id}")
        matching_records = conn.execute(
            f"SELECT * FROM {table} WHERE product_id = ?",
            (product_id,)
        ).fetchall()
        if not matching_records:
            print("Product ID not found.")
            return
        product = matching_records[0]
        print(f"\nMatching product records: {len(matching_records)}")
        if table == "selected_observations":
            print("All matching retailer rows will be updated.")
        if product is None:
            print("Product ID not found.")
            return
        print(f"\nEditing Product ID: {product_id}")
        print(f"Brand: {product['brand']}")
        print(f"Product: {product['product_name']}")
        # Display current product characteristics.
        print("\nCurrent Product Characteristics")
        for number, (field, data_type) in fields.items():
            current = product[field]
            display = "Unknown" if current is None else current
            print(f"{number}. {field}: {display}")
        print("0. Return to menu")
        print("q. Exit program")
        selection = get_cleanup_input(
            "\nChoose a characteristic to edit: "
        )
        if selection is None:
            return
        if selection not in fields:
            print("Invalid characteristic selection.")
            return
        field, data_type = fields[selection]
        old_values = [record[field] for record in matching_records]
        old_value = old_values[0]
        distinct_values = {
            (type(value).__name__, value)
            for value in old_values
        }
        if len(distinct_values) > 1:
            print("\nWARNING: This product has different existing values.")
            print(f"Field: {field}")
            print(f"Values: {old_values}")
            print("The verified correction will replace all matching values.")
        # Display controlled categorical options.
        if field in choices:
            print("\nAllowed values:")
            print(", ".join(sorted(choices[field])))
        elif data_type == "boolean":
            print("\nAllowed values: yes, no, 1, 0")
        print("\nEnter NULL if the value is unknown.")
        print("Enter 'back' to cancel or q to exit.")
        entered = input(
            f"\nNew value for {field}: "
        ).strip()
        if entered.lower() == "q":
            raise SystemExit(0)
        if entered.lower() == "back":
            print("Edit cancelled.")
            return
        # Validate the corrected value.
        try:
            if entered.lower() in ("null", "unknown"):
                new_value = None
            elif data_type == "boolean":
                values = {
                    "yes": 1,
                    "y": 1,
                    "1": 1,
                    "no": 0,
                    "n": 0,
                    "0": 0
                }
                if entered.lower() not in values:
                    raise ValueError("Enter yes, no, 1, or 0.")
                new_value = values[entered.lower()]
            elif data_type == "choice":
                new_value = entered.lower()
                if new_value not in choices[field]:
                    raise ValueError("Invalid category.")
            elif data_type == "integer":
                new_value = int(entered)
                if new_value < 0:
                    raise ValueError("Value cannot be negative.")
                if field == "undertone_count" and new_value > 3:
                    raise ValueError(
                        "Undertone count must be between 0 and 3."
                    )
                if field == "shade_count" and new_value == 0:
                    raise ValueError(
                        "Shade count must be positive."
                    )
                if field == "wear_claim_hours" and new_value == 0:
                    raise ValueError(
                        "Wear duration must be positive."
                    )
            elif data_type == "float":
                new_value = float(entered)

                if not 0 < new_value < float("inf"):
                    raise ValueError(
                        "Size must be a positive finite number."
                    )
        except ValueError as error:
            print(f"Invalid value: {error}")
            print("No changes made.")
            return
        # Require documentation before saving a correction.
        if all(
            (pd.isna(value) and new_value is None)
            or (
                pd.notna(value)
                and new_value is not None
                and value == new_value
            )
            for value in old_values
        ):
            print("No change detected.")
            return
        reason = input(
            "\nReason for correction (back=cancel, q=exit): "
        ).strip()
        if reason.lower() == "q":
            raise SystemExit(0)
        if reason.lower() == "back":
            print("Edit cancelled.")
            return
        if not reason:
            print("A correction reason is required.")
            return
        evidence_url = input(
            "Verification source URL (back=cancel, q=exit): "
        ).strip()
        if evidence_url.lower() == "q":
            raise SystemExit(0)
        if evidence_url.lower() == "back":
            print("Edit cancelled.")
            return
        if not evidence_url.startswith(("https://", "http://")):
            print("Enter a valid retailer evidence URL.")
            return
        # Show the proposed correction.
        print("\nConfirm Product Correction")
        print(f"Product ID: {product_id}")
        print(f"Characteristic: {field}")
        print(f"Previous value: {old_value}")
        print(f"New value: {new_value}")
        confirmation = get_cleanup_input(
            "\nSave this correction? (y/n, 0=menu, q=exit): "
        )
        if confirmation is None or confirmation.lower() != "y":
            print("Edit cancelled. No changes made.")
            return
        
        # Save the verified correction and its history together.
        try:
            conn.execute("BEGIN")
            # Update every matching row for this product.
            cursor = conn.execute(
                f'UPDATE {table} SET "{field}" = ? '
                'WHERE product_id = ?',
                (new_value, product_id)
            )
            # Preserve each original value in the correction history.
            for record in matching_records:
                previous_value = record[field]

                unchanged = (
                    (pd.isna(previous_value) and new_value is None)
                    or (
                        pd.notna(previous_value)
                        and new_value is not None
                        and previous_value == new_value
                    )
                )
                if unchanged:
                    continue
                record_id = (
                    product_id
                    if table == "products"
                    else record["observation_id"]
                )
                save_correction_log(
                    conn=conn,
                    table=table,
                    record_id=record_id,
                    field=field,
                    old_value=previous_value,
                    new_value=new_value,
                    reason=reason,
                    evidence_url=evidence_url
                )
            conn.commit()
            print("\nCorrection saved and documented.")
            print(f"Matching records updated: {cursor.rowcount}")
        except sqlite3.Error as error:
            conn.rollback()
            print(f"Database error: {error}")
            print("Correction cancelled. No changes were saved.")

# Display documented corrections for the selected database.
def view_correction_history(db_path):
    if not db_path.is_file():
        print("Selected database not found.")
        return
    with sqlite3.connect(
        db_path.resolve().as_uri() + "?mode=ro",
        uri=True
    ) as conn:
        exists = conn.execute("""
            SELECT 1
            FROM sqlite_master
            WHERE type = 'table'
              AND name = 'correction_log'
        """).fetchone()
        if not exists:
            print("\nNo corrections have been documented.")
            return
        history = pd.read_sql_query("""
            SELECT
                correction_id,
                correction_date,
                table_name,
                record_id,
                field_name,
                old_value,
                new_value,
                reason,
                evidence_url
            FROM correction_log
            ORDER BY correction_id DESC
        """, conn)
    print("\n" + "=" * 50)
    print(f"CORRECTION HISTORY: {db_path.name}")
    print("=" * 50)
    if history.empty:
        print("No corrections documented.")
        return
    print(history.to_string(index=False))
    print(f"\nTotal documented corrections: {len(history)}")

# Display unique products from the selected database.
def view_products(db_path):
    if db_path.name == "foundation.db":
        table = "products"
    elif db_path.name == "sampling.db":
        table = "selected_observations"
    else:
        print("Unsupported database.")
        return
    with sqlite3.connect(
        db_path.resolve().as_uri() + "?mode=ro",
        uri=True
    ) as conn:
        products = pd.read_sql_query(f"""
            SELECT DISTINCT
                product_id,
                brand,
                product_name
            FROM {table}
            ORDER BY product_id
        """, conn)
    print("\n" + "=" * 50)
    print(f"PRODUCTS — {db_path.name}")
    print("=" * 50)
    if products.empty:
        print("No products found.")
        return
    print(products.to_string(index=False))
    print(f"\nTotal unique products: {len(products)}")

# List products with missing characteristics in the selected database.
def view_missing_characteristics(db_path):
    if db_path.name == "foundation.db":
        table = "products"
    elif db_path.name == "sampling.db":
        table = "selected_observations"
    else:
        print("Unsupported database.")
        return
    characteristics = [
        "size_oz",
        "packaging_material",
        "shade_count",
        "undertone_count",
        "finish_type",
        "coverage_level",
        "non_comedogenic",
        "skincare_benefits",
        "spf_present",
        "wear_claim_hours"
    ]
    with sqlite3.connect(
        db_path.resolve().as_uri() + "?mode=ro",
        uri=True
    ) as conn:
        df = pd.read_sql_query(
            f"SELECT * FROM {table}",
            conn
        )
    if df.empty:
        print("\nNo products found.")
        return
    # Evaluate missingness for each product ID.
    missing_rows = []
    for product_id, group in df.groupby("product_id"):
        missing_fields = []
        for field in characteristics:
            values = group[field]
            missing = values.isna()

            if pd.api.types.is_string_dtype(values):
                missing |= values.astype(
                    "string"
                ).str.strip().eq("").fillna(False)
            if missing.any():
                missing_fields.append(field)
        if missing_fields:
            first = group.iloc[0]
            missing_rows.append({
                "product_id": product_id,
                "brand": first["brand"],
                "product_name": first["product_name"],
                "missing_fields": ", ".join(missing_fields)
            })
    print("\n" + "=" * 50)
    print(f"MISSING CHARACTERISTICS: {db_path.name}")
    print("=" * 50)
    if not missing_rows:
        print("No missing product characteristics found.")
        return
    result = pd.DataFrame(missing_rows)
    print(result.to_string(index=False))
    print(f"\nProducts with missing characteristics: {len(result)}")

    print("\nEnter a Product ID to complete or correct its characteristics.")
    print("Enter 0 to return to the cleaning menu or q to exit.")
    value = get_cleanup_input("\nProduct ID to edit: ")
    if value is None:
        return
    try:
        product_id = int(value)
    except ValueError:
        print("Invalid product ID.")
        return
    if product_id not in result["product_id"].values:
        print("This product is not in the missing-value report.")
        return
    edit_product_characteristics(db_path, product_id)

# Let the user select a project database.
def select_database():
    databases = {
        "1": PROJECT_DIR / "foundation.db",
        "2": PROJECT_DIR / "sampling.db"
    }
    while True:
        print("\n" + "=" * 50)
        print("FOUNDATION DATASET: SELECT DATABASE")
        print("=" * 50)
        print("1. foundation.db — Collected inventory")
        print("2. sampling.db — Verification / EDA preparation")
        print("0. Exit")
        choice = input("\nSelect database: ").strip().lower()
        if choice in ("0", "q"):
            return None
        if choice not in databases:
            print("Invalid selection.")
            continue
        db_path = databases[choice]
        if not db_path.is_file():
            print(f"Database not found: {db_path.name}")
            continue
        return db_path

# Navigate project databases and cleaning operations.
def cleaning_menu():
    while True:
        db_path = select_database()
        if db_path is None:
            print("Exiting database cleaner.")
            return
        while True:
            print("\n" + "=" * 50)
            print(f"DATABASE CLEANER: {db_path.name}")
            print("=" * 50)
            print("1. View Products")
            print("2. Edit Product Characteristics")
            print("3. View Missing Characteristics")
            print("4. View Correction History")
            print("5. Change Database")
            print("0. Exit")
            choice = input("\nChoose an option: ").strip().lower()
            if choice == "1":
                view_products(db_path)
            elif choice == "2":
                edit_product_characteristics(db_path)
            elif choice == "3":
                view_missing_characteristics(db_path)
            elif choice == "4":
                view_correction_history(db_path)
            elif choice == "5":
                break
            elif choice in ("0", "q"):
                print("Exiting database cleaner.")
                return
            else:
                print("Invalid option.")

if __name__ == "__main__":
    cleaning_menu()