from datetime import datetime
from canteen.analysis import clean, top_items, busiest_hour, revenue_by_day

MENU={"Samosa":{"category":"Snacks","price":15.0},"Vada Pav":{"category":"Snacks","price":20.0}}
def make_row(oid, ts, item, qty="1", payment="cash"):
    return {"order_id":oid,"timestamp":ts,"student_id":"S001","item":item,"qty":qty,"price":"999","payment":payment}

def test_tie_breaks_are_deterministic():
    orders=[
      {"item":"Vada Pav","qty":2,"ts":datetime(2026,1,1,10),"price":20},
      {"item":"Samosa","qty":2,"ts":datetime(2026,1,1,9),"price":15},
    ]
    assert top_items(orders,2)==[("Samosa",2),("Vada Pav",2)]
    assert busiest_hour(orders)==9

def test_clean_rejects_invalid_payment_and_keeps_menu_price():
    rows=[make_row("A","2026-01-01 10:00"," samosa ",qty="2",payment=" UPI "),
          make_row("B","2026-01-01 10:00","Vada Pav",payment="wallet")]
    result=clean(rows,MENU)
    assert len(result)==1
    assert result[0]["price"]==15.0 and result[0]["payment"]=="upi"

def test_revenue_by_day_is_sorted_and_rounded():
    orders=[
      {"item":"Samosa","qty":1,"price":15.0,"ts":datetime(2026,1,2,9)},
      {"item":"Samosa","qty":1,"price":15.0,"ts":datetime(2026,1,1,9)},
    ]
    assert revenue_by_day(orders)=={"2026-01-01":15.0,"2026-01-02":15.0}
