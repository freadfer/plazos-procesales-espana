from __future__ import annotations
import calendar as _calendar
import csv, io, json
from dataclasses import dataclass, replace
from datetime import date, timedelta
from pathlib import Path

# Fiestas nacionales de fecha fija que ninguna comunidad autónoma puede sustituir.
# 6 de enero, Jueves Santo y San José o Santiago no están: van en el archivo de festivos.
NATIONAL_FIXED = frozenset({(1,1),(5,1),(8,15),(10,12),(11,1),(12,6),(12,8),(12,25)})

def easter_sunday(year: int) -> date:
    """Domingo de Pascua del calendario gregoriano (algoritmo de Meeus)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = divmod(b, 4)
    g = (8*b + 13) // 25
    h = (19*a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    m = (32 + 2*e + 2*i - h - k) % 7
    n = (a + 11*h + 22*m) // 451
    month, day = divmod(h + m - 7*n + 114, 31)
    return date(year, month, day + 1)

def is_national_holiday(day: date) -> bool:
    return (day.month, day.day) in NATIONAL_FIXED or day == easter_sunday(day.year) - timedelta(days=2)

def is_christmas_period(day: date) -> bool:
    """Del 24 de diciembre al 6 de enero, ambos inclusive (arts. 183 LOPJ y 130.2 LEC, LO 14/2022)."""
    return (day.month == 12 and day.day >= 24) or (day.month == 1 and day.day <= 6)

@dataclass(frozen=True)
class Calendar:
    holidays: frozenset[date] = frozenset()
    august_business: bool = False
    saturday_business: bool = False
    christmas_business: bool = False
    def is_business_day(self, day: date) -> bool:
        if day in self.holidays: return False
        if is_national_holiday(day): return False
        if is_christmas_period(day) and not self.christmas_business: return False
        if day.month == 8 and not self.august_business: return False
        if day.weekday() == 6: return False
        if day.weekday() == 5 and not self.saturday_business: return False
        return True

def add_business_days(start: date, days: int, calendar: Calendar = Calendar()) -> date:
    """Suma días hábiles sin contar el día inicial. Admite negativos."""
    if days == 0: return start
    step = 1 if days > 0 else -1
    remaining, current = abs(days), start
    while remaining:
        current += timedelta(days=step)
        if calendar.is_business_day(current): remaining -= 1
    return current

def count_business_days(start: date, end: date, calendar: Calendar = Calendar()) -> int:
    """Días hábiles después de start hasta end inclusive; negativo si end<start."""
    if end == start: return 0
    if end < start: return -count_business_days(end, start, calendar)
    total, current = 0, start
    while current < end:
        current += timedelta(days=1)
        if calendar.is_business_day(current): total += 1
    return total

def add_months(start: date, months: int) -> date:
    """De fecha a fecha; sin día equivalente, el último del mes (art. 133.3 LEC)."""
    if months < 1: raise ValueError("los meses deben ser 1 o más")
    year, month = divmod(start.year * 12 + start.month - 1 + months, 12)
    return date(year, month + 1, min(start.day, _calendar.monthrange(year, month + 1)[1]))

def next_business_day(day: date, calendar: Calendar = Calendar()) -> date:
    """El propio día si es hábil; si no, el siguiente hábil (art. 133.4 LEC)."""
    while not calendar.is_business_day(day): day += timedelta(days=1)
    return day

def month_deadline(start: date, months: int, calendar: Calendar = Calendar()) -> date:
    return next_business_day(add_months(start, months), calendar)

def grace_day(deadline: date, calendar: Calendar = Calendar()) -> date:
    """Día hábil siguiente al vencimiento: escritos hasta las 15:00 (art. 135.5 LEC)."""
    return next_business_day(deadline + timedelta(days=1), calendar)

def excluded_periods(start: date, end: date, calendar: Calendar = Calendar()) -> list[str]:
    """Periodos inhábiles con excepciones legales («agosto», «Navidad») que han alargado el cómputo.

    Solo cuentan los días que serían hábiles si el periodo lo fuera.
    """
    first, last = sorted((start, end))
    without = replace(calendar, august_business=True, christmas_business=True)
    found = []
    day = first
    while day < last:
        day += timedelta(days=1)
        if without.is_business_day(day) and not calendar.is_business_day(day):
            name = "agosto" if day.month == 8 else "Navidad"
            if name not in found: found.append(name)
    return found

def load_holidays(path: str | Path) -> frozenset[date]:
    text = Path(path).read_text(encoding="utf-8-sig").strip()
    if not text: return frozenset()
    if text.startswith("["):
        values = json.loads(text)
    else:
        values = []
        for row in csv.reader(io.StringIO(text)):
            if row and row[0].strip() and not row[0].strip().lower().startswith(("fecha","date")):
                values.append(row[0].strip())
    return frozenset(date.fromisoformat(str(v).strip()) for v in values)
