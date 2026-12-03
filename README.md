# Olist Customer Retention & Experience Analytics

**Business question:** Why don't customers come back, and what can the business do about it?

An end-to-end data science project on the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce): about 100k real orders (2016–2018) across 9 related tables.

> Status: 🚧 in progress

## Project phases

| Phase | What | Status |
|---|---|---|
| 1 | MySQL setup and SQL business analysis (joins, subqueries, CTEs, window functions) | ✅ |
| 2 | Data cleaning and EDA | ⏳ |
| 3 | Statistical testing (e.g. do late deliveries lower review scores?) | ⏳ |
| 4 | Customer segmentation (RFM + K-Means) | ⏳ |
| 5 | Predictive model (late delivery / bad review) with SHAP explanations | ⏳ |
| 6 | Business insights and recommendations | ⏳ |
| 7 | Power BI dashboard (connected to MySQL) | ⏳ |

## Tech stack

MySQL · Python · pandas · SQLAlchemy · SciPy · statsmodels · scikit-learn · XGBoost · SHAP · Matplotlib/Seaborn/Plotly · Power BI · Pytest

## Project structure

```
olist-customer-analytics/
├── data/
│   ├── raw/          # original Kaggle CSVs (not in Git)
│   └── processed/    # cleaned data (not in Git)
├── sql/              # schema + analysis queries
├── notebooks/        # EDA and statistics notebooks
├── src/              # reusable Python code
├── reports/figures/  # saved charts
├── tests/
└── dashboard/        # Power BI report (.pbix, screenshots, PDF export)
```

## How to run

1. Create the environment (Python 3.11):
   ```powershell
   py -3.11 -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Download the dataset from Kaggle and extract the 9 CSVs into `data/raw/`.
3. Copy `.env.example` to `.env` and add your MySQL password.
4. Load the data into MySQL:
   ```powershell
   python src/load_to_mysql.py
   ```

## Key findings

### Phase 1: SQL business analysis
All queries and results: [`sql/02_business_analysis.sql`](sql/02_business_analysis.sql). Analysis period: Jan 2017 – Aug 2018 (2016 has too few orders).

1. **Growth stalled in 2018.** Orders peaked in Nov 2017 (7,289, likely Black Friday). Jan–Aug 2018 had ~2.4× the orders of Jan–Aug 2017, but within 2018 volume flattened at ~6,000–7,000 orders/month. Revenue per order stayed around R$155–160.
2. **Almost nobody comes back.** Of 93,358 customers, 97.0% bought once; only 3.0% bought again. Repeat customers produce ~6% of delivered orders.
3. **Late deliveries hurt reviews.** ~8% of delivered orders arrive after the promised date; they average **2.57★ vs 4.29★** for on-time orders.
4. **…but a bad first review does not explain churn.** The repeat rate is ~3% whatever the first review was (2.78%–3.08% across 1★–5★), so the original hypothesis "bad experience → customer never returns" is not supported.
5. **Product category matters more.** Repeat rate ranges from 1.66% (electronics) to 8.88% (home appliances, small sample). Home & lifestyle buyers (furniture/decor, bed & bath, fashion accessories) return more than buyers of one-time purchases (electronics, musical instruments, consoles, luggage).
6. **Late deliveries come from wrong estimates, not just distance.** North-east states (AL 23.9%, MA 19.7%) and Rio de Janeiro (13.5%, ~1,660 late orders) are late most often, while far-north states with longer promised dates are rarely late. São Paulo (~42% of orders) is fastest at 8.7 days and 5.9% late.

## Recommendations

_Coming soon._
