import io, json, shutil, subprocess, unittest
from contextlib import redirect_stdout
from datetime import date, timedelta
from pathlib import Path
from plazos_procesales.cli import main
from plazos_procesales.core import Calendar, add_business_days, count_business_days, easter_sunday, excluded_periods, grace_day, month_deadline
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
        with redirect_stdout(out): main(["contar","--desde","2026-12-23","--hasta","2027-01-07","--json"])
        r=json.loads(out.getvalue())
        self.assertEqual(r["dias_habiles"],1); self.assertIn("autonómicos",r["aviso"])
    def test_warns_when_an_excepted_period_extends_the_deadline(self):
        def run(*args):
            out=io.StringIO()
            with redirect_stdout(out): main(["sumar",*args,"--json"])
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
    def test_months(self):
        self.assertEqual(month_deadline(date(2027,1,29),1),date(2027,3,1))   # 28 de febrero, domingo
        self.assertEqual(month_deadline(date(2028,1,31),1),date(2028,2,29))
        self.assertEqual(month_deadline(date(2026,7,15),1),date(2026,9,1))   # acaba en agosto
        self.assertEqual(month_deadline(date(2026,6,15),3),date(2026,9,15))  # agosto dentro no alarga
        self.assertEqual(month_deadline(date(2026,11,28),1),date(2027,1,7))
        with self.assertRaises(ValueError): month_deadline(date(2026,1,1),0)
    def test_month_notice_only_if_the_last_day_is_affected(self):
        def notice(*args):
            out=io.StringIO()
            with redirect_stdout(out): main(["sumar",*args,"--json"])
            return json.loads(out.getvalue())["aviso"]
        self.assertIn("--agosto habil",notice("--desde","2026-07-15","--meses","1"))
        self.assertNotIn("43.4",notice("--desde","2026-06-15","--meses","3"))
    def test_grace_day(self):
        self.assertEqual(grace_day(date(2026,10,9)),date(2026,10,13))
        self.assertEqual(grace_day(date(2026,7,31)),date(2026,9,1))
    def test_readable_output(self):
        out=io.StringIO()
        with redirect_stdout(out): main(["sumar","--desde","2026-12-29","--dias","10"])
        self.assertIn("Vence el miércoles 20 de enero de 2027",out.getvalue())
        self.assertIn("jueves 21 de enero de 2027, hasta las 15:00",out.getvalue())
    @unittest.skipUnless(shutil.which("node"),"sin node")
    def test_web_calculator_matches(self):
        """La calculadora web y el programa dan lo mismo en dos años de fechas."""
        html=(Path(__file__).parents[1]/"calculadora.html").read_text(encoding="utf-8")
        logic=html.split("/* CALCULO */")[1].split("/* FIN CALCULO */")[0]
        holidays=("2026-11-09","2027-01-06","2027-05-03"); cases=[]; expected=[]
        for n in range(730):
            start=date(2026,1,1)+timedelta(days=n)
            for unit,amount in (("dias",1),("dias",5),("dias",20),("meses",1),("meses",2)):
                urgent=(n+amount)%3==0
                cal=Calendar(frozenset(map(date.fromisoformat,holidays)),urgent,False,urgent)
                end=add_business_days(start,amount,cal) if unit=="dias" else month_deadline(start,amount,cal)
                cases.append([str(start),amount,unit,urgent]); expected.append([str(end),str(grace_day(end,cal))])
        script=logic+f"""
        const c={json.dumps(cases)},h=new Set({json.dumps(holidays)});
        console.log(JSON.stringify(c.map(([s,n,u,g])=>{{const r=calcular(s,n,u,h,g);return [r.vence,r.gracia]}})));"""
        run=subprocess.run(["node","-"],input=script,capture_output=True,text=True,encoding="utf-8",check=True)
        self.assertEqual(json.loads(run.stdout),expected)
if __name__=="__main__": unittest.main()
