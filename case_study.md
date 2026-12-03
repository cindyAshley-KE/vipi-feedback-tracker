# Case study: Vendor health scorecard

## Context
I work in support on the VIPI apps marketplace, where customers order from vendors through a customer app, vendors fulfil through a vendor app and riders deliver. Each month a sales report summarised totals, commissions and top vendors.

## Problem
The reports ranked vendors by sales, which hid three things: vendors that ordered every month vs one-off spikes, vendors that had silently stopped receiving orders, and the effect of a single promotion on the whole ranking.

## What I did
1. Extracted vendor orders and sales for six months from the monthly report PDFs and a sales export.
2. Cleaned the data: matched vendor names that appeared in different forms, separated outlets of the same brand, tied monthly totals back to each report, and found months reported on a different basis.
3. Designed a 100 point score from five explainable components, with weights and thresholds in a config file.
4. Built it first as a spreadsheet with live formulas, then as a Python tool with unit tests so it can be rerun each month.

## Results
- Ranked all 31 vendors: 5 Healthy, 10 Watch, 16 At risk.
- Surfaced vendors with strong past sales but no recent orders, which a sales ranking would have hidden.
- Reconciliation checks found mismatches in the source reports, which led to questions being raised about the data.

## What I learned
- Reconciling to the reported totals before analysing saved me from building on bad numbers (one report had double-counted a totals row).
- Percent ranks keep a campaign month from drowning out everyone else.
- A score people can trace rule by rule is more useful to a support team than a clever one.

## Next
Add per-vendor cancellations, acceptance time and support ticket counts, and automate the monthly data pull.
