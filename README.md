# Olist Customer Retention & Experience Analytics

Olist is a Brazilian marketplace that connects small shops to bigger online stores. Its public dataset has about 100,000 real orders from 2016 to 2018, spread over 9 linked tables (customers, orders, items, payments, reviews, products, sellers and so on).

When I first looked at the data, one number stood out: almost nobody buys from Olist twice. So the question behind this project is simple:

**Why don't customers come back, and what could Olist do about it?**

I'm working through it in phases, from SQL analysis to statistics, segmentation, a predictive model and a Power BI dashboard. This README gets updated as each phase is finished.

Dataset: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (Kaggle)

## Progress

| Phase | What I'm doing | Status |
|---|---|---|
| 1 | Load the data into MySQL and answer business questions with SQL | Done |
| 2 | Clean the data, build one row per order, explore it with charts | Done |
| 3 | Statistical tests to check whether the patterns are real | Next |
| 4 | Customer segmentation (RFM + K-Means) | Not started |
| 5 | Model to predict late deliveries / bad reviews, explained with SHAP | Not started |
| 6 | Business recommendations | Not started |
| 7 | Power BI dashboard connected to MySQL | Not started |

## What I've found so far

The analysis covers January 2017 to August 2018. 2016 has only a few hundred orders and the last weeks of 2018 are almost empty, so I left them out of the trends.

### Growth stopped in 2018

Orders grew steadily through 2017 and peaked in November 2017 (7,288 orders, Black Friday). After that they stayed flat at around 6,100 to 7,100 orders a month. The first eight months of 2018 still had 2.4 times the orders of the same months in 2017, but the growth itself had stopped. Customers spend about the same per order the whole time (median R$105), so the business grew by getting more orders, not bigger ones.

![Orders and revenue per month](reports/figures/01_monthly_orders_revenue.png)

### Almost nobody comes back

Out of about 93,000 customers, 97% placed only one order. Only 3% ordered again.

When I looked at the gap between first and second orders, 30% of these "repeat" customers had ordered again on the same day. That looks like one shopping trip split into two orders rather than someone coming back. Leaving those out, the real return rate is closer to **2.1%**.

### Late deliveries ruin reviews

About 8% of delivered orders arrive after the date Olist promised. Reviews drop steadily the later an order is:

- delivered early: around 4.2 to 4.3 stars
- 1 to 3 days late: 3.8 stars
- 4 to 7 days late: 2.3 stars
- more than a week late: about 1.7 stars

Almost half of late orders (46%) get a 1-star review, compared with under 7% of on-time ones.

![Average review by delivery delay](reports/figures/04_review_by_delay.png)

### But bad reviews don't explain why people don't return

I expected unhappy customers to be the ones who never come back. The data didn't support that: customers whose first review was 1 star returned at about the same rate (3.0%) as those who gave 5 stars (3.1%). Delivery problems clearly hurt satisfaction, but low retention seems to have other causes.

What a customer buys matters more. People whose first order was home-related (appliances, furniture and decor, bed and bath) came back more often, up to 8.9% for home appliances, though that group is small. Buyers of one-off items like electronics, musical instruments or consoles rarely came back (under 2%).

### Late deliveries depend on where the order goes

The late rate barely changes between product categories, but it changes a lot between states. The north-east is late most often (Alagoas 24%, Maranhão 20%), and Rio de Janeiro has the most late orders overall because it's such a big market (13.5% late, about 1,660 orders). São Paulo, with 42% of all orders, is only 5.9% late.

![Late deliveries by state](reports/figures/06_late_by_state.png)

It isn't just distance. States in the far north wait 20 to 30 days but are rarely late, because Olist gives them generous estimates. The north-east gets much tighter estimates for similar delivery times. Rio and São Paulo get almost the same safety margin, but deliveries to Rio are far less predictable (spread of 11.5 days against 6.7 in São Paulo), so Rio misses the promise twice as often.

### Smaller things worth knowing

- Three in four orders are paid by credit card, and 68% of card buyers split the payment into instalments. Payment method has no effect on reviews.
- People shop mostly on weekday afternoons. Saturday is the quietest day, while Sunday evenings are busy.

The SQL behind the Phase 1 findings is in [`sql/02_business_analysis.sql`](sql/02_business_analysis.sql), with the results written under each query. The cleaning steps and all nine charts are in [`notebooks/01_data_cleaning_eda.ipynb`](notebooks/01_data_cleaning_eda.ipynb).

## How the data was cleaned

The raw tables have several rows per order (one per item, per payment, per review), so I combined them into a single table with one row per order and 36 columns. The main decisions:

- Review comments are missing for most orders because writing one is optional. I left them empty and added a `has_comment` flag instead of filling in text.
- Missing delivery dates almost all belong to orders that were never delivered, so they aren't errors. Delivery analysis only uses delivered orders.
- When an order had more than one review, I kept the latest one.
- 166 orders show the carrier collecting the parcel before the customer bought it. These look like recording errors, so I flagged them instead of deleting them.
- Two product categories had no English name, so I translated them by hand. Products with no category are marked `unknown`.

The cleaning code is in [`src/cleaning.py`](src/cleaning.py) so the later phases use exactly the same rules, and it's covered by tests in [`tests/`](tests/).

## Tools

MySQL, Python (pandas, SQLAlchemy, Matplotlib, Seaborn), Jupyter and Pytest so far. Later phases will add SciPy and statsmodels for statistics, scikit-learn, XGBoost and SHAP for modelling, and Power BI for the dashboard.

## Project structure

```
olist-customer-analytics/
├── data/
│   ├── raw/            Kaggle CSVs (not in Git)
│   └── processed/      cleaned order table (not in Git)
├── sql/
│   ├── 01_schema.sql              MySQL tables and keys
│   └── 02_business_analysis.sql   business questions and results
├── src/
│   ├── load_to_mysql.py   loads the CSVs into MySQL
│   ├── data.py            reads the tables into pandas
│   └── cleaning.py        builds the clean one-row-per-order table
├── notebooks/
│   └── 01_data_cleaning_eda.ipynb
├── tests/
│   └── test_cleaning.py
├── reports/figures/     charts from the notebooks
└── dashboard/           Power BI report (coming later)
```

## Running it yourself

You'll need Python 3.11 and MySQL 8.

1. Set up the environment:
   ```powershell
   py -3.11 -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Download the dataset from Kaggle and put the 9 CSV files in `data/raw/`.
3. Copy `.env.example` to `.env` and fill in your MySQL password.
4. Load everything into MySQL:
   ```powershell
   python src/load_to_mysql.py
   ```
5. Open `notebooks/01_data_cleaning_eda.ipynb` and run all cells. It saves the charts to `reports/figures/` and the clean table to `data/processed/`.
6. Run the tests:
   ```powershell
   pytest
   ```

If you don't want to set up MySQL, the notebook can read the CSV files directly: set the environment variable `OLIST_SOURCE=csv` before starting Jupyter.

## Recommendations

These will be written up properly in Phase 6, once the statistical tests are done.
