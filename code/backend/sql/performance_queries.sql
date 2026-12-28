-- 1. Query order details by order number.
SELECT
  o.order_number,
  c.name AS customer_name,
  o.status,
  o.payment_status,
  o.pickup_address,
  o.delivery_address,
  o.estimated_fee
FROM orders_deliveryorder o
JOIN customers_customer c ON c.id = o.customer_id
WHERE o.order_number = 'CN20260521000001';

-- 2. Query a customer's order history.
SELECT o.order_number, o.status, o.payment_status, o.created_at, o.estimated_fee
FROM orders_deliveryorder o
WHERE o.customer_id = 1
ORDER BY o.created_at DESC
LIMIT 50;

-- 3. Query a driver's tasks and bound vehicles.
SELECT
  d.name AS driver_name,
  v.plate_number,
  o.order_number,
  t.task_status,
  t.assigned_at,
  t.accepted_at,
  t.completed_at
FROM dispatch_dispatchtask t
JOIN fleet_driver d ON d.id = t.driver_id
JOIN fleet_vehicle v ON v.id = t.vehicle_id
JOIN orders_deliveryorder o ON o.id = t.order_id
WHERE t.driver_id = 1
ORDER BY t.assigned_at DESC
LIMIT 50;

-- 4. Query order status history.
SELECT old_status, new_status, remark, changed_at
FROM tracking_orderstatushistory
WHERE order_id = 1
ORDER BY changed_at ASC;

-- 5. Query tracking logs of one order.
SELECT location_text, longitude, latitude, recorded_at
FROM tracking_trackinglog
WHERE order_id = 1
ORDER BY recorded_at ASC;

-- 6. Summarize orders and estimated revenue by service area.
SELECT city, district, area_name, order_count, delivered_count, estimated_revenue
FROM area_order_summary
ORDER BY order_count DESC
LIMIT 20;

-- 7. Query paid revenue in the last 7 days.
SELECT DATE(p.paid_at) AS paid_date, SUM(p.amount) AS paid_revenue
FROM payments_payment p
WHERE p.payment_status = 'paid'
  AND p.paid_at >= DATE_SUB(CURRENT_DATE, INTERVAL 7 DAY)
GROUP BY DATE(p.paid_at)
ORDER BY paid_date;
