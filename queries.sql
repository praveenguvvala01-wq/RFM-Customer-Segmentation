-- Clean the data and score every customer from 1 (worst) to 5 (best)
DROP TABLE IF EXISTS rfm;
CREATE TABLE rfm AS
WITH clean AS (
  SELECT CAST(CustomerID AS INTEGER) AS customer_id, InvoiceNo, InvoiceDate,
         CAST(Quantity AS INTEGER) * CAST(UnitPrice AS REAL) AS amount
  FROM sales
  WHERE CustomerID <> '' AND InvoiceNo NOT LIKE 'C%'
    AND CAST(Quantity AS INTEGER) > 0 AND CAST(UnitPrice AS REAL) > 0),
base AS (
  SELECT customer_id,
         CAST(julianday((SELECT date(MAX(InvoiceDate), '+1 day') FROM clean))
              - julianday(date(MAX(InvoiceDate))) AS INTEGER) AS recency_days,
         COUNT(DISTINCT InvoiceNo) AS frequency,
         ROUND(SUM(amount), 2) AS monetary
  FROM clean GROUP BY customer_id),
scored AS (
  SELECT *,
         NTILE(5) OVER (ORDER BY recency_days DESC, customer_id) AS r,
         NTILE(5) OVER (ORDER BY frequency, customer_id) AS f,
         NTILE(5) OVER (ORDER BY monetary, customer_id) AS m
  FROM base)
SELECT *,
  CASE WHEN r >= 4 AND f >= 4 THEN 'Champions'
       WHEN r >= 3 AND f >= 3 THEN 'Loyal'
       WHEN r >= 4 THEN 'New or Promising'
       WHEN r <= 2 AND f >= 3 THEN 'At Risk'
       WHEN r <= 2 THEN 'Lost or Inactive'
       ELSE 'Needs Attention' END AS segment
FROM scored;

-- Segment summary
SELECT segment, COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS customer_pct,
       ROUND(SUM(monetary)) AS revenue,
       ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 1) AS revenue_pct
FROM rfm GROUP BY segment ORDER BY revenue DESC;

-- High-value customers who are slipping away
SELECT customer_id, recency_days, frequency, monetary
FROM rfm WHERE segment = 'At Risk' ORDER BY monetary DESC LIMIT 10;
