# Hotel Revenue & Pricing Analytics

**Business question:** How do cancellation risk and realized room-rate patterns differ across hotel type, lead time and sales channel?

A reproducible SQL and Python case study using **119,390 anonymized real hotel reservations** (July 2015–August 2017). The source is academic public data, not employer data.

## Key findings

| Metric | City hotel | Resort hotel |
|---|---:|---:|
| Reservations | 79,330 | 40,060 |
| Canceled / no-show reservations | 33,102 | 11,122 |
| Cancellation rate | 41.73% | 27.76% |
| Night-weighted ADR (eligible completed stays) | 106.50 | 96.78 |

- Cancellation rates increased with booking lead time in both hotels. At 91+ days, the rate reached 55.74% for the city hotel and 39.44% for the resort hotel.
- Among city-hotel segments with substantial volume, Groups had a cancellation rate of 68.86% (13,975 bookings), versus 17.33% for Direct (6,093 bookings).
- These patterns justify investigating booking conditions, lead-time forecasts and channel-specific cancellation risk before changing pricing or inventory policies. They are descriptive associations, not causal estimates.

[**View interactive portfolio dashboard**](https://mansooremahjoobian-arch.github.io/projects/hotel.html)

## Reproduce the results

Python 3.9+ (standard library only; SQLite is included).

```bash
python analyze.py --download
python -m unittest discover -s tests -v
```

The script verifies the downloaded CSV's checksum, imports selected columns into SQLite, runs the SQL views and exports CSV tables. To use a supplied copy: `python analyze.py --data path/to/hotels.csv`.

| Path | Purpose |
|---|---|
| `analyze.py` | Download, validation, SQLite import and export |
| [`sql/analysis.sql`](sql/analysis.sql) | KPI logic: hotel, channel, month and lead time |
| [`outputs/hotel_summary.csv`](outputs/hotel_summary.csv) | Hotel-level comparison |
| [`outputs/market_segments.csv`](outputs/market_segments.csv) | Channel breakdown |
| [`outputs/monthly.csv`](outputs/monthly.csv) | Arrival-month trend |
| [`outputs/lead_time.csv`](outputs/lead_time.csv) | Lead-time risk |
| [`outputs/data_quality.json`](outputs/data_quality.json) | Row counts and exclusions |
| `tests/` | Automated validation of KPI logic |
| `examples/` | Original eight-date synthetic SQLite exercise |

## Definitions and limitations

- **Cancellation rate:** rows with `is_canceled = 1` divided by all reservation rows; includes no-shows as encoded by the source.
- **Eligible completed stay:** Check-Out, not canceled, positive nights and nonnegative ADR. There are 75,166 completed reservations and 74,485 eligible for the rate calculations; the 681 remaining completed rows are excluded.
- **Night-weighted ADR:** sum of booking ADR × stay nights divided by eligible stay nights. Zero ADR is retained. ADR is expressed in the dataset's rate units, with no currency conversion.
- **Estimated room revenue:** booking ADR × stay nights, summed for eligible completed reservations. It is an approximation, not an audited hotel revenue total.
- The data does not include daily available room inventory, so occupancy and RevPAR cannot be calculated from this source. Stay nights are not necessarily equivalent to available room-nights.
- Only two anonymized hotels and a historical observation window are represented. Seasonality, hotel mix, booking conditions and customer mix confound comparisons; the first and last years are partial.

## Source

Nuno Antonio, Ana de Almeida and Luís Nunes, *Hotel booking demand datasets*, Data in Brief 22 (2019), 41–49. [DOI](https://doi.org/10.1016/j.dib.2018.11.126). CC BY 4.0. CSV via [TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-02-11). See [source notes](data/README.md). Original data is not redistributed here.
