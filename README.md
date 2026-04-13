# 🍷 130K Wine Market Analysis

**Data-driven market analysis for a wine distribution company in Uruguay**, using 130,000+ professional wine reviews to identify strategic opportunities in sourcing, pricing, and portfolio optimization.

## Business Context

This project was built as a consulting engagement for [Birleno S.A.](https://birleno.com.uy), a wine importer and distributor based in Maldonado, Uruguay, with over 25 years in the industry. The goal: leverage data science to answer real commercial questions about where to source wines, what price segments to target, and which country-variety combinations offer the best value.

## Key Findings

| Insight | Detail |
|---------|--------|
| **Price ≠ Quality** | Price explains only 21% of quality variation (r = 0.458). High-quality wines exist at accessible price points. |
| **Southern Hemisphere advantage** | Chile delivers nearly 2x the quality-per-dollar vs. France (5.9 vs. 3.1 points/$). Argentina and South Africa follow closely. |
| **Premium concentration** | 86.6% of premium wines come from just 3 countries (US, France, Italy), leaving 13.4% as untapped opportunity. |
| **Sweet spot segment** | Mid-Low range ($16–30) offers the best quality-price balance — avg. 87.09 points with high volume. |
| **Niche opportunities** | 20+ country-variety combos with 88–90 point averages and only 3–5 producers — low competition, high differentiation. |

## Project Structure

```
130k-wine-market-analysis/
├── data/
│   └── 130wine.csv                  # WineEnthusiast dataset (130K reviews)
├── database/
│   ├── schema.sql                   # Normalized relational schema (6 tables)
│   └── etl_pipeline.py              # CSV → SQLite ETL with validation
├── analysis/
│   ├── exploratory_analysis.py      # Initial EDA with pandas/numpy
│   └── advanced_analysis.R          # SQL CTEs + ggplot2 + gt tables
├── visualizations/                  # High-res outputs (300 DPI)
│   ├── fig_01_market_opportunities.png
│   ├── fig_02_price_quality_correlation.png
│   ├── fig_03_sweet_spots_by_country.png
│   ├── fig_04_premium_distribution.png
│   ├── fig_05_dominant_varieties.png
│   ├── tbl_01_top_opportunities.png
│   ├── tbl_02_price_quality_segments.png
│   ├── tbl_03_sweet_spots.png
│   ├── tbl_04_premium_countries.png
│   └── tbl_05_dominant_varieties.png
├── interactive/
│   └── wine_analyzer.html           # Browser-based interactive dashboard
├── report/
│   └── market_analysis_report.pdf   # Full strategic report delivered to client
├── .gitignore
├── LICENSE
└── README.md
```

## Tech Stack

| Layer | Tools |
|-------|-------|
| **Data Processing** | Python 3, pandas, numpy |
| **Database** | SQLite, normalized schema with 6 tables, FK constraints, indexes |
| **ETL** | Custom Python pipeline with validation and referential integrity checks |
| **Analysis** | R (dplyr, RSQLite), SQL CTEs, window functions, composite indexes |
| **Visualization** | ggplot2, gt, viridis, patchwork, scales, ggrepel |
| **Interactive** | Vanilla HTML/JS, Chart.js, PapaParse |

## Analysis Pipeline

```
Raw CSV (130K rows)
    │
    ▼
Exploratory Analysis (Python)
    │  ── Statistics, distributions, data quality assessment
    ▼
Relational Database (SQLite)
    │  ── 6 normalized tables, ETL with validation
    ▼
Advanced Analysis (R + SQL)
    │  ── CTEs, window functions, composite indexes
    │  ── 5 strategic questions answered
    ▼
Professional Visualizations (ggplot2 + gt)
    │  ── 5 figures + 5 tables at 300 DPI
    ▼
Strategic Report
    └── Portfolio recommendations, sourcing strategy, pricing tiers
```

## Five Strategic Questions Answered

1. **Where are the market opportunities?** — Identified niche country-variety combinations with high quality scores and low competition using a custom opportunity index.

2. **What is the price-quality relationship?** — Pearson correlation analysis across 4 price segments revealing that expensive ≠ better.

3. **Which countries offer the best value?** — Points-per-dollar index ranking 15 countries, with clear Southern Hemisphere advantage.

4. **How is premium production distributed?** — Geographic concentration analysis of 80+ point wines across price tiers.

5. **What varieties dominate each region?** — Window functions (ROW_NUMBER, PARTITION BY) to rank top 3 varieties per country.

## Sample Visualizations

### Price vs. Quality Correlation
> Scatter plot with 4 price segments, linear regression, and Pearson r = 0.458

### Sweet Spots by Country
> Bubble chart: x = avg price, y = avg quality, size = volume, color = value index

### Premium Distribution
> Stacked bar chart: top 10 countries by quality tier and price segment

## Interactive Dashboard

Open `interactive/wine_analyzer.html` in any browser. Upload the CSV and explore the data with dynamic charts powered by Chart.js and PapaParse. No server required.

## How to Run

### Python (Exploratory + ETL)
```bash
pip install pandas numpy
cd database
python etl_pipeline.py        # Builds SQLite DB from CSV
cd ../analysis
python exploratory_analysis.py
```

### R (Advanced Analysis)
```r
# Required packages
install.packages(c("RSQLite", "dplyr", "ggplot2", "scales",
                    "patchwork", "viridis", "ggrepel", "gt", "webshot2"))

# Run from analysis/ directory (needs database/vinos.db)
source("advanced_analysis.R")
```

## Dataset

Source: [WineEnthusiast Magazine](https://www.winemag.com/) professional reviews.

| Field | Description |
|-------|-------------|
| `country` | Country of origin |
| `points` | Quality score (80–100 scale) |
| `price` | Retail price in USD |
| `variety` | Grape variety |
| `description` | Taster's review text |
| `winery` | Producer name |
| `region_1` | Wine region |
| `taster_name` | Professional reviewer |

## Author

**Germán Falcioni** — AI & Data Strategy Consultant

- 🌐 [germanfalcioni.com](https://germanfalcioni.com)
- 💼 [LinkedIn](https://www.linkedin.com/in/germanfalcioni/)
- 📧 germanfalcioni512@gmail.com

## License

MIT License — see [LICENSE](LICENSE) for details.
