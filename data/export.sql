SELECT o.id AS order_id, o.service_area_id AS area_id, o.status, o.priority,
 o.distance_km, o.weight_kg, o.estimated_fee, o.payment_status,
 p.payment_status AS payment_record, p.amount, t.task_status
FROM orders_deliveryorder o
LEFT JOIN payments_payment p ON p.order_id=o.id
LEFT JOIN dispatch_dispatchtask t ON t.order_id=o.id
ORDER BY o.id;
