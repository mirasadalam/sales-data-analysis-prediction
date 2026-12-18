# Data guide

[Tableau’s Superstore tutorial](https://help.tableau.com/current/guides/get-started-tutorial/en-us/get-started-tutorial-connect.htm) describes a fictional retailer. This analysis uses the [specific CSV mirror](https://github.com/leonism/sample-superstore/blob/1daa6302c8ec9c9f1ef4f4bf7eeb251e53aa3eff/data/superstore.csv) maintained in leonism/sample-superstore. Other editions have different dates. These counts apply only to this snapshot.

[Download the original UTF-8 CSV](https://raw.githubusercontent.com/leonism/sample-superstore/1daa6302c8ec9c9f1ef4f4bf7eeb251e53aa3eff/data/superstore.csv) if automatic download is unavailable. Save it as **data/superstore.csv** without opening and re-exporting it. The loader checks the SHA-256 digest before parsing. The source remains outside Git and the code license.

## What the export contains

10,800 records below the header and 21 columns. The first 9,994 are sales lines for 5,009 orders, 793 customers and 48 calendar months (3 January 2015 through 30 December 2018). Then come a Person/Region header and four staff rows, followed by a Returned/Order ID header and 800 Yes rows covering 296 distinct orders. The latter tables only use two columns. The 15,325 blanks include 806 × 19 structural blanks and 11 missing postal codes. Repeated flags cannot establish return quantities or dates.

## Sales dictionary

| Field | Meaning |
|---|---|
| Row ID | Unique line identifier in this export |
| Order ID | Order identifier shared by lines bought together |
| Order Date | Order placement date in US month/day/year format |
| Ship Date | Date the line shipped |
| Ship Mode | Delivery service level |
| Customer ID | Customer identifier used for unique counts |
| Customer Name | Display name in the sample |
| Segment | Customer market segment |
| Country | Country recorded for the transaction |
| City | City on the transaction |
| State | US state |
| Postal Code | Postal identifier, stored as text |
| Region | Sales territory |
| Product ID | Product identifier as supplied |
| Category | Broad product family |
| Sub-Category | Product group within the family |
| Product Name | Catalog label used for rankings |
| Sales | Recorded line revenue, already extended across units |
| Quantity | Number of units on the line |
| Discount | Fractional discount, e.g. 0.2 means 20% |
| Profit | Recorded line profit, possibly negative |

The dataset has no currency field. We use USD as a reporting convention for US transactions. There is no list price. Unit revenue is Sales divided by Quantity. Month denotes the first day of the order month. Flagged marks membership in the returned-order set. Large denotes a sales value above the upper IQR fence.

Use these fields to examine sales mix, regional order size, category margins, seasonality and year-ahead budgeting. The data cannot establish the causal impact of discounts, lost sales from stockouts or the cash value of refunds.
