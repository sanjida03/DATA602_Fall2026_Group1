# Datasheet - Cosmetic Foundation Dataset

## Motivation & Purpose

### Why Was This Dataset Created?

As a beauty consumer, I've noticed that certain foundations consistently appear on bestseller lists, receive recommendations, and maintain their place on store shelves, even as new products enter the market.

This sparked my curiosity about what sets these foundations apart. Are certain product characteristics responsible for their continued popularity, or could factors such as marketing and retail visibility play a larger role?

This dataset was created to explore which foundation characteristics are associated with bestseller status at Ulta Beauty and Sephora. If no clear relationships emerge, the findings may point toward other factors worth investigating.

### Who Might Benefit?

The findings may help cosmetic brands and retailers better understand the characteristics associated with popular foundations and support decisions involving:

- **Product development:** Identifying features and combinations worth exploring in future formulas.
- **Pricing:** Examining price differences between products found on bestseller lists and those not found.
- **Marketing:** Identifying product characteristics worth highlighting in product descriptions and promotions.
- **Inventory planning:** Recognizing product features worth considering when planning product selections.

### Research Scope

The study uses retailer-reported product information and captured bestseller listings from Ulta Beauty and Sephora.

Findings identify relationships rather than causes and may not represent the broader cosmetics market.

**Research Question:** Which cosmetic foundation characteristics are associated with retailer-reported bestseller status at Ulta and Sephora?

## Dataset Composition

The project contains two SQLite databases: the collected product inventory and the selected analytical dataset.

### Dataset Structure

| Database | Table | Information Collected |
|---|---|---|
| `foundation.db` | `products` | Product identity, size, shade range, finish, coverage, and other foundation characteristics |
| `foundation.db` | `product_observations` | Retailer, price, review count, average rating, bestseller status, and collection date |
| `sampling.db` | `selected_observations` | Selected product characteristics and retailer observations combined for verification and EDA |

Correction history is stored separately within the databases when changes are documented.

### What Does Each Record Represent?

Each foundation is stored once in the collected `products` table and may have multiple retailer observations.

For the final analysis, each record represents **one foundation at one retailer**.

A foundation sold at both Ulta and Sephora may appear twice in `sampling.db`, as its price, reviews, ratings, and bestseller status can differ between retailers.

### Dataset Size

The collected inventory contained the following records at the time of sampling:

| Dataset | Records |
|---|---:|
| Unique foundation products | 186 |
| Unique product–retailer pairs | 207 |
| Collected retailer observations | 223 |
| Selected analytical observations | 100 |

The selected sample contains:

| Retailer | Listed | Unlisted | Total |
|---|---:|---:|---:|
| Ulta | 25 | 25 | 50 |
| Sephora | 25 | 25 | 50 |
| **Total** | **50** | **50** | **100** |

The selected records are undergoing verification before final EDA.

**Field definitions:** [Data Dictionary](Data_Dictionary.md)

## Data Collection & Sampling

### Data Sources

Foundation information is collected from two major beauty retailers:

- **Ulta Beauty:** https://www.ulta.com/
- **Sephora:** https://www.sephora.com/

Products are included when they appear in the foundation category of the retailer where they are collected.

### Collection Process

Python web scrapers collect foundation characteristics, prices, customer ratings, review counts, and bestseller listing information from retailer websites.

The information is stored in `foundation.db`, along with the retailer source, product URL, and collection date.

### Bestseller Classification

Bestseller status is determined separately for each retailer using its captured bestseller listing.

| Value | Meaning |
|---|---|
| `1` | Product found on its retailer's captured bestseller list |
| `0` | Product not found on its retailer's captured bestseller list |
| `NULL` | Listing status could not be determined |

A value of `0` does not confirm that a product is commercially unsuccessful.

### Product Selection

Before random sampling, the collected inventory undergoes preliminary checks for product eligibility, identity, duplicates, bestseller classification, and invalid values.

The most recent recorded observation is retained for each product–retailer pair.

Using a fixed random seed of `6022026`, 25 listed and 25 unlisted observations are selected from each retailer.

The 100 selected records are stored in `sampling.db` for complete verification, cleaning, and EDA.

Previously collected pilot products and newly collected products have the same opportunity to be selected when eligible.

**Collection dates:** Recorded for each observation. The final collection period will be documented after verification.

**Detailed sampling methodology:** [Research Methodology](Research_Methodology.md)

## Data Processing & Quality

### Data Quality Standards

This is a retailer-based dataset designed to represent product information reported by Ulta Beauty and Sephora rather than independently verified product properties.

Data quality is evaluated based on how accurately and consistently the dataset reflects available retailer information.

### Verification & Cleaning

All 100 selected observations and their recorded variables undergo verification against available retailer information and collection records.

| Process | Approach |
|---|---|
| Preliminary validation | Review eligibility, identity, duplicates, bestseller classifications, and invalid values before sampling |
| Complete verification | Review all selected observations and recorded variables after sampling |
| Missing information | Investigate unavailable information and extraction errors |
| Incorrect values | Correct using reliable supporting evidence |
| Product consistency | Apply verified characteristic corrections consistently across matching product IDs |
| Documentation | Record corrections, verification results, and unresolved issues |

The collected inventory is retained in `foundation.db`, while corrections to the selected analytical dataset are made in `sampling.db`.

### Retailer-Reported Characteristics

The variables `spf_present`, `non_comedogenic`, and `skincare_benefits` represent claims reported by retailers.

| Value | Meaning |
|---|---|
| `1` | Characteristic or claim reported by the retailer |
| `0` | Characteristic or claim not reported or identified in the reviewed retailer information |
| `NULL` | Information could not be reliably determined |

After verification, unreported claims receive `0` for analysis.

**A value of 0 does not necessarily mean the product lacks the characteristic.** Retailers may omit information, and the dataset does not independently verify product properties.

Other missing numerical or categorical values are handled according to their documented definitions rather than automatically replaced with `0`.

### Quality Assessment

The selected dataset is assessed using `db_analyzer.py` to identify missing values, invalid records, duplicates, sampling inconsistencies, and unresolved verification requirements.

Verified corrections are documented using `db_cleaner.py`.

Missing information is not automatically considered a data-quality failure when the retailer does not report it.

Before EDA, unresolved missing values are addressed using documented treatments. The final analytical output will contain no unresolved `NULL` values in the variables used for that analysis.

**Detailed verification procedures:** [Data Collection Protocol](Data_Collection_Protocol.md)

## Uses & Limitations

### Intended Uses

The dataset is designed to help cosmetic brands, retailers, and researchers explore relationships between foundation characteristics and bestseller listing status.

Potential uses include:

- Comparing prices, customer ratings, and product features between listed and unlisted foundations.
- Identifying characteristics or combinations worth investigating for product development and marketing.
- Examining whether patterns differ between Ulta Beauty and Sephora.

### Research Limitations

| Limitation | What It Means |
|---|---|
| Bestseller classification | Captured retailer listings do not confirm actual sales volume |
| Sample coverage | Findings may not represent all foundations sold by Ulta, Sephora, or the broader market |
| Balanced sampling | Equal listed and unlisted groups do not reflect their actual proportions at either retailer |
| Retailer differences | Each retailer has its own product categories, bestseller listings, and customer reviews |
| Retailer-reported claims | Unreported characteristics do not necessarily mean the product lacks them |
| Changing information | Prices, reviews, ratings, and bestseller listings may change between collection and verification |
| Missing information | Some characteristics may remain unavailable or difficult to verify |

### Appropriate Interpretation

The dataset can identify patterns and relationships, but it cannot establish why a product becomes a bestseller.

Findings should not be used alone to predict sales, measure actual consumer demand, or justify business decisions without further research.

**Additional limitations:** [Research Methodology](Research_Methodology.md)

## Ethics & Dataset Maintenance

### Responsible Data Collection

The project collects publicly available product information from Ulta Beauty and Sephora. No customer names, personal profiles, or individual review text are collected.

Data collection is limited to information relevant to the research and should respect retailer website access requirements.

### Data Storage & Access

The collected inventory is preserved separately from the selected analytical dataset.

Datasets will be stored in a private location and made available to authorized reviewers. Access instructions will be added once the storage location is finalized.

### Dataset Maintenance

| Activity | Approach |
|---|---|
| Data updates | Record retailer source and collection date |
| Corrections | Document changes and supporting evidence |
| Verification | Record reviewed values and unresolved issues |
| Version control | Track code and documentation changes in GitHub |
| Dataset versions | Preserve collected data and finalized analytical versions |
| Access | Limit dataset access to authorized users |

The dataset represents retailer information collected during the study period. Future changes to retailer listings or product details will not automatically update historical records.

**Related documentation:** [Research Methodology](Research_Methodology.md) | [Data Collection Protocol](Data_Collection_Protocol.md) | [Data Dictionary](Data_Dictionary.md)