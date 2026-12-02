# VIPI feedback tracker

A shared tag set that turns support messages into counts, and counts into product decisions. Built from operations work on the VIPI User, Vendor, and Rider apps and VIPI Transit.

**Live demo:** https://cindyashley-ke.github.io/vipi-feedback-tracker/

## The problem

Feedback reached operations through calls, messages, and in-person reports. The same problem was described in many different ways, so patterns were found by memory, not by counting.

## What it is

- **12 themes** (account and access, delivery and fulfilment, refunds and cancellations, Transit, and more)
- **A severity scale:** S1 (money or orders affected), S2 (broken task with a workaround), S3 (minor), Q (question)
- **Tracker fields:** app, theme, sub-theme, stage, type, severity, source, and status, with no customer names or phone numbers
- **Rules for raising a ticket:** a problem becomes a Jira ticket when it is in a theme's top three two months in a row, or an S1 is reported twice in one month
- **A monthly report:** counts by theme, S1 items, top themes, and a suggested action

## About the demo

The demo page is a single `index.html` with no frameworks. You can:

1. Pick or write a sample message and get suggested tags (simple keyword rules, not AI)
2. Add it to a tracker table
3. See theme counts and a generated monthly report

Data stays in your browser. All sample data is paraphrased and contains no customer information.

## The Notion version

I also built the tracker as a Notion database, with written instructions that let an AI assistant tag each item and prepare the monthly report using the same rules.

**View the Notion version:** https://aerial-bellflower-439.notion.site/42950b6aa29c81ed9e50ed4e1e27e7f0?v=42950b6aa29c81feb9cf000c28086ae6

## Author

Cindy Ashley, IT Support and Operations Officer. Part of my product operations portfolio: https://cindyashley-ke.github.io/
