"""Part D: forecast demand and turn it into a cooking plan."""
from __future__ import annotations
from collections import defaultdict
from datetime import timedelta

def _daily_totals(orders):
    """Build item counts for every date between the first and last order."""
    if not orders:
        return {}, [], []
    start = min(o["ts"].date() for o in orders)
    end = max(o["ts"].date() for o in orders)
    items = sorted({o["item"] for o in orders})
    daily = {}
    day = start
    while day <= end:
        daily[day.isoformat()] = {item: 0 for item in items}
        day += timedelta(days=1)
    for o in orders:
        daily[o["ts"].date().isoformat()][o["item"]] += int(o["qty"])
    return daily, items, sorted(daily)

def forecast(orders: list[dict], days: int = 7) -> dict[str, dict[str, int]]:
    """Predict each item's quantities for the requested dates after the final order date."""
    daily, items, dates = _daily_totals(orders)
    if not dates or days <= 0:
        return {}
    from datetime import date
    last = date.fromisoformat(dates[-1])
    history = [(date.fromisoformat(d), values) for d, values in daily.items()]
    result = {}
    for offset in range(1, days + 1):
        target = last + timedelta(days=offset)
        # Average the most recent 4 observations of this weekday; include zero-sales days.
        same_weekday = [values for d, values in history if d.weekday() == target.weekday()]
        recent = same_weekday[-4:]
        prediction = {}
        for item in items:
            average = sum(day[item] for day in recent) / len(recent) if recent else 0
            prediction[item] = max(0, int(round(average)))
        result[target.isoformat()] = prediction
    return result

def cooking_plan(fc: dict[str, dict[str, int]]) -> list[str]:
    """Create one alphabetically ordered cooking instruction per item."""
    if not fc:
        return []
    dates = sorted(fc)
    items = sorted({item for day in fc.values() for item in day})
    lines = []
    for item in items:
        total = sum(int(fc[d].get(item, 0)) for d in dates)
        best_date = min(dates, key=lambda d: (-int(fc[d].get(item, 0)), d))
        qty = int(fc[best_date].get(item, 0))
        from datetime import date
        weekday = date.fromisoformat(best_date).strftime("%a")
        lines.append(f"{item}: cook {total} over the next {len(dates)} days, most on {weekday} {best_date} ({qty})")
    return lines

def mae(fc: dict[str, dict[str, int]], actual: dict[str, dict[str, int]]) -> float:
    """Mean absolute error across actual date/item values."""
    errors = [abs(fc.get(d, {}).get(i, 0) - q) for d in actual for i, q in actual[d].items()]
    return sum(errors) / len(errors) if errors else 0.0
