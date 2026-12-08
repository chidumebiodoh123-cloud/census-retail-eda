# US Retail Sales: Exploratory Data Analysis (1992 – Sep 2026)

**Business Question:** Which U.S. retail subsectors grew fastest between 2019 and 2026, how does seasonality differ across categories, and how did the 2020 pandemic shock compare with the 2008 financial crisis in reshaping retail mix?

---

## Executive Summary

Analysing 35 years of monthly U.S. Census Bureau retail data (**Jan 1992 – Sep 2026**), nominal retail and food services sales expanded **41.8%** between 2019 and the latest 12 final months (**5.4% CAGR**), with wide divergence across categories. **Nonstore retailers grew 103.5%** (**11.2% CAGR**) and gained **5.0 percentage points** of market share, while **electronics & appliances (+1.8%)** and **furniture & home furnishings (+7.3%)** stayed nearly flat in nominal terms.

The 2020 shock produced a steeper initial drop than 2008 (**-22.1%** vs. **-13.0%** from pre-shock peak), yet total sales regained their pre-shock peak in **6 months** compared with **41 months** after the 2007 peak. Category seasonality is sharply polarized: December runs at **1.43x to 1.56x** an average month for clothing, sporting/hobby, electronics, and nonstore retailers, but remains below average for gasoline (**0.95x**) and building materials (**0.93x**). All monetary values are **nominal**; no inflation adjustment is included in the source workbook.

---

## Data Source & Coverage

- **Source:** U.S. Census Bureau — *Monthly Retail Trade Survey (MRTS): Estimates of Monthly Retail and Food Services Sales by Kind of Business*
- **Download:** [mrtssales92-present.xlsx](https://www.census.gov/retail/mrts/www/mrtssales92-present.xlsx) ([Census Retail Sales Landing Page](https://www.census.gov/retail/sales.html))
- **Time Span:** January 1992 – September 2026 (September 2026 is preliminary; millions of USD, nominal)
- **Source File Checksum (MD5):** `f7be89b2547b160f618aa2898779e749`
- **Redistribution:** Raw workbook is not redistributed in this repository; see `data/raw/README.md` for placement instructions.

---

## Methodology & Data Quality

1. **Workbook Tidying (`scripts/tidy_mrts.py`):** Reshaped 35 annual wide sheets (`Not adjusted` and `Adjusted` blocks) into a single long table (`data/clean/mrts_tidy.csv`), preserving suppressed `(S)` (710 cells) and unavailable `(NA)` (432 cells) entries as `NaN` with explicit status flags rather than coercing to zero.
2. **Automated Reconciliation (`data/clean/mrts_qa.json`):** Recomputed all **2,094** annual category totals across the 35 sheets and verified exact agreement against the published `TOTAL` column, with zero calendar gaps and zero duplicate keys.
3. **Preventing Hierarchy Double-Counting:** Because Census tables contain nested NAICS rollups (summing every row overstates total retail by ~8x), category growth and share calculations use **13 mutually exclusive subsectors** that sum cleanly to the published headline total.
4. **Exploratory Analysis (`notebooks/retail_eda.ipynb`):** Analysed distribution, YoY growth, 2008 vs. 2020 drawdown/recovery curves, subsector CAGR and share shifts, non-adjusted seasonal indexes, volatility, and cross-category growth correlation. All headline metrics are persisted in `docs/findings_values.json`.

---

## Key Findings

1. **2020 was sharper but far shorter than 2008:** Total sales fell **22.1%** from the Dec 2019 peak and recovered in **6 months**, whereas sales after the Nov 2007 peak fell **13.0%** and required **41 months** to recover.
2. **Post-2019 growth is heavily concentrated:** Nonstore retailers rose **103.5%** and food services & drinking places grew **43.3%**, while furniture (**+7.3%**) and electronics (**+1.8%**) lagged overall retail (**+41.8%**). Ten of the 13 subsectors grew slower than total retail.
3. **Structural shift toward nonstore retail:** Nonstore share climbed from **3.4%** (1992) to **11.6%** (2019) and **17.0%** (Sep 2026, preliminary), anchored by a permanent step-up in 2020 (**15.0%** annual average; **18.3%** single-month peak in Apr 2020).
4. **Category-specific seasonality:** December seasonal indexes (not adjusted) peak at **1.56** for clothing & accessories, **1.53** for sporting/hobby/books, **1.45** for electronics, and **1.43** for nonstore, compared with **0.95** for gasoline and **0.93** for building materials (which peaks in May at **1.21**). Meanwhile, December's share of annual nonstore sales edged down from **12.0%** (2019) to **10.9%** (2025).
5. **Volatility and co-movement increased post-2022:** Gasoline remains the most volatile category (YoY std dev **11.1–11.4 pp**). Ten of the remaining 12 categories experienced higher YoY volatility in 2023–2026 than in 2015–2019, and mean pairwise growth correlation across categories nearly doubled from **0.13** to **0.25** (consistent with broad nominal price pressures, though price vs. volume cannot be separated here).

---

## Visual Highlights

| Shock Comparison (2008 vs. 2020) | Subsector Nominal Growth (2019–2026) |
|---|---|
| ![Shock comparison](figures/03_shock_comparison.png) | ![Growth by subsector](figures/04_growth_by_subsector.png) |

| Nonstore Market Share (1992–2026) | Monthly Seasonality Heatmap |
|---|---|
| ![Nonstore share](figures/06_nonstore_share.png) | ![Seasonality heatmap](figures/07_seasonality_heatmap.png) |

All 8 exported charts (`01_total_yoy.png` through `08_volatility.png`) are stored in `figures/`.

---

## Limitations & Next Steps

- **Nominal figures only:** The Census MRTS sales file contains no CPI/PCE deflator, so real unit volume growth cannot be separated from price inflation.
- **Preliminary latest observation:** September 2026 data is preliminary and subject to Census revision.
- **Benchmark scope note:** Census footnotes indicate current estimates cover employer businesses only, whereas pre-April 2025 benchmark series included nonemployers; full historical restatement status is not specified in the file.
- **April 2020 denominator effect:** The Apr 2020 spike in nonstore share (**18.3%**) reflects both nonstore expansion (**+22.2%** YoY) and sharp drops in food services (**-53.7%** YoY) and total retail (**-22.1%**).
- **Recommended extension:** Join category-level CPI components to isolate real volume growth and compare e-commerce vs. brick-and-mortar substitution directly.

---

## Repository Structure

```text
├── data/
│   ├── raw/                  # Raw workbook placement instructions
│   └── clean/
│       ├── mrts_tidy.csv     # Tidied long-format monthly dataset
│       └── mrts_qa.json      # Automated validation checks (2,094 totals matched)
├── docs/
│   └── findings_values.json  # Programmatically exported metrics cited in findings
├── figures/                  # 8 PNG analytical charts
├── notebooks/
│   └── retail_eda.ipynb      # Complete exploratory analysis & chart generation
├── scripts/
│   └── tidy_mrts.py          # Multi-sheet Excel parser and QA pipeline
└── README.md
```

---

## How to Reproduce

```bash
pip install pandas numpy matplotlib seaborn openpyxl
python scripts/tidy_mrts.py data/raw/mrtssales92-present.xlsx data/clean
jupyter notebook notebooks/retail_eda.ipynb
```
