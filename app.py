"""Part C (stretch): a small API over the cleaned canteen data."""
from __future__ import annotations
from pathlib import Path
from fastapi import FastAPI, HTTPException
from canteen.analysis import busiest_hour, clean, load_menu, load_orders, top_items, total_revenue

ROOT=Path(__file__).resolve().parents[1]
app=FastAPI(title="Canteen")

def orders():
    menu=load_menu(ROOT/"data"/"menu.csv")
    return clean(load_orders(ROOT/"data"/"orders.csv"),menu)

@app.get("/summary")
def summary():
    data=orders()
    return {"total_revenue":total_revenue(data),"busiest_hour":busiest_hour(data),
            "top_items":[{"item":item,"qty":qty} for item,qty in top_items(data,3)]}

@app.get("/items/{name}")
def item(name: str):
    menu=load_menu(ROOT/"data"/"menu.csv")
    match=next((item_name for item_name in menu if item_name.casefold()==name.strip().casefold()),None)
    if match is None:
        raise HTTPException(404,"Item not found")
    data=[o for o in orders() if o["item"]==match]
    return {"item":match,"qty":sum(o["qty"] for o in data),
            "revenue":total_revenue(data)}
