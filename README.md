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
| 3 | Statistical tests to check whether the patterns are real | Done |
| 4 | Customer segmentation (RFM + K-Means) | Done |
| 5 | Model to predict bad reviews, explained with SHAP | Done |
| 6 | Business recommendations | Done |
| 7 | Power BI dashboard connected to MySQL | Next |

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

### But bad experiences don't explain why people don't return

I expected unhappy customers to be the ones who never come back. The data mostly didn't support that. Customers whose first review was 1 star returned at about the same rate (2.9%) as those who gave 5 stars (3.1%), and the statistical test found no real link (p = 0.085). A late first delivery does lower the return rate a little, from 3.05% to 2.44%, but that's too small to explain why 97% never come back.

What a customer buys matters more. At first, home appliances looked like the best category for repeat customers (8.9%). When I checked the dates, though, 48 of its 60 "returning" customers had placed their second order on the same day as the first, so they weren't really coming back. Counting only people who returned on a later day, the categories that stand out are fashion bags and accessories (3.5%), furniture and decor (2.8%), sports and leisure (2.7%) and bed, bath and table (2.6%), against an average of 2.1%. These are the customers worth targeting with second-order offers.

![Repeat rate by category with confidence intervals](reports/figures/10_repeat_rate_by_category_ci.png)

### Late deliveries depend on where the order goes

The late rate barely changes between product categories, but it changes a lot between states. The north-east is late most often (Alagoas 24%, Maranhão 20%), and Rio de Janeiro has the most late orders overall because it's such a big market (13.5% late, about 1,660 orders). São Paulo, with 42% of all orders, is only 5.9% late.

![Late deliveries by state](reports/figures/06_late_by_state.png)

It isn't just distance. States in the far north wait 20 to 30 days but are rarely late, because Olist gives them generous estimates. The north-east gets much tighter estimates for similar delivery times. Rio and São Paulo get almost the same safety margin, but deliveries to Rio are far less predictable: the middle half of Rio orders spans 10.3 days against 6.1 in São Paulo. So Rio misses the promise twice as often (13.5% against 5.9%).

![Delivery times in Rio and São Paulo](reports/figures/11_delivery_time_rio_vs_sao_paulo.png)

### Smaller things worth knowing

- Three in four orders are paid by credit card, and 68% of card buyers split the payment into instalments. Payment method has no effect on reviews.
- People shop mostly on weekday afternoons. Saturday is the quietest day, while Sunday evenings are busy.

### Checking it all with statistics

A pattern in a chart can still be luck, so in Phase 3 I tested each finding. With 96,000 orders almost any difference comes out "significant", so I also looked at effect sizes to judge whether a difference actually matters.

| Question | Test | Result |
|---|---|---|
| Do late orders get lower reviews? | Mann-Whitney U | Yes, a large effect: 1.73 stars lower (95% CI 1.69 to 1.77) |
| Does a bad first review stop people coming back? | chi-square | No (p = 0.085) |
| Does a late first delivery stop people coming back? | two-proportion z-test | Yes, but slightly: 3.05% vs 2.44% |
| Does the repeat rate differ by category? | chi-square + Benjamini-Hochberg | Yes, but the effect is small (Cramér's V 0.06) |
| Are Rio's deliveries less predictable than São Paulo's? | Levene's test | Yes, about 1.7 times the spread |

### Grouping the customers

In Phase 4 I grouped customers two ways. RFM segments use simple rules based on how recently each customer bought and how much they spent. K-Means clustering finds groups on its own from six features, including reviews, late deliveries and instalments.

RFM shows where the money is. The biggest opportunity is a group I called **at-risk high spenders**: 15% of customers who spent a lot (median R$210) but haven't bought anything in over a year. They account for 27% of all revenue.

![RFM segments](reports/figures/12_rfm_segments.png)

K-Means picked up something RFM can't see. About 11% of customers gave very low reviews (1.8 stars on average) even though their order arrived on time, so something other than delivery went wrong. Office furniture buyers end up in this group 20% of the time, almost twice as often as anyone else, which fits the low reviews I'd already seen for that category. It also found a group of big-ticket instalment buyers: 14% of customers who bring in 32% of revenue and split their payment into about 8 instalments.

![Cluster profiles](reports/figures/14_cluster_profiles.png)

The notebook ends with a suggested action for each group, from win-back offers for at-risk high spenders to checking sellers and product listings for the unhappy-on-time group.

### Predicting bad reviews

In Phase 5 I built a model to flag orders likely to get a 1 or 2 star review, so customer service could step in first. I trained it on orders up to March 2018 and tested it on April to August 2018, the way it would be used in practice.

What the model is allowed to know makes the biggest difference. Using only information from the moment of purchase, it does only a bit better than guessing (ROC AUC 0.62). Once it also knows how the delivery went, it gets much better (ROC AUC 0.71). If Olist contacted the 10% of delivered orders the model is most worried about, it would reach 38% of the customers about to leave a bad review. That's nearly four times better than picking customers at random. XGBoost was only slightly better than logistic regression, because a few strong signals do most of the work.

SHAP confirmed that the delay matters most, and showed that most of the damage happens in the first week of lateness. Arriving early hardly helps compared with arriving on time.

![Effect of the delay on bad-review risk](reports/figures/18_shap_delay.png)

It also pointed to something I hadn't noticed before: orders with several items get far more bad reviews, even when they arrive on time (25% against 7.5% for single-item orders). When the items come from two different sellers, 46% of orders get a bad review. My guess is that these items arrive in separate parcels and customers review the order before everything has turned up. The review comments could confirm that.

The SQL behind the Phase 1 findings is in [`sql/02_business_analysis.sql`](sql/02_business_analysis.sql), with the results written under each query. The cleaning steps and the first nine charts are in [`notebooks/01_data_cleaning_eda.ipynb`](notebooks/01_data_cleaning_eda.ipynb), the tests are in [`notebooks/02_statistical_tests.ipynb`](notebooks/02_statistical_tests.ipynb), the segmentation is in [`notebooks/03_customer_segmentation.ipynb`](notebooks/03_customer_segmentation.ipynb), and the model is in [`notebooks/04_bad_review_model.ipynb`](notebooks/04_bad_review_model.ipynb).

## How the data was cleaned

The raw tables have several rows per order (one per item, per payment, per review), so I combined them into a single table with one row per order and 36 columns. The main decisions:

- Review comments are missing for most orders because writing one is optional. I left them empty and added a `has_comment` flag instead of filling in text.
- Missing delivery dates almost all belong to orders that were never delivered, so they aren't errors. Delivery analysis only uses delivered orders.
- When an order had more than one review, I kept the latest one.
- 166 orders show the carrier collecting the parcel before the customer bought it. These look like recording errors, so I flagged them instead of deleting them.
- Two product categories had no English name, so I translated them by hand. Products with no category are marked `unknown`.

The cleaning code is in [`src/cleaning.py`](src/cleaning.py) so the later phases use exactly the same rules, and it's covered by tests in [`tests/`](tests/).

## Tools

MySQL, Python (pandas, SQLAlchemy, SciPy, scikit-learn, XGBoost, SHAP, Matplotlib, Seaborn), Jupyter and Pytest so far. Power BI comes in at the end for the dashboard.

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
│   ├── cleaning.py        builds the clean one-row-per-order table
│   ├── stats.py           effect sizes and confidence intervals
│   ├── segmentation.py    customer table, RFM scores and cluster names
│   └── modeling.py        model features, time split and evaluation
├── notebooks/
│   ├── 01_data_cleaning_eda.ipynb
│   ├── 02_statistical_tests.ipynb
│   ├── 03_customer_segmentation.ipynb
│   ├── 04_bad_review_model.ipynb
│   └── 05_recommendation_estimates.ipynb
├── tests/
│   ├── test_cleaning.py
│   ├── test_stats.py
│   ├── test_segmentation.py
│   └── test_modeling.py
├── reports/
│   ├── recommendations.md   what I'd suggest to Olist, with the evidence
│   └── figures/             charts from the notebooks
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
5. Open `notebooks/01_data_cleaning_eda.ipynb` and run all cells. It saves the charts to `reports/figures/` and the clean table to `data/processed/`. Then run notebooks 02 to 05 in order. They all read that table.
6. Run the tests:
   ```powershell
   pytest
   ```

If you don't want to set up MySQL, the notebook can read the CSV files directly: set the environment variable `OLIST_SOURCE=csv` before starting Jupyter.

## Recommendations

The full write-up, with the evidence for each point, is in [`reports/recommendations.md`](reports/recommendations.md). In short:

1. **Set delivery promises from each region's real delivery times.** Basing each state's promise on how long past orders actually took would have cut late deliveries in 2018 from 9.4% to 5.7%, at the cost of promises about 3 days longer on average.
2. **Tell customers before an order goes late.** The risk of a bad review jumps as soon as the promised date passes, so an honest update a day or two before can prevent a lot of damage. This only needs the dates Olist already has.
3. **Look into multi-item and multi-seller orders.** They're 10% of orders but 21% of bad reviews, even when delivered on time. Split shipments are the likely cause, and the fixes would be cheap.
4. **Check the sellers behind unhappy on-time orders,** starting with office furniture, whose buyers are unhappy about twice as often as average.
5. **Aim win-back and second-order offers at the right people:** at-risk high spenders (15% of customers, 27% of revenue) and new home and lifestyle buyers, not everyone.

Late orders and multi-item orders together are only 17% of orders but cause about half of all bad reviews, so that's where I'd start.

The extra calculations behind these numbers are in [`notebooks/05_recommendation_estimates.ipynb`](notebooks/05_recommendation_estimates.ipynb).
