# Retail sales performance mini-lab — Week 05

A local, reproducible retail analytics project with an observed-only interactive dashboard and a separate synthetic linear-regression exercise.

## Prerequisites

- Python 3.12 (tested with 3.12.16)
- pandas, NumPy, Matplotlib and scikit-learn (see requirements.txt)
- Any modern browser for the generated HTML dashboard
- Optional: Node.js for the region-filter JavaScript smoke test

## Run in this order

Download and extract the folder, open it in VS Code and open a terminal in week-05.

```bash
python -m pip install -r requirements.txt
python report.py
python predict.py
# Optional dashboard filter smoke test:
node test_dashboard.js
```

On Windows, use `py` instead of `python` if needed. Open **Retail_Report.html** by double-clicking it or opening it in a browser. The report is interactive and self-contained; no server, web connection or notebook is needed after generation. Select North, South, West or All regions in the dropdown. The three cards and two charts respond together.

## Files and inputs

- Sales.csv: 48 fictional single-unit sales (sale ID, product ID, date, region, price in INR).
- Products.csv: four unique product rows (product ID, name, category).
- report.py: validation, many-to-one merge, measure checks, and Python dashboard generation.
- dashboard_template.html: HTML and JavaScript report template (open Retail_Report.html instead).
- Retail_Report.html: generated one-page interactive sales report.
- predict.py: separate reproducible regression experiment; generates its own 120-row dataset.
- report.md: complete explanation of stages, results and limitations.
- requirements.txt: tested Python dependency versions.
- test_dashboard.js: optional region-filter smoke test; no npm packages required.
- outputs/: stage evidence, observed summaries, test predictions, split membership and sample output.

The sales grain is one row per individual single-unit sale between January and April 2026. Revenue equals sum(price); price is the sale price in INR. Field types and key rules are documented in report.md. Both CSVs were generated locally.

## Key observations

- Total observed synthetic revenue is INR 35,400 across 48 sales, averaging INR 737.50 per sale.
- Electronics generates INR 26,040; April revenue is INR 9,210 versus INR 8,490 in January.
- Separate regression: an 80/20 split gives held-out MAE INR 286.08 against baseline INR 1,493.33.

## Limitations and Power BI status

This uses the clearly labeled Python alternative allowed in the assignment, not a PBIX. The data model, KPIs, charts and region filter are implemented locally, not in Power BI or DAX. A date dimension and monthly matrix (optional extension) were not implemented. The dashboard displays only observed fictional sales. Regression targets are synthetic and intentionally approximately linear; this cannot establish causal relationships, real forecast accuracy or actual demand. No real personal data, passwords, paid cloud service or commercial dataset is used.

## GitHub submission

Upload the entire extracted week-05 folder, including outputs. Suggested commit message: Add Week 05 retail sales performance mini-lab.
