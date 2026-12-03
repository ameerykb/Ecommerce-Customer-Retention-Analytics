# Recommendations for Olist

This is a summary of what I'd suggest to Olist after working through the data, from the SQL analysis in Phase 1 to the bad-review model in Phase 5. Each recommendation links back to the evidence. The extra calculations behind some of the numbers are in [`notebooks/05_recommendation_estimates.ipynb`](../notebooks/05_recommendation_estimates.ipynb).

## The situation in short

Olist grew fast in 2017 but stalled in 2018 at around 6,000 to 7,000 orders a month. Almost nobody comes back: 97% of customers ordered only once, and once same-day split orders are removed the real return rate is about 2%. That means growth depends almost entirely on finding new customers every month.

Most customers are happy (the average review is 4.2 stars), but about 1 in 8 orders gets a 1 or 2 star review. Half of those bad reviews come from two kinds of orders that make up only 17% of the total: late deliveries and orders with more than one item.

The recommendations below are in the order I'd tackle them, starting with the ones that are cheapest and best supported by the data.

---

## 1. Set delivery promises from each region's real delivery times

**The problem.** About 8% of orders arrive after the promised date, and late orders average 2.6 stars against 4.3 for on-time ones (Phase 3: a large effect, not a small one). Lateness depends on where the order goes, not what's in it. Alagoas is late 24% of the time, Maranhão 20%, and Rio 13.5%, while São Paulo is 5.9%. Rio gets about the same safety margin as São Paulo, but its delivery times are much less predictable (Phase 3: 1.7 times the spread), so the margin isn't enough.

**What I'd do.** Base each state's promised date on how long past orders there actually took, for example the time within which 95% of them arrived, instead of a margin that's similar everywhere.

**Expected effect.** I tested this rule on 2018 orders using only 2017 data to set it. Late deliveries would have dropped from 9.4% to 5.7%, about 40% fewer. Promises would get about 3 days longer on average: longer for the north-east and Rio, but shorter for far-north states like Amazonas, where Olist is currently too cautious.

**What to watch.** Longer promises might put some customers off buying. That trade-off should be tested on a few states first. A better version would also use the seller's location and the time of year.

## 2. Tell customers before an order goes late

**The problem.** The model in Phase 5 shows that being early barely helps, but the risk of a bad review jumps as soon as an order passes its promised date. Most of the damage happens in the first week of lateness.

**What I'd do.** Check every day for orders that are still in transit a day or two before their promised date, and send the customer an honest update with a new expected date. This needs no model, just the dates Olist already has. For orders that do end up late, a short apology and a small voucher.

**Expected effect.** In 2018 about 600 orders a month were late. Late orders cause about a third of all bad reviews, so this is where an early message could prevent the most damage. How much it helps would need an A/B test (warn half of the at-risk orders, compare their reviews with the other half).

## 3. Look into multi-item and multi-seller orders

**The problem.** This one came out of the model in Phase 5 and surprised me. Orders with more than one item get a bad review 25% of the time against 11% for single items, and the gap stays even when the order arrives on time (25% against 7.5%). When the items come from two different sellers, 46% of orders get a bad review. These orders are 10% of all orders but 21% of bad reviews.

**What I'd do.** First, read a sample of the review comments on these orders to find out what's going wrong. My guess is split shipments: the items travel separately, the customer gets asked for a review when the first parcel arrives, and they complain that something is missing. If that's right, the fixes are cheap: tell the customer clearly that the order comes in several parcels, and only ask for a review once everything has been delivered.

**Expected effect.** Hard to put a number on until the cause is confirmed, but this group produces about a fifth of all bad reviews, so even a partial fix would show.

## 4. Check the sellers behind unhappy customers whose orders arrived on time

**The problem.** The clustering in Phase 4 found a group of about 10,000 customers (11%) who gave very low reviews (1.8 stars on average) even though nothing about their delivery went wrong. Office furniture buyers end up in this group 20% of the time, almost twice the average. Office furniture also had the lowest average review of the big categories in Phase 2, without being late more often.

**What I'd do.** Review the sellers and product listings in office furniture first, then phones and computer accessories, which are also above average. Damaged items, hard assembly or listings that don't match the product are the likely causes. Sellers with repeated complaints could get feedback or lower placement in search.

## 5. Focus win-back and second-order offers on the right customers

**The problem.** With a return rate of about 2%, sending offers to everyone is wasteful. Two groups stand out:

- **At-risk high spenders** (Phase 4): about 13,700 customers who spent a lot (median R$210) but haven't bought in over a year. They're 15% of customers and 27% of revenue.
- **Home and lifestyle buyers** (Phase 3): customers whose first order was fashion accessories, furniture and decor, sports and leisure, or bed and bath come back more than others, even after removing same-day orders.

**What I'd do.** A win-back campaign with a personalised discount for at-risk high spenders. For new home and lifestyle buyers, a follow-up a few weeks after delivery with related products ("complete your room"). Interest-free instalments are a good hook, since 68% of card buyers already pay in instalments. Time the messages for weekday afternoons or Sunday evenings, when people actually shop (Phase 2).

**What not to do.** Don't send these offers to customers who just had a bad experience (groups 2 and 4 above) until the problem is sorted. And don't prioritise home appliances: it looked like the best category for repeat customers at first, but almost all of its "repeat" orders were placed on the same day.

**Expected effect.** I can't predict how many people would respond. As an illustration, if 5% of at-risk high spenders came back and spent their usual amount, that would be about R$144,000, roughly 15% of a typical month's revenue in 2018.

---

## What I'd measure

To know whether any of this works, I'd track these every month:

- share of orders delivered after the promised date, by state
- share of 1 and 2 star reviews, split by late/on-time and single/multi-item
- share of customers who place a second order within 90 days, on a different day from the first
- response and revenue from each campaign, compared with a control group that didn't receive it

## Limits of this analysis

- The data covers 2016 to 2018 and only one marketplace, so the exact numbers may not hold today.
- Some explanations, like split shipments or problems with furniture sellers, are my best guess from the data. The review comments are the next place to look.
- The impact estimates are rough. The delivery-promise test only uses the customer's state, and the win-back figures are illustrations, not forecasts. Each recommendation should be tested on a small scale before rolling it out.
