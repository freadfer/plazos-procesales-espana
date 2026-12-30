from __future__ import annotations
import argparse, json
from datetime import date, timedelta
from .core import Calendar, add_business_days, count_business_days, excluded_periods, grace_day, load_holidays, month_deadline

DAYS=("lunes","martes","miércoles","jueves","viernes","sábado","domingo")
MONTHS=("enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre")

def long_date(d):
    return f"{DAYS[d.weekday()]} {d.day} de {MONTHS[d.month-1]} de {d.year}"

def period_notice(start, end, cal):
    """Aviso de que el periodo excluido es hábil en algunas actuaciones; vacío si no ha influido."""
    names=excluded_periods(start,end,cal)
    if not names: return ""
    flags=" ".join({"agosto":"--agosto habil","Navidad":"--navidad habil"}[n] for n in names)
    return (f". Se ha descontado {' y '.join(names)}, que es hábil en actuaciones urgentes y, en lo social, en despido, "
            "extinción, movilidad geográfica, modificación sustancial, suspensión o reducción de jornada, conciliación, altas médicas, "
            "vacaciones, materia electoral, conflictos colectivos, impugnación de convenios, tutela de derechos fundamentales, "
            "medidas cautelares y violencia de género (art. 43.4 LRJS). "
            f"Si es tu caso, el plazo vence antes: repite con {flags}")

def build_parser():
    p=argparse.ArgumentParser(prog="plazos-procesales",description="Plazos procesales por días hábiles o por meses. Verifica el calendario del órgano.")
    sub=p.add_subparsers(dest="cmd",required=True)
    for name,text in (("sumar","calcula el vencimiento"),("contar","cuenta los días hábiles entre dos fechas")):
        s=sub.add_parser(name,help=text,description=text.capitalize())
        s.add_argument("--desde",required=True,type=date.fromisoformat,metavar="AAAA-MM-DD",help="fecha de notificación; no se cuenta")
        if name=="sumar":
            g=s.add_mutually_exclusive_group(required=True)
            g.add_argument("--dias",type=int,help="plazo en días hábiles")
            g.add_argument("--meses",type=int,help="plazo en meses, de fecha a fecha")
        else: s.add_argument("--hasta",required=True,type=date.fromisoformat,metavar="AAAA-MM-DD")
        s.add_argument("--festivos",help="archivo con los festivos de la sede")
        s.add_argument("--agosto",choices=("inhabil","habil"),default="inhabil")
        s.add_argument("--navidad",choices=("inhabil","habil"),default="inhabil",help="24 de diciembre a 6 de enero")
        s.add_argument("--sabado-habil",action="store_true")
        s.add_argument("--json",action="store_true",help="salida para otros programas")
    return p

def calculate(a):
    cal=Calendar(load_holidays(a.festivos) if a.festivos else frozenset(), a.agosto=="habil", a.sabado_habil, a.navidad=="habil")
    aviso="Verifica calendario oficial del órgano y orden jurisdiccional"
    if not a.festivos: aviso+=". Sin --festivos no se descuentan los festivos autonómicos ni locales"
    r={"desde":str(a.desde)}
    if a.cmd=="contar":
        aviso+=period_notice(a.desde,a.hasta,cal)
        r.update(hasta=str(a.hasta),dias_habiles=count_business_days(a.desde,a.hasta,cal))
    else:
        if a.meses is not None:
            end=month_deadline(a.desde,a.meses,cal); r["meses"]=a.meses
            # En un plazo por meses solo importa si el día final cae en periodo inhábil
            aviso+=period_notice(month_deadline(a.desde,a.meses,Calendar(cal.holidays,True,cal.saturday_business,True))-timedelta(days=1),end,cal)
        else:
            end=add_business_days(a.desde,a.dias,cal); r["dias_habiles"]=a.dias
            aviso+=period_notice(a.desde,end,cal)
        r["resultado"]=str(end)
        if a.meses is not None or a.dias>0: r["dia_de_gracia"]=str(grace_day(end,cal))
    r.update(agosto=a.agosto,navidad=a.navidad,aviso=aviso)
    return r

def show(r):
    day=lambda k: long_date(date.fromisoformat(r[k]))
    if "resultado" in r:
        print(f"Vence el {day('resultado')}")
        if "dia_de_gracia" in r: print(f"Día de gracia: {day('dia_de_gracia')}, hasta las 15:00 (art. 135.5 LEC)")
    else: print(f"Días hábiles: {r['dias_habiles']}")
    print(f"\n{r['aviso']}.")

def main(argv=None):
    p=build_parser(); a=p.parse_args(argv)
    try: r=calculate(a)
    except (ValueError,OSError) as error: p.exit(2,f"Error: {error}\n")
    if a.json: print(json.dumps(r,ensure_ascii=False))
    else: show(r)
if __name__=="__main__": main()
