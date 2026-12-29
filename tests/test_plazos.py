import io, json, unittest
from contextlib import redirect_stdout
from datetime import date
from plazos_procesales.cli import main
from plazos_procesales.core import Calendar, add_business_days, count_business_days, easter_sunday
class Plazos(unittest.TestCase):
    def test_christmas_period(self):
        # 24 dic a 6 ene inhábil: desde el 29 dic, los tres primeros hábiles son 7, 8 y 11 de enero
        self.assertEqual(add_business_days(date(2026,12,29),3),date(2027,1,11))
        self.assertEqual(add_business_days(date(2026,12,22),1),date(2026,12,23))
        self.assertEqual(add_business_days(date(2026,12,23),1),date(2027,1,7))
    def test_christmas_configurable(self):
        # Actuaciones para las que el periodo es hábil: siguen fuera el 1 de enero y el fin de semana
        cal=Calendar(christmas_business=True)
        self.assertEqual(add_business_days(date(2026,12,29),3,cal),date(2027,1,4))
    def test_national_holidays(self):
        self.assertEqual(easter_sunday(2026),date(2026,4,5))
        self.assertEqual(easter_sunday(2027),date(2027,3,28))
        for d in (date(2027,3,26),date(2026,10,12),date(2026,12,8),date(2026,5,1)):
            self.assertFalse(Calendar().is_business_day(d),d)
        self.assertTrue(Calendar().is_business_day(date(2027,3,25)))  # Jueves Santo no es común a todas
    def test_cli_warns_without_local_holidays(self):
        out=io.StringIO()
        with redirect_stdout(out): main(["contar","--desde","2026-12-23","--hasta","2027-01-07"])
        r=json.loads(out.getvalue())
        self.assertEqual(r["dias_habiles"],1); self.assertIn("autonómicos",r["aviso"])
    def test_warns_when_an_excepted_period_extends_the_deadline(self):
        def run(*args):
            out=io.StringIO()
            with redirect_stdout(out): main(["sumar",*args])
            r=json.loads(out.getvalue()); return r["resultado"],r["aviso"]
        end,notice=run("--desde","2026-12-22","--dias","3")
        self.assertEqual(end,"2027-01-08"); self.assertIn("43.4 LRJS",notice); self.assertIn("--navidad habil",notice)
        self.assertNotIn("--agosto",notice)
        end,notice=run("--desde","2026-12-22","--dias","3","--navidad","habil")
        self.assertEqual(end,"2026-12-28"); self.assertNotIn("43.4 LRJS",notice)
        self.assertIn("--agosto habil",run("--desde","2026-07-30","--dias","3")[1])
        self.assertNotIn("43.4 LRJS",run("--desde","2026-10-01","--dias","3")[1])
    def test_august_configurable(self):
        self.assertEqual(add_business_days(date(2026,7,30),2),date(2026,9,1))
        self.assertEqual(add_business_days(date(2026,7,30),2,Calendar(august_business=True)),date(2026,8,3))
    def test_count_inverse(self):
        cal=Calendar(frozenset({date(2027,1,1),date(2027,1,6)}))
        end=add_business_days(date(2026,12,29),10,cal)
        self.assertEqual(count_business_days(date(2026,12,29),end,cal),10)
    def test_zero_and_negative(self):
        self.assertEqual(add_business_days(date(2026,12,29),0),date(2026,12,29))
        self.assertEqual(add_business_days(date(2026,12,23),-1),date(2026,12,22))
if __name__=="__main__": unittest.main()
