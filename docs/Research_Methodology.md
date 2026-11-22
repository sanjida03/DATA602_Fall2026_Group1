
# Research Methodology

## Research Design

### Research Question

**Which cosmetic foundation characteristics are associated with retailer-reported bestseller status at Ulta and Sephora?**

This study uses an exploratory and observational approach to examine how cosmetic foundation characteristics relate to products appearing on retailer bestseller lists.

The findings aim to provide cosmetic brands and retailers with insights for product development and marketing decisions.

### Research Population

The research population consists of cosmetic foundation products listed within Ulta Beauty's or Sephora's foundation product category.

Product eligibility is determined by each retailer's product classification. Products listed exclusively under other product categories are excluded.

Products available at both retailers may be recorded as separate retailer-specific observations, provided they meet the eligibility criteria of each source.

Products with missing or uncertain information are retained for verification rather than automatically excluded.

**Population Limitations**

Ulta Beauty and Sephora may apply different criteria when classifying foundation products. Because the study focuses on selected products from these retailers, the findings may not represent the entire cosmetic foundation market.

### Sampling Methodology

#### Sampling Design

The study uses retailer-balanced, outcome-stratified random sampling from a collected inventory of foundation products.

The analytical sample consists of 100 product–retailer observations, evenly distributed between Ulta Beauty and Sephora.

For each retailer, the sample includes:

- 25 products appearing on the retailer's captured bestseller list.
- 25 products not appearing on the captured bestseller list.

This balanced allocation supports comparisons between listed and unlisted products but does not represent their actual proportions within either retailer's foundation category.

#### Candidate Data Collection

The SQLite database, `foundation.db`, serves as the collected candidate inventory.

Previously collected pilot products and newly collected products are considered for random selection when they meet the eligibility requirements.

The collection target was approximately 100 eligible product–retailer pairs per retailer, with additional collection conducted as needed to ensure sufficient candidates.

Pilot products are not automatically included in the analytical sample.

#### Sampling Procedure

Following data collection and preliminary validation, the `products` and `product_observations` tables are joined using `product_id`.

Where multiple observations exist for the same product and retailer, the most recent recorded observation is retained based on `collection_date`. The highest `observation_id` resolves ties.

Eligible records are grouped by:

- Retailer source (`source`)
- Bestseller listing membership (`bestseller_list`)

Using Pandas `groupby()` and `sample()`, 25 product–retailer pairs are randomly selected from each group with a fixed seed of `6022026`.

The candidate inventory is sorted by stable identifiers before selection to support reproducibility.

Random selection requires at least 25 eligible candidates in each group.

#### Sample Storage and Verification

Selected records are stored in `sampling.db` for complete verification, cleaning, and Exploratory Data Analysis (EDA).

The collected inventory remains in `foundation.db`, including selected, unselected, and historical observations.

The sampling procedure, random seed, source dataset version, and selected record identifiers are documented for reproducibility.

If a selected record fails verification, the reason is documented. Any necessary replacement follows the approved sampling procedure and preserves the required group distribution.

#### Sampling Limitations

Random selection is limited to the collected candidate inventory, which may not represent every foundation available at Ulta and Sephora.

The balanced sampling design also does not reflect the actual distribution of bestseller-listed products.

Findings are therefore interpreted as exploratory associations within the selected sample rather than estimates of the broader cosmetics market.

### Bestseller Status Definition

#### Definition

The variable `bestseller_list` indicates whether a foundation appears on the captured bestseller listing of its corresponding retailer.

Ulta and Sephora maintain separate bestseller listings, so classification is determined independently for each retailer.

#### Bestseller Classification Process

Bestseller classification is performed using two retailer-specific scripts:

**Ulta — `ulta_bestsellers.py`**

Retrieves Ulta's bestseller-sorted foundation listing and checks product membership using brand and product name.

**Sephora — `sephora_bestsellers.py`**

Uses a previously captured listing of 45 foundation products collected on October 22, 2026. Product identifiers are used to determine listing membership.

The resulting classification is stored in `bestseller_list` with the corresponding retailer observation.

#### Reason for This Approach

Retailer bestseller listings provide an observable measure of product popularity without relying on unverified sales figures.

Separate classification methods accommodate differences between retailer websites while maintaining a consistent measure of captured listing membership.

#### Variable Interpretation

| Value | Meaning |
|---|---|
| `1` | Product found on its retailer's captured bestseller listing |
| `0` | Product not found on its retailer's captured bestseller listing |
| `NULL` | Listing membership could not be determined |

Products are described as listed or unlisted within their respective captured bestseller listings.

#### Assumptions and Limitations

- Bestseller status measures captured listing membership rather than actual sales volume.
- A value of `0` does not confirm that a product is commercially unsuccessful.
- Captured listings may not include every bestselling foundation.
- Bestseller rankings and product availability may change over time.
- Differences in retailer classification methods may affect comparisons.

These limitations are considered when interpreting relationships involving bestseller status.

### Unit of Analysis

The primary unit of analysis is a **product–retailer pair**, representing one foundation observed at Ulta or Sephora.

The collected inventory contains two relational tables:

- `products`: Stores unique foundation products and their characteristics.
- `product_observations`: Stores retailer-specific information, including price, customer feedback, bestseller status, and collection date.

A foundation sold at both retailers may contribute one analytical record per retailer because its observations may differ between sources.

#### Repeated Observations

The collection system permits multiple observations of the same product at the same retailer over time.

Before sampling, the most recent recorded observation is retained for each product–retailer pair. Earlier observations remain preserved in `foundation.db`.

This prevents repeatedly collected products from receiving additional representation during random sampling.

#### Final Analytical Sample

The selected dataset contains 100 product–retailer pairs:

| Retailer | Listed | Unlisted | Total |
|---|---:|---:|---:|
| Ulta | 25 | 25 | 50 |
| Sephora | 25 | 25 | 50 |
| **Total** | **50** | **50** | **100** |

Each selected pair contributes one record to `sampling.db`, combining product characteristics with its retailer-specific observation.

#### Analytical Focus

The analysis examines relationships between foundation characteristics and captured bestseller listing membership.

Comparisons include price, shade count, finish, coverage, customer review count, average rating, and other recorded characteristics.

Retailer differences are also examined to determine whether similar patterns occur across both sources.

**Observed relationships are interpreted as associations rather than evidence of causation.**

### Data Verification Rules

#### Verification Approach

The project follows a three-stage process to collect, validate, and verify cosmetic foundation data based on information reported by Ulta and Sephora.

#### Stage 1 — Automated Data Collection

Ulta and Sephora web-scraping pipelines collect foundation characteristics and retailer-specific information, which are stored in `foundation.db`.

Multiple extraction methods accommodate differences in retailer websites. Information that cannot be collected is retained as missing rather than replaced with assumptions.

#### Stage 2 — Preliminary Validation and Random Sampling

Before random sampling, the collected inventory undergoes preliminary quality checks to identify issues that could affect sampling accuracy.

These checks include:

- **Product eligibility:** Confirm products meet retailer foundation-category requirements.
- **Product identity:** Review brands, product names, and identifiers.
- **Duplicate records:** Identify incorrect duplicates and distinguish legitimate repeated observations.
- **Bestseller classification:** Review captured listings and potential classification errors.
- **Data validity:** Check for invalid values and inconsistent records.

Following preliminary validation, the approved sampling procedure selects 100 product–retailer observations for `sampling.db`.

#### Stage 3 — Complete Verification and Data Quality Assessment

All 100 selected observations and their recorded variables undergo verification against available retailer information and collection records.

The selected dataset is reviewed for missing information, incorrect values, inconsistent characteristics, and extraction errors.

Verified product-characteristic corrections are applied in `sampling.db` using `product_id`. Corrections are applied consistently to records sharing the same product ID, while retailer-specific observations remain separate.

Verification does not require every characteristic to be reported by the retailer.

#### Missing and Incorrect Values

Missing values are reviewed to determine whether information was unavailable, missed during collection, or incorrectly extracted.

Values are corrected when reliable supporting evidence is available. Information that cannot be verified is documented rather than replaced with unsupported assumptions.

For `spf_present`, `non_comedogenic`, and `skincare_benefits`, the dataset uses the following definitions:

| Value | Meaning |
|---|---|
| `1` | Characteristic or claim reported by the retailer |
| `0` | Characteristic or claim not reported or identified in the reviewed retailer information |
| `NULL` | Information has not been reliably determined |

After verification, unreported product claims receive `0` for analysis. This coding reflects retailer reporting rather than independently verified product properties.

**A value of 0 does not necessarily mean the product lacks the characteristic.** The dataset does not distinguish between an omitted claim and an explicit statement that a characteristic is absent.

Other missing numerical or categorical values are handled according to their variable definitions. They are not automatically replaced with `0`.

Before final EDA, unresolved missing values are addressed using documented treatments, such as an appropriate category or exclusion from an analysis. The final analytical output will contain no unresolved `NULL` values in the variables used for that analysis.

#### Correction Documentation

Manual corrections are documented with the following information:

- Product and observation identifiers
- Variable examined
- Original and corrected values
- Verification source and date
- Reason for correction

Verification results, including unchanged values and unresolved issues, are also documented to maintain data traceability.

#### Final Dataset Validation

After verification, `sampling.db` undergoes a final quality assessment using `db_analyzer.py`.

The assessment confirms record integrity, required sampling distribution, variable consistency, missing-value treatment, and documented verification results.

A validated version of the dataset is then preserved for reproducible EDA.

#### Verification Limitations

Product prices, customer reviews, ratings, and bestseller listings may change between collection and verification.

When historical values cannot be recovered, differences are documented rather than assuming current retailer information represents historical values.

Verification improves dataset reliability but does not guarantee the elimination of all extraction, classification, or measurement errors.