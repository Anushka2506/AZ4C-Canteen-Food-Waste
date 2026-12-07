# Research note: forecasting the canteen's demand

## 1. What I noticed in the data

The data covers 2026-07-09 to 2026-09-09 (63 calendar days). Across the full period, Wednesday had the highest total sales (1466 units) and Sunday had the lowest (390 units). Daily counts include dates with zero orders.

## 2. The methods I compared

I held out the last 7 days (2026-09-03 to 2026-09-09) and trained only on earlier dates. I measured MAE across every held-out date and item; lower is better.

| Method | How it works, in one line | MAE on hidden week |
| --- | --- | ---:|
| Last week's same weekday | Forecast each day using the quantity on the same weekday one week earlier. | 4.653 |\n| Same-weekday average (last 4) | Average up to the last four earlier dates with the same weekday. | 3.673 |\n| Trailing 7-day moving average | Average each item's total over the previous seven calendar days. | 4.531 |\n
## 3. What I chose and why

I chose **Same-weekday average (last 4)** because it had the lowest MAE (3.673) on the held-out week. It is also simple to explain and uses only past orders.

## 4. One number that shows it works

The chosen method's MAE was 3.673 units per date/item on the held-out week. This is a historical check, not a guarantee of future demand.

## 5. What I would try next

With more time, I would test exam days, holidays, weather and special events, and compare forecasts across several held-out weeks.
