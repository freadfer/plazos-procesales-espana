from __future__ import annotations
import argparse, json
from datetime import date
from .core import Calendar, add_business_days, count_business_days, excluded_periods, load_holidays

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

def main(argv=None):
    p=argparse.ArgumentParser(prog="plazos-procesales",description="Días hábiles procesales (verifica el calendario del órgano)")
    sub=p.add_subparsers(dest="cmd",required=True)
    for name in ("sumar","contar"):
        s=sub.add_parser(name); s.add_argument("--desde",required=True,type=date.fromisoformat)
        s.add_argument("--festivos"); s.add_argument("--agosto",choices=("inhabil","habil"),default="inhabil")
        s.add_argument("--navidad",choices=("inhabil","habil"),default="inhabil",help="24 de diciembre a 6 de enero")
        s.add_argument("--sabado-habil",action="store_true")
        if name=="sumar": s.add_argument("--dias",required=True,type=int)
        else: s.add_argument("--hasta",required=True,type=date.fromisoformat)
    a=p.parse_args(argv)
    cal=Calendar(load_holidays(a.festivos) if a.festivos else frozenset(), a.agosto=="habil", a.sabado_habil, a.navidad=="habil")
    aviso="Verifica calendario oficial del órgano y orden jurisdiccional"
    if not a.festivos: aviso+=". Sin --festivos no se descuentan los festivos autonómicos ni locales"
    if a.cmd=="sumar":
        result=add_business_days(a.desde,a.dias,cal)
        aviso+=period_notice(a.desde,result,cal)
        print(json.dumps({"desde":str(a.desde),"dias_habiles":a.dias,"resultado":str(result),"agosto":a.agosto,"navidad":a.navidad,"aviso":aviso},ensure_ascii=False))
    else:
        aviso+=period_notice(a.desde,a.hasta,cal)
        print(json.dumps({"desde":str(a.desde),"hasta":str(a.hasta),"dias_habiles":count_business_days(a.desde,a.hasta,cal),"agosto":a.agosto,"navidad":a.navidad,"aviso":aviso},ensure_ascii=False))
if __name__=="__main__": main()
