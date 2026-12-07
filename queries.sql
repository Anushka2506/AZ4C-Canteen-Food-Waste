-- Part B: five SQLite queries

-- Q1 Revenue per menu category, highest first.
SELECT m.category, ROUND(SUM(o.qty * m.price), 2) AS revenue
FROM orders o JOIN menu m ON m.item = o.item
GROUP BY m.category
ORDER BY revenue DESC, m.category;

-- Q2 Top 5 students by money spent.
SELECT o.student_id, ROUND(SUM(o.qty * m.price), 2) AS spent
FROM orders o JOIN menu m ON m.item = o.item
GROUP BY o.student_id
ORDER BY spent DESC, o.student_id
LIMIT 5;

-- Q3 Menu items nobody ordered.
SELECT m.item
FROM menu m LEFT JOIN orders o ON o.item = m.item
WHERE o.item IS NULL
ORDER BY m.item;

-- Q4 For each day, item sold most by quantity (alphabetical tie-break).
WITH totals AS (
    SELECT day, item, SUM(qty) AS qty
    FROM orders
    GROUP BY day, item
), ranked AS (
    SELECT day, item, qty,
           ROW_NUMBER() OVER (PARTITION BY day ORDER BY qty DESC, item ASC) AS rn
    FROM totals
)
SELECT day, item, qty
FROM ranked
WHERE rn = 1
ORDER BY day;

-- Q5 Share of orders (order count) paid by each method, percentage.
SELECT payment,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders), 1) AS pct
FROM orders
GROUP BY payment
ORDER BY pct DESC, payment;
