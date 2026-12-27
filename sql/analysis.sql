-- Booking grain: one row per reservation, not one row per available room.
-- Completed positive-night stays with nonnegative ADR are eligible for rate/revenue estimates.
CREATE VIEW bookings AS
SELECT hotel, is_canceled, lead_time, arrival_month, market_segment,
       nights, adr, reservation_status,
       CASE WHEN reservation_status = 'Check-Out'
                 AND is_canceled = 0 AND nights > 0 AND adr >= 0
            THEN 1 ELSE 0 END AS eligible
FROM raw_bookings;

CREATE VIEW kpi_by_hotel AS
SELECT hotel, COUNT(*) AS bookings,
       SUM(is_canceled) AS canceled_bookings,
       ROUND(100.0 * SUM(is_canceled) / COUNT(*), 2) AS cancellation_pct,
       SUM(eligible) AS eligible_completed_bookings,
       SUM(CASE WHEN eligible = 1 THEN nights ELSE 0 END) AS booked_nights,
       ROUND(SUM(CASE WHEN eligible = 1 THEN adr*nights ELSE 0 END), 2)
          AS estimated_room_revenue,
       ROUND(SUM(CASE WHEN eligible = 1 THEN adr*nights ELSE 0 END) /
             NULLIF(SUM(CASE WHEN eligible = 1 THEN nights ELSE 0 END), 0), 2)
          AS weighted_adr
FROM bookings GROUP BY hotel;

CREATE VIEW kpi_by_segment AS
SELECT hotel, market_segment, COUNT(*) AS bookings,
       SUM(is_canceled) AS canceled_bookings,
       ROUND(100.0 * SUM(is_canceled) / COUNT(*), 2) AS cancellation_pct,
       ROUND(SUM(CASE WHEN eligible = 1 THEN adr*nights ELSE 0 END) /
             NULLIF(SUM(CASE WHEN eligible = 1 THEN nights ELSE 0 END),0),2)
          AS weighted_adr
FROM bookings GROUP BY hotel, market_segment;

CREATE VIEW kpi_by_month AS
SELECT hotel, arrival_month, COUNT(*) AS bookings,
       SUM(is_canceled) AS canceled_bookings,
       ROUND(100.0 * SUM(is_canceled) / COUNT(*), 2) AS cancellation_pct,
       SUM(CASE WHEN eligible = 1 THEN nights ELSE 0 END) AS booked_nights,
       ROUND(SUM(CASE WHEN eligible = 1 THEN adr*nights ELSE 0 END) /
             NULLIF(SUM(CASE WHEN eligible = 1 THEN nights ELSE 0 END),0),2)
          AS weighted_adr
FROM bookings GROUP BY hotel, arrival_month;

CREATE VIEW kpi_by_lead_time AS
WITH bucketed AS (
  SELECT *, CASE WHEN lead_time <= 7 THEN '0–7'
                 WHEN lead_time <= 30 THEN '8–30'
                 WHEN lead_time <= 90 THEN '31–90' ELSE '91+' END AS lead_days,
         CASE WHEN lead_time <= 7 THEN 1 WHEN lead_time <= 30 THEN 2
              WHEN lead_time <= 90 THEN 3 ELSE 4 END AS bucket_order
  FROM bookings
)
SELECT hotel, lead_days, bucket_order, COUNT(*) AS bookings,
       SUM(is_canceled) AS canceled_bookings,
       ROUND(100.0 * SUM(is_canceled) / COUNT(*), 2) AS cancellation_pct
FROM bucketed GROUP BY hotel, lead_days, bucket_order;
