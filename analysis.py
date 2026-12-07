"""Part A: clean the canteen's orders and answer the manager's questions."""
from __future__ import annotations
import csv
from pathlib import Path
from datetime import datetime
from collections import Counter, defaultdict

PAYMENTS = ("cash", "upi", "card")

def load_menu(path: str | Path) -> dict[str, dict]:
    """The menu as {item: {"category": str, "price": float}}."""
    with open(path, newline="", encoding="utf-8") as f:
        return {r["item"]: {"category": r["category"], "price": float(r["price"])} for r in csv.DictReader(f)}

def load_orders(path: str | Path) -> list[dict]:
    """Read every raw CSV row as a dict of strings, preserving file order."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def clean(rows: list[dict], menu: dict[str, dict]) -> list[dict]:
    """Remove duplicates/broken rows, normalize fields, and use menu prices."""
    normalized_menu = {" ".join(name.split()).casefold(): name for name in menu}
    seen, result = set(), []
    for row in rows:
        order_id = str(row.get("order_id", "")).strip()
        if not order_id or order_id in seen:
            continue
        seen.add(order_id)
        raw_ts = str(row.get("timestamp", "")).strip()
        ts = None
        for fmt in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M"):
            try:
                ts = datetime.strptime(raw_ts, fmt)
                break
            except ValueError:
                pass
        if ts is None:
            continue
        try:
            qty = int(str(row.get("qty", "")).strip())
        except (ValueError, TypeError):
            continue
        if qty <= 0 or str(row.get("qty", "")).strip() not in (str(qty), f"+{qty}"):
            continue
        raw_item = " ".join(str(row.get("item", "")).split()).casefold()
        item = normalized_menu.get(raw_item)
        if item is None:
            continue
        payment = str(row.get("payment", "")).strip().lower()
        if payment not in PAYMENTS:
            continue
        result.append({
            "order_id": order_id, "ts": ts,
            "student_id": str(row.get("student_id", "")).strip(),
            "item": item, "qty": qty, "payment": payment,
            "price": float(menu[item]["price"])
        })
    return result

def total_revenue(orders: list[dict]) -> float:
    return round(sum(o["qty"] * o["price"] for o in orders), 2)

def top_items(orders: list[dict], n: int = 3) -> list[tuple[str, int]]:
    quantities = Counter()
    for o in orders:
        quantities[o["item"]] += o["qty"]
    return sorted(quantities.items(), key=lambda x: (-x[1], x[0]))[:max(0, n)]

def busiest_hour(orders: list[dict]) -> int:
    counts = Counter(o["ts"].hour for o in orders)
    if not counts:
        return 0
    max_count = max(counts.values())
    return min(hour for hour, count in counts.items() if count == max_count)

def revenue_by_day(orders: list[dict]) -> dict[str, float]:
    totals = defaultdict(float)
    for o in orders:
        totals[o["ts"].strftime("%Y-%m-%d")] += o["qty"] * o["price"]
    return {day: round(totals[day], 2) for day in sorted(totals)}
