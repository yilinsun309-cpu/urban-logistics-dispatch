-- Daily order summary view for admin dashboard and SQL presentation.
CREATE OR REPLACE VIEW daily_order_summary AS
SELECT
  DATE(o.created_at) AS order_date,
  COUNT(*) AS total_orders,
  SUM(o.status = 'pending') AS pending_orders,
  SUM(o.status = 'dispatched') AS dispatched_orders,
  SUM(o.status = 'delivering') AS delivering_orders,
  SUM(o.status = 'delivered') AS delivered_orders,
  COALESCE(SUM(o.estimated_fee), 0) AS estimated_revenue,
  COALESCE(SUM(CASE WHEN p.payment_status = 'paid' THEN p.amount ELSE 0 END), 0) AS paid_revenue
FROM orders_deliveryorder o
LEFT JOIN payments_payment p ON p.order_id = o.id
GROUP BY DATE(o.created_at);

-- Driver performance view: task status counts and bound vehicle information.
CREATE OR REPLACE VIEW driver_performance_view AS
SELECT
  d.id AS driver_id,
  d.name AS driver_name,
  d.status AS driver_status,
  v.plate_number,
  COUNT(t.id) AS task_count,
  SUM(t.task_status = 'pending') AS pending_count,
  SUM(t.task_status = 'delivering') AS delivering_count,
  SUM(t.task_status = 'completed') AS completed_count,
  d.rating AS rating
FROM fleet_driver d
LEFT JOIN fleet_vehicle v ON v.id = d.assigned_vehicle_id
LEFT JOIN dispatch_dispatchtask t ON t.driver_id = d.id
GROUP BY d.id, d.name, d.status, v.plate_number, d.rating;

-- Service area order summary view for comparing city/district operations.
CREATE OR REPLACE VIEW area_order_summary AS
SELECT
  a.id AS area_id,
  a.city,
  a.district,
  a.name AS area_name,
  COUNT(o.id) AS order_count,
  SUM(o.status = 'delivered') AS delivered_count,
  COALESCE(SUM(o.estimated_fee), 0) AS estimated_revenue
FROM stations_servicearea a
LEFT JOIN orders_deliveryorder o ON o.service_area_id = a.id
GROUP BY a.id, a.city, a.district, a.name;
