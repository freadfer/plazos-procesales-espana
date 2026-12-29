import unittest
from datetime import date
from plazos_procesales.core import Calendar, add_business_days, count_business_days
class Plazos(unittest.TestCase):
    def test_weekend_and_christmas(self):
        # 2026-12-29 martes; +3 hábiles salta 31 dic, 1 ene festivo aportado y fin de semana
        cal=Calendar(frozenset({date(2027,1,1)}))
        self.assertEqual(add_business_days(date(2026,12,29),3,cal),date(2027,1,5))
    def test_august_configurable(self):
        self.assertEqual(add_business_days(date(2026,7,30),2),date(2026,9,1))
        self.assertEqual(add_business_days(date(2026,7,30),2,Calendar(august_business=True)),date(2026,8,3))
    def test_count_inverse(self):
        cal=Calendar(frozenset({date(2027,1,1),date(2027,1,6)}))
        end=add_business_days(date(2026,12,29),10,cal)
        self.assertEqual(count_business_days(date(2026,12,29),end,cal),10)
    def test_zero_and_negative(self):
        self.assertEqual(add_business_days(date(2026,12,29),0),date(2026,12,29))
        self.assertEqual(add_business_days(date(2026,12,29),-1),date(2026,12,28))
if __name__=="__main__": unittest.main()
