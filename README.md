# Customer Segmentation (RFM): who are the best customers, and who is slipping away?

![Excel dashboard](images/excel_dashboard.png)

**Tools:** SQL (SQLite, CTEs, window functions), Python, Excel

## Data
[Online Retail, UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online+retail) (CC BY 4.0): transactions of a UK online retailer, Dec 2010 to Dec 2011.

## How I did it
1. Removed rows without a customer ID, cancelled invoices, and zero or negative quantities and prices.
2. Calculated recency, frequency and monetary value for each customer.
3. Scored each from 1 to 5 with `NTILE(5)`.
4. Assigned segments from the recency (R) and frequency (F) scores:

| Segment | Rule |
|---|---|
| Champions | R ≥ 4 and F ≥ 4 |
| Loyal | other customers with R ≥ 3 and F ≥ 3 |
| New or Promising | other customers with R ≥ 4 |
| At Risk | R ≤ 2 and F ≥ 3 |
| Lost or Inactive | other customers with R ≤ 2 |
| Needs Attention | everyone else |

5. Built an Excel dashboard with COUNTIF and SUMIF formulas.

## Findings
- 4,338 customers and GBP 8.9 million in revenue after cleaning.
- Champions are 25.8% of customers and bring 65.8% of revenue.
- At Risk customers are 15.2% of customers and 9.2% of revenue.

## Recommendations
- Reward Champions to keep them.
- Contact At Risk customers, starting with the highest spenders.
- Test a second-order offer for New or Promising customers.

## Limitations
Cancellations are removed but their original orders are not netted off, so revenue can be overstated. Segment rules are a judgement call. Customers with equal values can fall into different score groups.

## Run it
1. Download the dataset and put `Online Retail.xlsx` in `data/`.
2. `pip install -r requirements.txt`
3. `python prepare_data.py`
4. `python build.py` (creates the results, images and Excel file)

SQL only: after step 3, run `sqlite3 rfm.db`, then `.read load.sql` and `.read queries.sql`.

## Query results
![Segment summary](images/segment_summary.png)

![Top at-risk customers](images/top_at_risk.png)

Author: Praveen Guvvala

Aspiring Data Analyst | SQL | Excel | Power BI
