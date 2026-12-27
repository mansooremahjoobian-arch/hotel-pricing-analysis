import csv
import tempfile
import unittest
from pathlib import Path
from analyze import load_database

class HotelKPITest(unittest.TestCase):
    def test_completed_rate_and_cancellations(self):
        columns = ["hotel","is_canceled","lead_time","arrival_date_year",
                   "arrival_date_month","market_segment","stays_in_weekend_nights",
                   "stays_in_week_nights","adr","reservation_status"]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "fixture.csv"
            with path.open("w", newline="") as file:
                w = csv.writer(file)
                w.writerow(columns)
                w.writerows([
                    ["City Hotel",0,3,2017,"July","Direct",0,1,100,"Check-Out"],
                    ["City Hotel",0,40,2017,"July","Direct",1,2,200,"Check-Out"],
                    ["City Hotel",1,100,2017,"July","Groups",1,2,300,"Canceled"],
                    ["City Hotel",0,1,2017,"July","Direct",0,0,500,"Check-Out"],
                    ["City Hotel",0,1,2017,"July","Direct",0,1,-1,"Check-Out"],
                ])
            with load_database(path) as db:
                row = db.execute("SELECT * FROM kpi_by_hotel").fetchone()
                self.assertEqual(row["bookings"], 5)
                self.assertEqual(row["cancellation_pct"], 20.0)
                self.assertEqual(row["eligible_completed_bookings"], 2)
                self.assertEqual(row["booked_nights"], 4)
                self.assertEqual(row["estimated_room_revenue"], 700)
                self.assertEqual(row["weighted_adr"], 175)

if __name__ == "__main__":
    unittest.main()
