# Marketplace Vendor Health Scorecard

A small Python tool that turns monthly sales reports into a **vendor health scorecard**. It scores every vendor out of 100, rates them Healthy, Watch or At risk, and flags vendors that have gone quiet, so a support or operations team can see who needs attention first.

I built it from my support and operations work on the VIPI apps marketplace (Nairobi), using six months of sales reports (Jun to Nov 2026). **The data in this repository is anonymised and perturbed. It is not real VIPI data.**

![Top 10 vendors by health score](docs/images/top10_scores.png)

## The problem

Monthly reports showed which vendors sold the most, but not which vendors were healthy. A vendor with one huge month looked as good as one that ordered every month, and vendors that quietly stopped getting orders were easy to miss. Support needed a ranked list to decide who to call, help or promote.

## What it does

- Reads a CSV of monthly orders and sales per vendor.
- Scores each vendor on five components (weights are editable in `config/weights.json`).
- Writes a ranked scorecard to CSV and Markdown, and a chart of the top vendors.
- Handles messy real-world reporting: months reported on different bases, vendors that appear in only some months, and campaign spikes that would otherwise dominate the ranking.

## How the score works

| Component | Points | What it measures |
|---|---|---|
| Consistency | 25 | Months with at least one order, out of the months in the data |
| Order volume | 20 | Total orders, as a percent rank against all vendors |
| Sales value | 20 | Total comparable sales, as a percent rank against all vendors |
| Momentum | 15 | Recent half of the period vs the early half: growing, stable or declining |
| Recency | 20 | How recently the vendor last received an order |

Ratings: **Healthy** 70 or more, **Watch** 45 to 69, **At risk** below 45.

Design choices worth knowing about:

- **Percent rank instead of raw totals.** One promotion month can make a few vendors 10 times bigger than the rest. Ranking keeps everyone else visible.
- **Comparable sales only.** If a month was reported on a different basis (for example vendor amount instead of customer-paid amount), it is left out of sales and average order value, but still counts toward activity.
- **Explainable on purpose.** Every point can be traced to one rule, so a support lead can challenge or adjust it.

## Quick start

```bash
git clone <your-repo-url>
cd vendor-health-scorecard
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python src/scorecard.py --input data/sample_vendor_monthly.csv
```

Outputs:

- `output/vendor_scorecard.csv` and `output/vendor_scorecard.md`
- `docs/images/top10_scores.png`

Run the tests:

```bash
python -m unittest discover -s tests -v
```

### Input format

`data/sample_vendor_monthly.csv`, one row per vendor per month with orders:

| Column | Meaning |
|---|---|
| `vendor_id` | Vendor name or ID |
| `month` | `YYYY-MM` |
| `orders` | Orders that month |
| `sales_kes` | Sales in KES |
| `sales_basis` | `customer_paid` or another label. Only the basis named in the config is used for sales |

## Sample results (anonymised data)

| rank | vendor_id | months_active | orders | sales_kes | trend | score | rating |
|---|---|---|---|---|---|---|---|
| 1 | Vendor 13 | 6 | 37 | 12,678 | Growing | 95.3 | Healthy |
| 2 | Vendor 30 | 4 | 44 | 41,309 | Growing | 87.0 | Healthy |
| 3 | Vendor 04 | 6 | 23 | 19,796 | Declining | 80.3 | Healthy |
| 4 | Vendor 10 | 2 | 29 | 43,108 | Growing | 78.0 | Healthy |
| 5 | Vendor 15 | 5 | 23 | 16,064 | Declining | 74.8 | Healthy |

Of 31 vendors: 5 Healthy, 10 Watch, 16 At risk. Most At risk vendors were one-month vendors with no orders since the first half of the period.

## Project structure

```
config/weights.json          weights, rating thresholds, momentum credit
data/sample_vendor_monthly.csv   anonymised sample data
src/scorecard.py             scoring logic and command line tool
tests/test_scorecard.py      unit tests
docs/case_study.md           write-up: problem, approach, results, lessons
```

## Limitations and next steps

- Scores reflect **order activity only**. Cancellations per vendor, acceptance time, complaints, ratings and support tickets would make it a fuller health score.
- Monthly totals only: no daily or weekly trend, because the source reports had no order dates.
- Test and cancelled orders are known only as monthly totals, not per vendor.
- Next: pull orders automatically (API or webhook into Google Sheets), add per-vendor support ticket counts, and produce a one-page PDF per vendor.

## Data and privacy

The sample data uses anonymised vendor IDs and perturbed amounts. Real exports go in `data/private/`, which is git-ignored.
