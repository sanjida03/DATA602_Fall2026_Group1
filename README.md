
# Cosmetic Foundation Dataset: Foundation Characteristics and Bestseller Status

## Project Overview

This project examines which cosmetic foundation characteristics are associated with bestseller status at Ulta Beauty and Sephora.

By comparing product features, prices, and customer feedback, the study aims to identify patterns that may help cosmetic brands and retailers make informed product development and marketing decisions.

The research identifies relationships rather than cause and effect. Bestseller status is based on captured retailer-reported listings.

**Research Question**

Which cosmetic foundation characteristics are associated with retailer-reported bestseller status at Ulta and Sephora?

**Detailed methodology:** [Research Methodology](docs/Research_Methodology.md)

## Data Sources

Product information is collected from two major beauty retailers:

- **Ulta Beauty:** https://www.ulta.com/
- **Sephora:** https://www.sephora.com/

Python web scrapers collect foundation characteristics, prices, customer review counts, average ratings, and bestseller listing information from retailer webpages.

The collected information is stored in `foundation.db`. A selected dataset is stored separately in `sampling.db` for verification, cleaning, and analysis.

**Further details:** [Data Collection Protocol](docs/Data_Collection_Protocol.md) | [Data Dictionary](docs/Data_Dictionary.md)

## Research Approach

The study uses retailer-balanced random sampling to select 100 product–retailer observations from a larger collected inventory.

Each retailer contributes 25 products found on its captured bestseller list and 25 products not found on that list.

Before sampling, preliminary checks identify issues involving product eligibility, duplicates, bestseller classification, and data validity.

After sampling, all 100 selected observations and their recorded variables undergo verification against available retailer information.

The study then compares foundation characteristics and customer feedback to identify patterns associated with bestseller listing status.

**Further details:** [Research Methodology](docs/Research_Methodology.md)

## Project Workflow

The project follows a step-by-step process to collect, validate, verify, and analyze foundation product information.

```text
Collect Data → Preliminary Validation → Random Sampling → Verify & Clean → EDA
```

### Repository Structure

| File | Purpose |
|---|---|
| `foundation_app.py` | Runs the data collection application |
| `foundation_database.py` | Creates the source database tables |
| `ulta_product_scraper.py` | Collects product information from Ulta |
| `sephora_product_scraper.py` | Collects product information from Sephora |
| `ulta_bestsellers.py` | Checks Ulta bestseller listing membership |
| `sephora_bestsellers.py` | Checks Sephora bestseller listing membership |
| `sampling.py` | Selects 100 balanced product–retailer observations |
| `db_analyzer.py` | Performs read-only data-quality assessments and generates reports |
| `db_cleaner.py` | Corrects and completes product characteristics while documenting changes |
| `docs/Research_Methodology.md` | Explains the research design and methods |
| `docs/Data_Collection_Protocol.md` | Provides collection and verification instructions |
| `docs/Data_Dictionary.md` | Defines database fields and values |
| `docs/Datasheet.md` | Describes dataset composition, quality, and limitations |

The collected inventory is stored in `foundation.db`. The 100 selected observations are stored in `sampling.db` for verification and preparation for EDA.

**Current Status:** Data collection, sampling, and application development are complete. Verification and final dataset preparation are in progress.

## Installation & Usage

### Requirements

- Python 3.14+
- Git
- pip
- Internet connection for product data collection

### Installation

**1. Clone the repository:**

```powershell
git clone https://github.com/sanjida03/DATA602_Fall2026_Group1.git
cd DATA602_Fall2026_Group1
```

**2. Install the required Python libraries:**

```powershell
pip install pandas numpy requests beautifulsoup4 matplotlib
```

### Run the Applications

**Data Collection**

```powershell
python foundation_app.py
```

Collect foundation information from Ulta and Sephora and store the records in `foundation.db`.

**Random Sampling**

```powershell
python sampling.py
```

Select 100 product–retailer observations using the approved sampling procedure and save them in `sampling.db`.

**Database Analysis**

```powershell
python db_analyzer.py
```

View dataset records, identify data-quality issues, validate sampling requirements, and generate quality reports.

**Database Cleaning**

```powershell
python db_cleaner.py
```

Select a database, review product characteristics, correct missing or inaccurate information, and view documented corrections.

**Note:** Do not rerun `sampling.py` on a verified working dataset without preserving the existing `sampling.db`, as regenerating the sample may replace verification work.

**Further instructions:** [Data Collection Protocol](docs/Data_Collection_Protocol.md)

## Limitations, Ethics & AI Disclosure

### Research Limitations

- Bestseller status reflects captured retailer listings rather than verified sales volume.
- The selected sample may not represent all foundations sold at Ulta or Sephora.
- Product information and bestseller rankings may change over time.
- Product characteristics reflect retailer-reported information rather than independently verified product properties.

For additional details, see the [Research Methodology](docs/Research_Methodology.md).

### Ethical Data Collection

The project collects publicly available product information from Ulta Beauty and Sephora.

No customer names, personal profiles, or individual review text are collected.

The dataset is stored separately from the public GitHub repository, with access limited to authorized users.

### AI Assistance

Generative AI was used as a support tool throughout this study. AI assistance included:

- **Research feedback:** Identifying potential limitations and suggesting improvements for the team to evaluate.
- **Project management:** Organizing tasks and outlining development steps to improve workflow.
- **Code development:** Assisting with Python code implementation, debugging, and troubleshooting.
- **Documentation:** Helping organize and improve project documentation.

All AI-generated feedback and suggestions were reviewed before acceptance or implementation.
Final research decisions, data collection procedures, code verification, and analytical findings remain the responsibility of the research team.