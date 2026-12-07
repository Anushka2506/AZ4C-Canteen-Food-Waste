"""Run after generating your personal data to compare three forecasts and fill RESEARCH.md."""
from datetime import date, timedelta
from collections import defaultdict
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from canteen.analysis import clean, load_menu, load_orders
from canteen.forecast import mae

def daily_counts(orders, start, end, items):
    result={}
    d=start
    while d<=end:
        result[d.isoformat()]={i:0 for i in items}
        d+=timedelta(days=1)
    for o in orders:
        key=o["ts"].date().isoformat()
        if key in result: result[key][o["item"]]+=o["qty"]
    return result

def predict(history, target_dates, items, method):
    out={}
    for target in target_dates:
        candidates=[(date.fromisoformat(d),v) for d,v in history.items() if date.fromisoformat(d)<target]
        day_values=[]
        for item in items:
            if method=="same_weekday":
                vals=[v[item] for d,v in candidates if d.weekday()==target.weekday()]
                vals=vals[-4:]
            elif method=="moving_7":
                vals=[v[item] for d,v in candidates[-7:]]
            else: # last week's same weekday
                prev=(target-timedelta(days=7)).isoformat()
                vals=[history.get(prev,{}).get(item,0)]
            value=round(sum(vals)/len(vals)) if vals else 0
            day_values.append((item,max(0,int(value))))
        out[target.isoformat()]=dict(day_values)
    return out

def main():
    menu=load_menu(ROOT/"data"/"menu.csv")
    orders=clean(load_orders(ROOT/"data"/"orders.csv"),menu)
    if not orders:
        raise SystemExit("No clean orders. Check that you generated data with your invitation email.")
    items=sorted({o["item"] for o in orders})
    first=min(o["ts"].date() for o in orders); last=max(o["ts"].date() for o in orders)
    daily=daily_counts(orders,first,last,items)
    if (last-first).days<14: raise SystemExit("Need at least 14 days of data for a 7-day holdout.")
    test_start=last-timedelta(days=6)
    train_end=test_start-timedelta(days=1)
    train={d:v for d,v in daily.items() if date.fromisoformat(d)<=train_end}
    actual={d:v for d,v in daily.items() if date.fromisoformat(d)>=test_start}
    targets=[date.fromisoformat(d) for d in sorted(actual)]
    methods=[("Last week's same weekday","last_week"),("Same-weekday average (last 4)","same_weekday"),("Trailing 7-day moving average","moving_7")]
    scores=[]
    for label,key in methods:
        fc=predict(train,targets,items,key)
        scores.append((label,mae(fc,actual)))
    best=min(scores,key=lambda x:x[1])
    weekday_totals=defaultdict(int)
    for d,vals in daily.items():
        weekday_totals[date.fromisoformat(d).strftime("%A")]+=sum(vals.values())
    busiest=max(weekday_totals,key=weekday_totals.get)
    slowest=min(weekday_totals,key=weekday_totals.get)
    report=f"""# Research note: forecasting the canteen's demand

## 1. What I noticed in the data

The data covers {first.isoformat()} to {last.isoformat()} ({len(daily)} calendar days). Across the full period, {busiest} had the highest total sales ({weekday_totals[busiest]} units) and {slowest} had the lowest ({weekday_totals[slowest]} units). Daily counts include dates with zero orders.

## 2. The methods I compared

I held out the last 7 days ({test_start.isoformat()} to {last.isoformat()}) and trained only on earlier dates. I measured MAE across every held-out date and item; lower is better.

| Method | How it works, in one line | MAE on hidden week |
| --- | --- | ---:|
"""
    for label,score in scores:
        how={"Last week's same weekday":"Forecast each day using the quantity on the same weekday one week earlier.",
             "Same-weekday average (last 4)":"Average up to the last four earlier dates with the same weekday.",
             "Trailing 7-day moving average":"Average each item's total over the previous seven calendar days."}[label]
        report+=f"| {label} | {how} | {score:.3f} |\\n"
    report+=f"""
## 3. What I chose and why

I chose **{best[0]}** because it had the lowest MAE ({best[1]:.3f}) on the held-out week. It is also simple to explain and uses only past orders.

## 4. One number that shows it works

The chosen method's MAE was {best[1]:.3f} units per date/item on the held-out week. This is a historical check, not a guarantee of future demand.

## 5. What I would try next

With more time, I would test exam days, holidays, weather and special events, and compare forecasts across several held-out weeks.
"""
    (ROOT/"RESEARCH.md").write_text(report,encoding="utf-8")
    print(report)
if __name__=="__main__": main()
