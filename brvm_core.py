"""Pure calendar helpers shared by the BRVM application and unit tests."""
from datetime import date, datetime, timedelta
import pandas as pd

UEMOA_FIXED_HOLIDAYS = {
    (1, 1), (1, 2), (5, 1), (8, 15), (11, 1), (12, 24), (12, 25), (12, 26),
}

def date_code(day: date) -> str:
    return day.strftime('%Y%m%d')

def code_to_display(code: str) -> str:
    return datetime.strptime(code, '%Y%m%d').strftime('%d/%m/%Y')

def display_to_code(display: str) -> str:
    return datetime.strptime(display, '%d/%m/%Y').strftime('%Y%m%d')

def _business_days(start: date, end: date) -> list[str]:
    if start > end:
        return []
    out = []
    day = start
    while day <= end:
        if day.weekday() < 5 and (day.month, day.day) not in UEMOA_FIXED_HOLIDAYS:
            out.append(date_code(day))
        day += timedelta(days=1)
    return out

def get_candidate_dates(year: int, today: date | None = None) -> list[str]:
    today = today or date.today()
    return _business_days(date(year, 1, 1), min(date(year, 12, 31), today))

def get_candidate_dates_range(year: int, month_from: int, month_to: int,
                              today: date | None = None) -> list[str]:
    if not 1 <= month_from <= month_to <= 12:
        raise ValueError('La plage de mois doit être comprise entre 1 et 12.')
    today = today or date.today()
    start = date(year, month_from, 1)
    end = date(year, month_to, 31) if month_to in (1,3,5,7,8,10,12) else None
    if end is None:
        next_month = date(year + (month_to == 12), month_to % 12 + 1, 1)
        end = next_month - timedelta(days=1)
    return _business_days(start, min(end, today))

def get_candidate_dates_interval(date_start: date, date_end: date,
                                 today: date | None = None) -> list[str]:
    today = today or date.today()
    return _business_days(date_start, min(date_end, today))

def merge_into_cache(existing: pd.DataFrame | None, new_rows: list[dict]) -> pd.DataFrame:
    """Upsert date/ticker rows, preferring new non-empty fields."""
    if not new_rows:
        return existing if existing is not None else pd.DataFrame()
    new_df = pd.DataFrame(new_rows)
    combined = new_df if existing is None or existing.empty else pd.concat([existing, new_df], ignore_index=True)
    # Empty Excel cells must not erase values already present in the cache.
    combined = combined.replace(r'^\s*$', pd.NA, regex=True)
    combined = combined.groupby(['date', 'symbole'], as_index=False, sort=False).last()
    return combined.sort_values(['date', 'symbole']).reset_index(drop=True)
