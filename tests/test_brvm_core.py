import unittest
from datetime import date
import pandas as pd
from brvm_core import (
    code_to_display, display_to_code, get_candidate_dates,
    get_candidate_dates_interval, get_candidate_dates_range, merge_into_cache,
)

class CalendarTests(unittest.TestCase):
    def test_round_trip_date_codes(self):
        self.assertEqual(code_to_display('20261211'), '11/12/2026')
        self.assertEqual(display_to_code('11/12/2026'), '20261211')

    def test_year_candidates_stop_at_today_and_skip_weekends(self):
        dates=get_candidate_dates(2026,today=date(2026,12,11))
        self.assertTrue(dates)
        self.assertEqual(dates[-1], '20261211')
        self.assertTrue(all(date.fromisoformat(f'{c[:4]}-{c[4:6]}-{c[6:]}').weekday()<5 for c in dates))

    def test_range_can_cross_year_boundary(self):
        dates=get_candidate_dates_interval(date(2025,12,29),date(2026,1,5),today=date(2026,1,5))
        self.assertEqual(dates,['20251229','20251230','20251231','20260105'])

    def test_future_month_returns_no_candidate(self):
        self.assertEqual(get_candidate_dates_range(2026,12,12,today=date(2026,11,30)),[])

    def test_invalid_month_range_is_rejected(self):
        with self.assertRaises(ValueError): get_candidate_dates_range(2026,13,13,today=date(2026,12,11))

    def test_cache_merge_keeps_old_values_when_import_cells_are_blank(self):
        old=pd.DataFrame([{'date':'01/01/2026','symbole':'ABJC','titre':'SERVAIR','cloture':2500,'per':12.5}])
        merged=merge_into_cache(old,[{'date':'01/01/2026','symbole':'ABJC','titre':'','cloture':2550,'per':None}])
        self.assertEqual(len(merged),1)
        self.assertEqual(merged.iloc[0]['titre'],'SERVAIR')
        self.assertEqual(merged.iloc[0]['cloture'],2550)
        self.assertEqual(merged.iloc[0]['per'],12.5)

if __name__ == '__main__':
    unittest.main()
