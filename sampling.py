"""
Filename: sampling.py
Author: Travisha Mills
Date: 2026-11-22
Project: Foundation Characteristics & Consumer Demand
Description: Uses reproducible, stratified random sampling to select
100 balanced product-retailer observations from foundation.db and saves
them to sampling.db for verification, cleaning, and EDA.
Dependencies:
    - pandas
    - sqlite3 (Python standard library)
"""

import sqlite3
from pathlib import Path
import pandas as pd

SOURCE_DB = Path(__file__).with_name("foundation.db")
SAMPLE_DB = Path(__file__).with_name("sampling.db")

SEED = 6022026
SAMPLE_PER_GROUP = 25

# Return one recent observation per product-retailer pair.
def prepare_candidates(conn):
    query = """
        SELECT
            o.*,
            p.product_name,
            p.brand,
            p.size_oz,
            p.packaging_material,
            p.shade_count,
            p.undertone_count,
            p.finish_type,
            p.coverage_level,
            p.non_comedogenic,
            p.skincare_benefits,
            p.spf_present,
            p.wear_claim_hours
        FROM product_observations AS o
        JOIN products AS p
            ON o.product_id = p.product_id
        WHERE o.source IN ('ulta', 'sephora')
    """
    df = pd.read_sql_query(query, conn)
    df["_parsed_date"] = pd.to_datetime(
        df["collection_date"],
        format="mixed",
        errors="coerce"
    )
    if df["_parsed_date"].isna().any():
        raise ValueError("Invalid collection dates found.")
    # Consistent ordering ensures repeatable selection.
    df = (
        df.sort_values(["_parsed_date", "observation_id"])
          .drop_duplicates(["product_id", "source"], keep="last")
    )
    if df["bestseller_list"].isna().any():
        raise ValueError("Missing bestseller classifications found.")
    return df.drop(columns=["_parsed_date"])

# Select 25 listed and 25 unlisted pairs per retailer.
def select_sample(candidates):
    selected_groups = []
    for retailer in ("ulta", "sephora"):
        for label in (0, 1):
            group = candidates[
                (candidates["source"] == retailer)
                & (candidates["bestseller_list"] == label)
            ].sort_values(["product_id", "observation_id"])
            if len(group) < SAMPLE_PER_GROUP:
                raise ValueError(
                    f"Insufficient candidates: {retailer}, label {label}"
                )
            selected = group.sample(
                n=SAMPLE_PER_GROUP,
                random_state=SEED,
                replace=False
            )
            selected_groups.append(selected)
    result = pd.concat(selected_groups, ignore_index=True)
    result["verification_status"] = "pending"
    result["sampling_seed"] = SEED
    return result

# Save selected records without modifying the original database.
def save_sample(sample):
    if SAMPLE_DB.exists():
        raise FileExistsError(
            "sampling.db already exists. Existing sample was preserved."
        )
    with sqlite3.connect(SAMPLE_DB) as conn:
        sample.to_sql(
            "selected_observations",
            conn,
            index=False,
            if_exists="fail"
        )

    print("\nSAMPLE CREATED SUCCESSFULLY")
    print(f"Database: {SAMPLE_DB.name}")
    print(f"Selected observations: {len(sample)}")
    print(f"Random seed: {SEED}")

    print("\nSample distribution:")
    print(pd.crosstab(
        sample["source"],
        sample["bestseller_list"],
        margins=True
    ))

def main():
    if not SOURCE_DB.exists():
        print("Source database not found.")
        return
    with sqlite3.connect(
        SOURCE_DB.resolve().as_uri() + "?mode=ro",
        uri=True
    ) as conn:
        candidates = prepare_candidates(conn)
    sample = select_sample(candidates)
    save_sample(sample)

if __name__ == "__main__":
    main()