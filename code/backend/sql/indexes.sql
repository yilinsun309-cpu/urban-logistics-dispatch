-- Index optimization script for the logistics database.
-- Most indexes are already created by Django migrations; this file is kept for
-- course presentation and manual verification.

CREATE INDEX idx_order_status_created ON orders_deliveryorder (status, created_at);
CREATE INDEX idx_order_customer_created ON orders_deliveryorder (customer_id, created_at);
CREATE INDEX idx_order_area_status ON orders_deliveryorder (service_area_id, status);
CREATE INDEX idx_order_payment_created ON orders_deliveryorder (payment_status, created_at);
CREATE INDEX idx_order_pickup_station ON orders_deliveryorder (pickup_station_id);
CREATE INDEX idx_order_delivery_station ON orders_deliveryorder (delivery_station_id);
CREATE INDEX idx_order_auto_dispatch_created ON orders_deliveryorder (auto_dispatch_status, created_at);
CREATE INDEX idx_order_dispatch_mode_status ON orders_deliveryorder (dispatch_mode, status);
CREATE INDEX idx_order_area_auto_dispatch ON orders_deliveryorder (service_area_id, auto_dispatch_status);

CREATE INDEX idx_dispatch_driver_status ON dispatch_dispatchtask (driver_id, task_status);
CREATE INDEX idx_dispatch_vehicle_status ON dispatch_dispatchtask (vehicle_id, task_status);
CREATE INDEX idx_dispatch_station_status ON dispatch_dispatchtask (station_id, task_status);

CREATE INDEX idx_driver_status_station ON fleet_driver (status, current_station_id);
CREATE INDEX idx_vehicle_station_type ON fleet_vehicle (station_id, vehicle_type);

CREATE INDEX idx_tracking_order_time ON tracking_trackinglog (order_id, recorded_at);
CREATE INDEX idx_payment_status_paid ON payments_payment (payment_status, paid_at);
