# Hotel Pricing Analysis

How do Friday and Saturday compare with sampled Monday and Tuesday nights on occupancy and room revenue?

This SQLite case study uses **eight fictional stay dates for one hotel**. No customer or employer data was used.

## Results

| Nights sampled | Room nights sold | Occupancy | ADR | RevPAR |
|---|---:|---:|---:|---:|
| Friday and Saturday | 74 | 92.5% | €117.84 | €109.00 |
| Monday and Tuesday | 50 | 62.5% | €91.40 | €57.13 |

Friday and Saturday had both higher occupancy and a higher average daily rate in this sample. That is a reason to investigate whether the pattern holds over more weeks, with availability, seasonality and events taken into account. This example does not estimate whether raising prices would change demand.

## Reproduce the analysis

Run the query below in SQLite. The input is embedded in the query, so no download is needed. Occupancy uses rooms sold divided by rooms available. ADR uses room revenue divided by rooms sold. RevPAR uses room revenue divided by rooms available.

```sql
WITH daily_inventory(stay_date, rooms_available, rooms_booked, room_revenue_eur) AS (
  VALUES
    ('2026-11-02', 20, 12, 1080), ('2026-11-03', 20, 13, 1170),
    ('2026-11-06', 20, 17, 1870), ('2026-11-07', 20, 19, 2280),
    ('2026-11-09', 20, 11,  990), ('2026-11-10', 20, 14, 1330),
    ('2026-11-13', 20, 18, 2070), ('2026-11-14', 20, 20, 2500)
),
classified AS (
  SELECT *,
    CASE WHEN strftime('%w', stay_date) IN ('5', '6')
      THEN 'Fri–Sat' ELSE 'Other sampled nights' END AS night_group
  FROM daily_inventory
)
SELECT
  night_group,
  COUNT(*) AS nights,
  SUM(rooms_booked) AS room_nights_sold,
  ROUND(100.0 * SUM(rooms_booked) / SUM(rooms_available), 1) AS occupancy_pct,
  ROUND(1.0 * SUM(room_revenue_eur) / SUM(rooms_booked), 2) AS adr_eur,
  ROUND(1.0 * SUM(room_revenue_eur) / SUM(rooms_available), 2) AS revpar_eur
FROM classified
GROUP BY night_group
ORDER BY night_group;
```
