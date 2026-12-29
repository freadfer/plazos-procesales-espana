from __future__ import annotations
import csv, io, json
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

@dataclass(frozen=True)
class Calendar:
    holidays: frozenset[date] = frozenset()
    august_business: bool = False
    saturday_business: bool = False
    def is_business_day(self, day: date) -> bool:
        if day in self.holidays: return False
        if (day.month, day.day) in {(12,24),(12,31)}: return False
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
