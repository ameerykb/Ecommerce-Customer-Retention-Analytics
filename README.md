<div align="center">

# 🛒 E-commerce Customer Retention Analytics

### SQL analysis · statistical testing · RFM & K-Means segmentation · bad-review model with SHAP · Power BI dashboard

Why do **97% of customers never come back**? An end-to-end analysis of **~100,000 real orders** from Olist, a Brazilian online marketplace, turned into **five evidence-backed recommendations** and a **three-page Power BI dashboard**.

📊 **[Dashboard (PDF)](dashboard/customer_retention_dashboard.pdf)** &nbsp;·&nbsp; 💡 **[Recommendations](reports/recommendations.md)** &nbsp;·&nbsp; 🗄️ **[SQL analysis](sql/02_business_analysis.sql)** &nbsp;·&nbsp; 📓 **[Notebooks](notebooks/)** &nbsp;·&nbsp; 📗 **[Excel report](reports/olist_summary_report.xlsx)** &nbsp;·&nbsp; 📋 **[Requirements](reports/requirements.md)**

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8-4479A1?style=for-the-badge&logo=mysql&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-Data%20Analysis-150458?style=for-the-badge&logo=pandas&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-Statistics-8CAAE6?style=for-the-badge&logo=scipy&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-K--Means-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-Classifier-006400?style=for-the-badge)
![SHAP](https://img.shields.io/badge/SHAP-Explainability-FF0D57?style=for-the-badge)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebooks-F37626?style=for-the-badge&logo=jupyter&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-29%20tests-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**[TL;DR](#-tldr) · [Dashboard](#-dashboard) · [Excel report](#-excel-report) · [What the numbers mean](#-what-the-numbers-mean) · [Findings](#-what-i-found) · [Statistics](#-checking-it-with-statistics) · [Segments](#-customer-segments) · [Model](#-predicting-bad-reviews) · [Recommendations](#-recommendations) · [Getting started](#-getting-started)**

</div>

---

## ⚡ TL;DR

- **Context:** [Olist](https://olist.com/) is a Brazilian e-commerce company. Small shops sell through it, and Olist lists their products on the big online marketplaces in Brazil and handles the orders.
- **Question:** almost nobody buys from Olist twice. Why, and what could Olist do about it?
- **Data:** the public dataset Olist released on Kaggle: ~100k real orders from 2016 to 2018 across 9 linked tables (customers, orders, items, payments, reviews, products, sellers), loaded into **MySQL** and analysed from January 2017 to August 2018.
- **Retention:** only **3%** of customers ordered again, and about **2.1%** once same-day split orders are removed. Growth stalled in 2018 at roughly 6,000-7,000 orders a month.
- **Biggest driver of bad reviews:** late delivery. Reviews fall from **4.3★** for early orders to **1.7★** for orders more than a week late (a large effect, confirmed with a Mann-Whitney test).
- **Surprise:** a bad first review does **not** predict whether someone comes back (p = 0.085). What they buy matters more, and the category that looked best for repeat customers (home appliances) turned out to be mostly same-day split orders.
- **Segments:** "at-risk high spenders" are **15% of customers but 27% of revenue**. K-Means also found **11% of customers who were unhappy even though their delivery was on time**, with office furniture buyers there twice as often.
- **Model:** XGBoost flags bad reviews at delivery time with **ROC AUC 0.71**. Checking the riskiest 10% of orders catches **38%** of bad reviews, nearly 4× better than random. SHAP shows the first week of lateness does most of the damage.
- **Output:** five recommendations, a Power BI dashboard, and **29 passing tests** for the reusable code.

<div align="center">

| 📦 Orders analysed | 🔁 Real return rate | ⏰ Late deliveries | ⭐ Review: on time vs late | 🎯 Bad reviews caught (top 10%) |
|:---:|:---:|:---:|:---:|:---:|
| **96,203** | **~2.1%** | **8.1%** | **4.29★ vs 2.57★** | **38%** |

</div>

> **Scope:** this is historical data from one marketplace (2016-2018). The numbers describe this dataset, and the recommendations are ideas to test, not proven results.

## 🗺️ How I worked

| Phase | What I did | Where |
|:---:|---|---|
| 1 | Loaded the 9 tables into MySQL and answered business questions with SQL (joins, CTEs, window functions) | [`sql/`](sql/) |
| 2 | Cleaned the data, built one row per order, explored it with charts | [`01_data_cleaning_eda`](notebooks/01_data_cleaning_eda.ipynb) |
| 3 | Tested whether the patterns are real, with effect sizes | [`02_statistical_tests`](notebooks/02_statistical_tests.ipynb) |
| 4 | Grouped customers with RFM rules and K-Means | [`03_customer_segmentation`](notebooks/03_customer_segmentation.ipynb) |
| 5 | Built a model to predict bad reviews, explained with SHAP | [`04_bad_review_model`](notebooks/04_bad_review_model.ipynb) |
| 6 | Turned everything into business recommendations | [`recommendations.md`](reports/recommendations.md) |
| 7 | Built a Power BI dashboard | [`dashboard/`](dashboard/) |
| 8 | Wrote down the brief the work was built against | [`requirements.md`](reports/requirements.md) |
| 9 | Put the same figures into a spreadsheet for people who work in Excel | [`olist_summary_report.xlsx`](reports/olist_summary_report.xlsx) |

## 📊 Dashboard

A three-page Power BI report, so the main numbers can be explored without running any code. It reads the cleaned files the notebooks produce (`orders_clean.parquet` and `customer_segments.csv`), so it uses exactly the same cleaning rules and matches the notebooks.

**Sales overview**: orders, revenue, average order value and review score with growth against last year, orders per month, the top 10 categories by revenue, and three key insights.

![Sales overview page](dashboard/page1_sales_overview.png)

**Delivery & reviews**: on-time delivery and positive-review rates, average delivery time, a map and a bar chart of late deliveries by state, and how the average review falls as the delay grows.

![Delivery and reviews page](dashboard/page2_delivery_reviews.png)

**Customers**: the repeat-buyer rate against a 5% goal, the RFM segments with each segment's share of customers next to its share of revenue, and a summary of the six K-Means clusters.

![Customers page](dashboard/page3_customers.png)

<details>
<summary><strong>🛠️ How the dashboard is built</strong></summary>

- Two tables: `orders_clean` (one row per order) and `customer_segments` (one row per customer), linked one-to-many on `customer_unique_id`.
- Report-level filters keep the same scope as the analysis: delivered orders, bought between January 2017 and August 2018.
- DAX measures for orders, revenue, late %, bad-review %, return rate and segment shares (using `ALLSELECTED` so the shares work for both segments and clusters).
- A custom colour theme ([`olist_theme.json`](dashboard/olist_theme.json)). Charts go from light blue to navy, so darker bars mean bigger numbers; the state map uses coral, where darker means more late deliveries.
- The KPI cards on the first page compare Jan–Aug 2018 with the same months of 2017 (green for up, red for down) and show a small monthly trend line.

Files: [`customer_retention_dashboard.pbix`](dashboard/customer_retention_dashboard.pbix) (Power BI Desktop) and [`customer_retention_dashboard.pdf`](dashboard/customer_retention_dashboard.pdf).

</details>

## 📗 Excel report

Not everyone who needs these numbers wants to open Power BI, so the same figures are in a
spreadsheet: [`reports/olist_summary_report.xlsx`](reports/olist_summary_report.xlsx).

It has a monthly summary, a breakdown by state, the customer segments, and the 96,203
delivered orders behind all of it on their own sheet. Every figure on the summary sheets is
a live formula over that order sheet rather than a pasted value, so filtering or correcting
the data moves the totals with it. The state sheet is shaded by late rate, which puts Rio
next to the north-east straight away.

## 📖 What the numbers mean

Short definitions, because "return rate" and "late" can each be measured several ways and
the choice changes the headline.

| Term | What it means here |
|---|---|
| **Orders** | Delivered orders. One order is one row, however many items it held. |
| **Revenue** | What customers paid, freight included. Not profit — the data has no costs. |
| **Average order value** | Revenue divided by orders. |
| **Late order** | Arrived after the date the customer was promised, not after some fixed number of days. A 29-day delivery to the far north isn't late if the promise was 30. |
| **Late rate** | Late orders as a share of delivered orders. |
| **Delay days** | Days against the promised date. Negative means it arrived early. |
| **Review score** | The latest review on the order, 1 to 5. Optional, so orders without one are left out of review averages but still counted as orders. |
| **Bad review** | 1 or 2 stars. |
| **Repeat customer** | A person with more than one delivered order, counted on `customer_unique_id`. The dataset gives a new `customer_id` for every order, so counting on that would show nobody ever returning. |
| **Return rate** | Customers who ordered again **on a later day**. Including same-day second orders would say 3.0%; those are mostly one basket split in two, so the figure here is about 2.1%. |
| **Recency / Frequency / Monetary** | Days since last order, number of orders, total spend. The three inputs to the segments. |
| **At-risk high spender** | Spent well, hasn't bought in over a year. 15% of customers, 27% of revenue — the group worth chasing. |

The same definitions are in [`requirements.md`](reports/requirements.md) and on the first
sheet of the Excel report, so the three can't quietly drift apart.

## 🔍 What I found

### 📉 Growth stopped in 2018

Orders grew steadily through 2017 and peaked in November 2017 (7,288 orders, Black Friday). After that they stayed flat at around 6,100 to 7,100 a month. The first eight months of 2018 still had 2.4 times the orders of the same months in 2017, but the growth itself had stopped. Customers spent about the same per order the whole time (median R$105), so the business grew by getting more orders, not bigger ones.

![Orders and revenue per month](reports/figures/01_monthly_orders_revenue.png)

### 🔁 Almost nobody comes back

Out of about 93,000 customers, 97% placed only one order and only 3% ordered again. When I looked at the gap between first and second orders, 30% of these "repeat" customers had ordered again on the same day. That looks like one shopping trip split into two orders rather than someone coming back. Leaving those out, the real return rate is closer to **2.1%**.

### ⏰ Late deliveries ruin reviews

About 8% of delivered orders arrive after the date Olist promised, and reviews drop steadily the later an order is:

| Delivery | Average review |
|---|:---:|
| 7+ days early | 4.32★ |
| 0-7 days early | 4.20★ |
| 1-3 days late | 3.77★ |
| 4-7 days late | 2.32★ |
| 8+ days late | ~1.7★ |

Almost half of late orders (46%) get a 1-star review, compared with under 7% of on-time ones.

![Average review by delivery delay](reports/figures/04_review_by_delay.png)

### 🤔 But bad experiences don't explain why people don't return

I expected unhappy customers to be the ones who never come back. The data mostly didn't support that. Customers whose first review was 1 star returned at about the same rate (2.9%) as those who gave 5 stars (3.1%). A late first delivery does lower the return rate a little, from 3.05% to 2.44%, but that's far too small to explain why 97% never return.

What a customer buys matters more. At first, home appliances looked like the best category for repeat customers (8.9%). When I checked the dates, though, 48 of its 60 "returning" customers had placed their second order on the same day as the first. Counting only people who came back on a later day, the categories that stand out are fashion bags and accessories (3.5%), furniture and decor (2.8%), sports and leisure (2.7%) and bed, bath and table (2.6%), against an average of 2.1%.

![Repeat rate by category with confidence intervals](reports/figures/10_repeat_rate_by_category_ci.png)

### 🗺️ Late deliveries depend on where the order goes

The late rate barely changes between product categories, but it changes a lot between states. The north-east is late most often (Alagoas 24%, Maranhão 20%), and Rio de Janeiro has the most late orders overall because it's such a big market (13.5% late, about 1,660 orders). São Paulo, with 42% of all orders, is only 5.9% late.

It isn't just distance. States in the far north wait 20 to 30 days but are rarely late, because Olist gives them generous estimates. The north-east gets much tighter estimates for similar delivery times. Rio and São Paulo get almost the same safety margin, but deliveries to Rio are far less predictable (the middle half of Rio orders spans 10.3 days against 6.1 in São Paulo), so Rio misses the promise twice as often.

![Late deliveries by state](reports/figures/06_late_by_state.png)

<details>
<summary><strong>📌 Smaller things worth knowing</strong></summary>

- Three in four orders are paid by credit card, and 68% of card buyers split the payment into instalments. Payment method has no effect on reviews.
- People shop mostly on weekday afternoons. Saturday is the quietest day, while Sunday evenings are busy.
- Revenue is spread across many categories: the biggest, health and beauty, brings in only 9%.

![Delivery times in Rio and São Paulo](reports/figures/11_delivery_time_rio_vs_sao_paulo.png)

</details>

## 🧪 Checking it with statistics

A pattern in a chart can still be luck, so I tested each finding. With 96,000 orders almost any difference comes out "significant", so I also looked at effect sizes to judge whether a difference actually matters.

| Question | Test | Result |
|---|---|---|
| Do late orders get lower reviews? | Mann-Whitney U | ✅ Yes, a large effect: 1.73 stars lower (95% CI 1.69 to 1.77) |
| Does a bad first review stop people coming back? | Chi-square | ❌ No (p = 0.085) |
| Does a late first delivery stop people coming back? | Two-proportion z-test | ✅ Yes, but slightly: 3.05% vs 2.44% |
| Does the repeat rate differ by category? | Chi-square + Benjamini-Hochberg | ✅ Yes, but the effect is small (Cramér's V 0.06) |
| Are Rio's deliveries less predictable than São Paulo's? | Levene's test | ✅ Yes, about 1.7 times the spread |

## 👥 Customer segments

I grouped customers two ways. **RFM segments** use simple rules based on how recently each customer bought and how much they spent. **K-Means** finds groups on its own from six features, including reviews, late deliveries and instalments.

RFM shows where the money is. The biggest opportunity is a group I called **at-risk high spenders**: 15% of customers who spent a lot (median R$210) but haven't bought anything in over a year. They account for 27% of all revenue.

![RFM segments](reports/figures/12_rfm_segments.png)

K-Means picked up something RFM can't see. About 11% of customers gave very low reviews (1.8 stars on average) even though their order arrived on time, so something other than delivery went wrong. Office furniture buyers end up in this group 20% of the time, almost twice as often as anyone else. It also found **big-ticket instalment buyers**: 14% of customers who bring in 32% of revenue and split their payment into about 8 instalments.

![Cluster profiles](reports/figures/14_cluster_profiles.png)

## 🤖 Predicting bad reviews

I built a model to flag orders likely to get a 1 or 2 star review, so customer service could step in first. It's trained on orders up to March 2018 and tested on April to August 2018, the way it would be used in practice.

| Model | Information used | ROC AUC | PR AUC | Bad reviews caught in top 10% |
|---|---|:---:|:---:|:---:|
| Baseline | nothing | 0.50 | 0.10 | 10% |
| Logistic regression | at purchase | 0.62 | 0.19 | 21% |
| XGBoost | at purchase | 0.62 | 0.19 | 24% |
| Logistic regression | at delivery | 0.70 | 0.29 | 34% |
| 🥇 **XGBoost** | **at delivery** | **0.71** | **0.35** | **38%** |

What the model is allowed to know matters far more than which model I use. At purchase it does only a bit better than guessing. Once it knows how the delivery went, contacting the riskiest 10% of orders would reach 38% of the customers about to leave a bad review. XGBoost is only slightly better than logistic regression, because a few strong signals do most of the work.

SHAP shows that the delay matters most, and that most of the damage happens in the first week of lateness. Arriving early hardly helps compared with arriving on time.

![Effect of the delay on bad-review risk](reports/figures/18_shap_delay.png)

It also pointed to something I hadn't noticed: **orders with several items get far more bad reviews, even when they arrive on time** (25% against 7.5% for single-item orders). When the items come from two different sellers, 46% get a bad review. My guess is that the items arrive in separate parcels and customers review the order before everything has turned up.

## 💡 Recommendations

The full write-up, with the evidence for each point, is in [`reports/recommendations.md`](reports/recommendations.md). In short:

| # | Recommendation | Why |
|:---:|---|---|
| 1 | **Set delivery promises from each region's real delivery times** | Would have cut late deliveries in 2018 from 9.4% to 5.7%, with promises about 3 days longer on average |
| 2 | **Tell customers before an order goes late** | The risk of a bad review jumps as soon as the promised date passes. Only needs the dates Olist already has |
| 3 | **Look into multi-item and multi-seller orders** | 10% of orders but 21% of bad reviews, even when on time. Split shipments are the likely cause |
| 4 | **Check the sellers behind unhappy on-time orders** | Starting with office furniture, whose buyers are unhappy about twice as often |
| 5 | **Aim win-back offers at the right people** | At-risk high spenders (27% of revenue) and new home & lifestyle buyers, not everyone |

Late orders and multi-item orders together are only 17% of orders but cause about **half of all bad reviews**, so that's where I'd start.

## 🧹 How the data was cleaned

The raw tables have several rows per order (one per item, per payment, per review), so I combined them into a single table with one row per order and 36 columns. The main decisions:

- Review comments are missing for most orders because writing one is optional. I left them empty and added a `has_comment` flag instead of filling in text.
- Missing delivery dates almost all belong to orders that were never delivered, so they aren't errors. Delivery analysis only uses delivered orders.
- When an order had more than one review, I kept the latest one.
- 166 orders show the carrier collecting the parcel before the customer bought it. These look like recording errors, so I flagged them instead of deleting them.
- Two product categories had no English name, so I translated them by hand. Products with no category are marked `unknown`.

The cleaning code is in [`src/cleaning.py`](src/cleaning.py), so every later step uses exactly the same rules, and it's covered by tests.

## 🧰 Technology stack

| Layer | Technologies |
|---|---|
| Database & SQL | MySQL 8 (joins, subqueries, CTEs, window functions), SQLAlchemy, PyMySQL |
| Data & features | pandas, NumPy, Parquet |
| Statistics | SciPy (Mann-Whitney U, chi-square, z-tests, Levene), effect sizes, Wilson intervals, Benjamini-Hochberg |
| Segmentation | RFM scoring, scikit-learn (StandardScaler, K-Means, silhouette) |
| Modelling | scikit-learn (logistic regression), XGBoost, SHAP |
| Visualisation | Matplotlib, Seaborn, Power BI (DAX, custom theme) |
| Reporting | Excel workbook with live SUMIF / COUNTIF / AVERAGEIFS formulas, conditional formatting and charts (openpyxl) |
| Quality | Pytest (29 tests), reusable modules in `src/` |

## 🗂️ Project structure

```
olist-customer-analytics/
├── data/
│   ├── raw/                Kaggle CSVs (not in Git)
│   └── processed/          cleaned order and customer tables (not in Git)
├── sql/
│   ├── 01_schema.sql               MySQL tables and keys
│   └── 02_business_analysis.sql    business questions and results
├── src/
│   ├── load_to_mysql.py    loads the CSVs into MySQL
│   ├── data.py             reads the tables into pandas
│   ├── cleaning.py         builds the clean one-row-per-order table
│   ├── stats.py            effect sizes and confidence intervals
│   ├── segmentation.py     customer table, RFM scores and cluster names
│   └── modeling.py         model features, time split and evaluation
├── notebooks/
│   ├── 01_data_cleaning_eda.ipynb
│   ├── 02_statistical_tests.ipynb
│   ├── 03_customer_segmentation.ipynb
│   ├── 04_bad_review_model.ipynb
│   └── 05_recommendation_estimates.ipynb
├── tests/                  29 tests for the code in src/
├── reports/
│   ├── requirements.md             the brief: questions, scope, metric rules
│   ├── recommendations.md          what I'd suggest to Olist, with the evidence
│   ├── olist_summary_report.xlsx   Excel version of the summary figures
│   └── figures/                    charts from the notebooks
└── dashboard/
    ├── customer_retention_dashboard.pbix   Power BI report
    ├── customer_retention_dashboard.pdf    PDF export of the report
    ├── olist_theme.json                    colour theme
    └── page1-3_*.png                       dashboard screenshots
```

## ⚡ Getting started

You'll need Python 3.11 and MySQL 8.

1. Set up the environment:
   ```powershell
   py -3.11 -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) from Kaggle and put the 9 CSV files in `data/raw/`.
3. Copy `.env.example` to `.env` and fill in your MySQL password.
4. Load everything into MySQL:
   ```powershell
   python src/load_to_mysql.py
   ```
5. Run the notebooks in order, starting with `01_data_cleaning_eda.ipynb`. It saves the charts to `reports/figures/` and the clean tables to `data/processed/`, which notebooks 02 to 05 read.

If you don't want to set up MySQL, the notebooks can read the CSV files directly: set the environment variable `OLIST_SOURCE=csv` before starting Jupyter.

To open the dashboard, run the notebooks first so `data/processed/` exists, then open `dashboard/customer_retention_dashboard.pbix` in Power BI Desktop. If your project folder is somewhere else, update the two file paths under **Transform data → Data source settings**.

## ✅ Testing

```powershell
pytest
```

29 tests cover the cleaning rules (one row per order, latest review, late flag, analysis period, repeat customers), the statistics helpers (Wilson intervals, z-test, Cramér's V, rank-biserial), RFM scoring and cluster naming, and the model helpers (feature table, time split, top-10% capture).

## 🔐 Limitations

- **One marketplace, 2016-2018.** The exact numbers may not hold for other businesses or for Olist today.
- **Some explanations are educated guesses.** Split shipments and problems with furniture sellers fit the data, but the review comments would need to be read to confirm them.
- **The recommendation estimates are rough.** The delivery-promise test only uses the customer's state, and the win-back figures are illustrations, not forecasts. Each idea should be tested on a small scale (an A/B test) first.
- **"Came back on a later day" can be defined in slightly different ways**, which moves the real return rate between about 2.1% and 2.2%.
- **Data and licence:** the code in this repo is under the [MIT License](LICENSE). The data is not: the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) belongs to Olist and is published on Kaggle under its own licence. The raw CSV files aren't included here, but the Power BI file contains a cleaned copy of the data, so the same Kaggle licence applies to that data.

## 👤 Author

**Ameer Yakoob M T**
B.E. Artificial Intelligence & Data Science · Python · SQL · Machine Learning · Power BI

[![GitHub](https://img.shields.io/badge/GitHub-ameerykb-181717?style=flat-square&logo=github)](https://github.com/ameerykb)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Profile-0A66C2?style=flat-square&logo=linkedin)](https://www.linkedin.com/in/ameer-yakoob-m-t-1b2194287/)
[![Portfolio](https://img.shields.io/badge/Portfolio-Website-00C7B7?style=flat-square)](https://ameeryakoob.netlify.app/)

---

<div align="center"><sub>Built as a data science portfolio project · MIT License</sub></div>
