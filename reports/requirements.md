# Requirements: customer retention reporting

**Project:** E-commerce Customer Retention Analytics
**Author:** Ameer Yakoob M T
**Status:** delivered

---

## Why this document exists

The analysis in this repo answers a business question, but the README tells the story
backwards — findings first. This document is the other half: what was asked for before any
of it was built, written the way an analyst would capture it from the people who wanted it.

A note on honesty, since this is a portfolio project. Olist did not commission this work.
The data is their public Kaggle release, and the stakeholders below are the realistic
scenario the project was built against. The requirements, metric rules and acceptance
checks are real in the sense that the delivered work was held to them.

---

## Background

Olist is a Brazilian marketplace. Small shops sell through it, Olist lists their products
on the large Brazilian marketplaces and handles the orders.

Looking at 2016-2018 order history, two things stood out. Order volume stopped growing in
2018, settling at six to seven thousand orders a month after a Black Friday peak in
November 2017. And almost nobody bought twice: 97% of customers placed exactly one order.

A marketplace that has to buy every sale through acquisition, because nothing comes back on
its own, is expensive to run. Before spending on retention campaigns, the business wanted
to know what was actually driving people away.

## Who wanted this, and what for

| Role | What they need it for |
|---|---|
| Head of Operations | Where deliveries break their promises, and which regions to fix first |
| Customer Experience lead | Which orders are heading for a bad review, early enough to step in |
| Marketing | Which customers are worth a win-back offer, and which are not |
| Category manager | Whether what someone buys first changes whether they come back |

## The questions to answer

Numbered so the delivered work can be checked against them.

1. **Is the business still growing?** Orders and revenue over time, and whether growth came
   from more orders or bigger ones.
2. **How many customers come back, really?** A trustworthy return rate, not one inflated by
   counting technicalities.
3. **How often do deliveries miss the promised date, and where?**
4. **Do late deliveries actually damage reviews, or does it only look that way?**
5. **Does a bad experience stop someone coming back?** The assumption going in was yes.
6. **Does the first category someone buys from change whether they return?**
7. **Can a bad review be predicted before the customer leaves it?**
8. **Which customers are worth spending retention money on?**

## Scope

**In scope**

- Orders purchased January 2017 to August 2018. 2016 holds 266 orders in total, not enough
  to read a trend from.
- Delivered orders only for anything about delivery or reviews, since undelivered orders
  have no delivery date.
- Customers identified by `customer_unique_id`. The dataset issues a fresh `customer_id`
  per order, so counting on that would show a repeat rate of zero.

**Out of scope**

- Seller performance and commercial terms. The data has seller IDs but nothing about
  contracts or costs.
- Anything about profit. The data has what customers paid, not what anything cost.
- Review comment text. Most are blank, and the ones present are in Portuguese.
- Live or recent data. This is a historical snapshot and stops in August 2018.

## Metrics, and the rules behind them

Every number in the report follows these. They are repeated in the metric glossary in the
README and on the first sheet of the Excel report so the three never drift apart.

| Metric | Rule |
|---|---|
| Orders | Count of delivered orders. One order is one row, whatever it contained. |
| Revenue | Sum of what customers paid, freight included. Not profit. |
| Average order value | Revenue divided by orders. |
| Late order | Delivered after `order_estimated_delivery_date`, the date shown to the customer. |
| Late rate | Late orders as a share of delivered orders. |
| Delivery days | Days from purchase to the parcel reaching the customer. |
| Delay days | Days against the promised date. Negative means early. |
| Review score | The latest review on the order, 1 to 5. Orders without one are excluded from review averages only, never from order counts. |
| Bad review | A score of 1 or 2. |
| Repeat customer | A `customer_unique_id` with more than one delivered order. |
| Return rate | Share of customers who ordered again **on a later day**. The same-day rule is the important part: see the assumption below. |
| RFM segment | A customer group built from recency and spend, used to rank who is worth contacting. |

## Data sources

Nine tables from the public Olist dataset, loaded into MySQL. The reporting layer does not
read them directly. It reads two prepared tables:

- `orders_clean` — one row per order, 36 columns, built by the cleaning notebook.
- `customer_segments` — one row per customer, with RFM scores and segment labels.

Everything downstream reads those two, so the dashboard, the Excel report and the notebooks
cannot disagree about a number. That was a requirement, not a convenience: the earlier
version had the dashboard reading raw CSVs and it drifted from the notebooks within a week.

## What had to be delivered

**A dashboard** that answers questions 1 to 6 and 8 without anyone running code. Three
pages: a sales overview, a delivery and reviews page, and a customers page. Filtered to the
analysis scope by default, with the filters visible rather than hidden, so nobody
misreads the numbers as covering all time.

**A spreadsheet version** of the same figures, with the order-level data behind them, for
anyone who works in Excel and wants to slice it themselves.

**A written set of recommendations**, each one traceable to a specific finding, with a
rough estimate of what acting on it would be worth.

**A model** that scores orders for bad-review risk at delivery time, with an honest account
of how much better than guessing it is.

## Assumptions, and why each one was made

These matter more than the chart choices. Each changes the headline numbers.

**Same-day second orders are not returns.** 30% of "repeat" customers placed their second
order the same day as the first. That is one shopping trip split in two, not somebody
coming back. Counting only later-day returns moves the return rate from 3.0% to about 2.1%.
Any report quoting 3% is measuring order-splitting, not loyalty.

**Late is measured against the promise, not against distance.** A parcel taking 29 days to
reach the far north is not late if the customer was told 30 days. This is deliberate: the
business can control what it promises. It also means a high late rate points at bad
estimates as often as slow logistics, which turned out to be the case in Rio.

**One category per order.** Where an order has items from several categories, it is counted
under its main item's category. Roughly a tenth of orders are affected, so category figures
are indicative rather than exact.

**The latest review wins.** A few orders have more than one.

**166 orders show the carrier collecting before the purchase.** Recording errors. Flagged
rather than deleted, so the row counts still reconcile.

## How to tell whether it was delivered

1. Every question above is answered somewhere traceable.
2. Order counts reconcile across SQL, notebooks, dashboard and spreadsheet. All four say
   96,203 delivered orders in the analysis period.
3. Each finding has a statistical test behind it, with an effect size, not just a p-value.
   With 96,000 rows almost anything is significant, so size is what decides whether it
   matters.
4. Every recommendation names the finding it came from.
5. The cleaning rules are in tested code, not in a notebook cell someone can quietly edit.
6. Nothing claims more than the data supports. A historical snapshot from one marketplace
   cannot prove what would happen next, and the report says so.

## What was explicitly not promised

- A forecast. The recommendation estimates are illustrations of size, not predictions.
- Proof that any recommendation works. Each needs a small test first.
- Anything about Olist today. The data is seven years old.
