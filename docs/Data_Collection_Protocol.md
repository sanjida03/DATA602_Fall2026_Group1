# Data Dictionary: Cosmetic Foundation Dataset

## Database Overview

The project contains two SQLite databases used for data collection, verification, and analysis.

### Database Structure

| Database | Table | Description |
|---|---|---|
| `foundation.db` | `products` | Stores collected foundation identities and product characteristics |
| `foundation.db` | `product_observations` | Stores retailer-specific information and customer feedback |
| `foundation.db` | `correction_log` | Records documented corrections to collected data |
| `sampling.db` | `selected_observations` | Stores the 100 selected product–retailer observations for verification and EDA |
| `sampling.db` | `correction_log` | Records verified corrections when changes are made |

The collected inventory is retained in `foundation.db`. Selected records are stored separately in `sampling.db` for verification, cleaning, and analysis.

### Table Relationship

The original collected inventory uses two connected tables.

```text
products                         product_observations
┌────────────────────┐           ┌─────────────────────────┐
│ product_id (PK)    │──────────<│ product_id (FK)         │
│ product_name       │           │ observation_id (PK)     │
│ brand              │           │ source                  │
│ ...                │           │ ...                     │
└────────────────────┘           └─────────────────────────┘

           One product → Multiple retailer observations
```

| Key | Meaning |
|---|---|
| PK (Primary Key) | Unique identifier for each record |
| FK (Foreign Key) | Connects a record to another table |

The `selected_observations` table combines product characteristics and retailer observations into one table. Each row represents one selected product–retailer pair.

The sampled table retains `product_id` and `observation_id` for identification, but does not currently enforce primary-key constraints.

### Data Types

| Type | Meaning | Example |
|---|---|---|
| `TEXT` | Text | `Estée Lauder` |
| `INTEGER` | Whole number | `57` |
| `REAL` | Number that may contain decimals | `52.00` |
| `NULL` | Missing or undetermined value | `NULL` |

## Product Characteristics

Product characteristics are stored in `products` within `foundation.db` and included in `selected_observations` within `sampling.db`.

| Field Name | Data Type | Description | Allowed Values | Example |
|---|---|---|---|---|
| `product_id` | INTEGER | Unique product identifier | Required | `1` |
| `product_name` | TEXT | Foundation product name | Required | `Double Wear Foundation` |
| `brand` | TEXT | Foundation brand | Required | `Estée Lauder` |
| `size_oz` | REAL | Product size in ounces | Greater than 0, NULL | `1.0` |
| `packaging_material` | TEXT | Container material | glass, plastic, NULL | `glass` |
| `shade_count` | INTEGER | Number of available shades | Greater than 0, NULL | `57` |
| `undertone_count` | INTEGER | Number of undertone categories | 0–3, NULL | `3` |
| `finish_type` | TEXT | Advertised foundation finish | matte, natural, satin, radiant, dewy, NULL | `matte` |
| `coverage_level` | TEXT | Advertised foundation coverage | light, light_to_medium, medium, medium_to_full, full, NULL | `medium_to_full` |
| `non_comedogenic` | INTEGER | Retailer-reported non-comedogenic claim | 1, 0, NULL | `1` |
| `skincare_benefits` | INTEGER | Retailer-reported skincare benefit claim | 1, 0, NULL | `1` |
| `spf_present` | INTEGER | Retailer-reported SPF claim | 1, 0, NULL | `0` |
| `wear_claim_hours` | INTEGER | Advertised wear duration in hours | Greater than 0, NULL | `36` |

### Product Claim Values

Applies to `spf_present`, `non_comedogenic`, and `skincare_benefits`.

| Value | Meaning |
|---|---|
| `1` | Characteristic or claim reported by the retailer |
| `0` | Characteristic or claim not reported or identified in the reviewed retailer information |
| `NULL` | Information has not been reliably determined |

After verification, unreported claims are coded as `0` for analysis.

**Important:** A value of `0` does not necessarily mean the product lacks the characteristic. It reflects information reported or unreported by the retailer, rather than independently verified product properties.

The binary coding does not distinguish between an omitted claim and an explicit statement that the characteristic is absent.

## Retailer Observations

Retailer-specific information is stored in `product_observations` within `foundation.db` and included in `selected_observations` within `sampling.db`.

| Field Name | Data Type | Description | Allowed Values | Example |
|---|---|---|---|---|
| `observation_id` | INTEGER | Unique retailer observation identifier | Required | `1` |
| `product_id` | INTEGER | Identifies the associated foundation | Required | `1` |
| `source` | TEXT | Retailer where information was collected | ulta, sephora | `ulta` |
| `source_url` | TEXT | Retailer product webpage | Required | `https://www.ulta.com/...` |
| `collection_date` | TEXT | Date and time information was collected | Required, timestamp | `2026-10-22 14:30:00` |
| `price_usd` | REAL | Product price in US dollars | 0 or greater, NULL | `52.00` |
| `bestseller_list` | INTEGER | Captured retailer bestseller listing membership | 1, 0, NULL | `1` |
| `review_count` | INTEGER | Number of customer reviews | 0 or greater, NULL | `10219` |
| `avg_rating` | REAL | Average customer rating | 0–5, NULL | `4.5` |

Only Ulta and Sephora observations are eligible for the analytical sample. The original database may retain additional source categories permitted by its collection schema.

### Bestseller Listing Values

| Value | Meaning |
|---|---|
| `1` | Product found on its retailer's captured bestseller listing |
| `0` | Product not found on its retailer's captured bestseller listing |
| `NULL` | Listing membership could not be determined |

**Note:** A value of `0` does not confirm that a product is not commercially successful. It only indicates that the product was not found on the captured listing.

For classification methods and limitations, see [Research Methodology](Research_Methodology.md).

## Selected Analytical Dataset

The `selected_observations` table in `sampling.db` contains 100 product–retailer observations selected through the approved random sampling procedure.

It includes all product characteristics and retailer observation variables listed above, along with two additional fields.

| Field Name | Data Type | Description | Allowed Values | Example |
|---|---|---|---|---|
| `verification_status` | TEXT | Overall verification status of the selected observation | pending, verified, rejected | `pending` |
| `sampling_seed` | INTEGER | Fixed random seed used during sample selection | 6022026 | `6022026` |

### Verification Status Values

| Value | Meaning |
|---|---|
| `pending` | Record has not completed verification |
| `verified` | Required verification checks have been completed |
| `rejected` | Record has an unresolved issue preventing its inclusion under the approved rules |

A verified record may still contain information not reported by the retailer.

## Missing Values and Final Data Preparation

The original collected inventory may contain `NULL` values where information was unavailable or could not be extracted.

During verification, missing and incorrect values are reviewed against available retailer information.

For the final analytical dataset:

- Verified values replace missing or incorrect information when supporting evidence is available.
- Unreported product claims receive `0` under the documented claim definitions.
- Missing numerical or categorical values are not automatically replaced with `0`.
- Unresolved missing values receive a documented treatment before the affected variables are used in EDA.

The final EDA output will contain no unresolved `NULL` values in the variables used for that analysis.

**Verification and cleaning procedures:** [Data Collection Protocol](Data_Collection_Protocol.md)

## Correction History

Corrections are documented in a `correction_log` table within the database where the change is made.

| Field Name | Data Type | Description |
|---|---|---|
| `correction_id` | INTEGER | Unique correction identifier |
| `correction_date` | TEXT | Date and time the correction was saved |
| `table_name` | TEXT | Table containing the corrected value |
| `record_id` | INTEGER | Identifier of the corrected record |
| `field_name` | TEXT | Variable corrected |
| `old_value` | TEXT | Original recorded value |
| `new_value` | TEXT | Corrected value |
| `reason` | TEXT | Explanation for the correction |
| `evidence_url` | TEXT | Supporting retailer or verification source |

Product characteristics in `sampling.db` are corrected using `product_id`. When a product appears in multiple retailer observations, the corrected characteristic is applied consistently to all matching records.

The correction history preserves the original values for traceability. Verification of unchanged values and unresolved issues is documented separately.

**Detailed verification requirements:** [Research Methodology](Research_Methodology.md)