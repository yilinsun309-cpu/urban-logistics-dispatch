from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import connection


BASE_DIR = Path(__file__).resolve().parents[5]
SQL_DIR = BASE_DIR / "sql"


INDEXES = [
    "CREATE INDEX idx_order_status_created ON orders_deliveryorder (status, created_at)",
    "CREATE INDEX idx_order_customer_created ON orders_deliveryorder (customer_id, created_at)",
    "CREATE INDEX idx_order_area_status ON orders_deliveryorder (service_area_id, status)",
    "CREATE INDEX idx_order_payment_created ON orders_deliveryorder (payment_status, created_at)",
    "CREATE INDEX idx_order_pickup_station ON orders_deliveryorder (pickup_station_id)",
    "CREATE INDEX idx_order_delivery_station ON orders_deliveryorder (delivery_station_id)",
    "CREATE INDEX idx_order_auto_dispatch_created ON orders_deliveryorder (auto_dispatch_status, created_at)",
    "CREATE INDEX idx_order_dispatch_mode_status ON orders_deliveryorder (dispatch_mode, status)",
    "CREATE INDEX idx_order_area_auto_dispatch ON orders_deliveryorder (service_area_id, auto_dispatch_status)",
    "CREATE INDEX idx_dispatch_driver_status ON dispatch_dispatchtask (driver_id, task_status)",
    "CREATE INDEX idx_dispatch_vehicle_status ON dispatch_dispatchtask (vehicle_id, task_status)",
    "CREATE INDEX idx_dispatch_station_status ON dispatch_dispatchtask (station_id, task_status)",
    "CREATE INDEX idx_driver_status_station ON fleet_driver (status, current_station_id)",
    "CREATE INDEX idx_vehicle_station_type ON fleet_vehicle (station_id, vehicle_type)",
    "CREATE INDEX idx_tracking_order_time ON tracking_trackinglog (order_id, recorded_at)",
    "CREATE INDEX idx_payment_status_paid ON payments_payment (payment_status, paid_at)",
]


VIEWS = [
    """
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
    GROUP BY DATE(o.created_at)
    """,
    """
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
    GROUP BY d.id, d.name, d.status, v.plate_number, d.rating
    """,
    """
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
    GROUP BY a.id, a.city, a.district, a.name
    """,
]


TRIGGERS = [
    "DROP TRIGGER IF EXISTS trg_payment_after_insert",
    "DROP TRIGGER IF EXISTS trg_payment_after_update",
    "DROP TRIGGER IF EXISTS trg_order_fee_before_insert",
    "DROP TRIGGER IF EXISTS trg_order_fee_before_update",
    "DROP TRIGGER IF EXISTS trg_userprofile_phone_before_insert",
    "DROP TRIGGER IF EXISTS trg_userprofile_phone_before_update",
    "DROP TRIGGER IF EXISTS trg_customer_phone_before_insert",
    "DROP TRIGGER IF EXISTS trg_customer_phone_before_update",
    """
    CREATE TRIGGER trg_order_fee_before_insert
    BEFORE INSERT ON orders_deliveryorder
    FOR EACH ROW
    BEGIN
      SET NEW.estimated_fee =
        ROUND(
          8.00 + NEW.distance_km * 2.20 + NEW.weight_kg * 0.80 +
          CASE
            WHEN NEW.priority = 'urgent' THEN 15.00
            WHEN NEW.priority = 'express' THEN 30.00
            ELSE 0.00
          END,
          2
        );
    END
    """,
    """
    CREATE TRIGGER trg_order_fee_before_update
    BEFORE UPDATE ON orders_deliveryorder
    FOR EACH ROW
    BEGIN
      SET NEW.estimated_fee =
        ROUND(
          8.00 + NEW.distance_km * 2.20 + NEW.weight_kg * 0.80 +
          CASE
            WHEN NEW.priority = 'urgent' THEN 15.00
            WHEN NEW.priority = 'express' THEN 30.00
            ELSE 0.00
          END,
          2
        );
    END
    """,
    """
    CREATE TRIGGER trg_payment_after_insert
    AFTER INSERT ON payments_payment
    FOR EACH ROW
    BEGIN
      UPDATE orders_deliveryorder
      SET payment_status = NEW.payment_status
      WHERE id = NEW.order_id;
    END
    """,
    """
    CREATE TRIGGER trg_payment_after_update
    AFTER UPDATE ON payments_payment
    FOR EACH ROW
    BEGIN
      UPDATE orders_deliveryorder
      SET payment_status = NEW.payment_status
      WHERE id = NEW.order_id;
    END
    """,
    """
    CREATE TRIGGER trg_userprofile_phone_before_insert
    BEFORE INSERT ON accounts_userprofile
    FOR EACH ROW
    BEGIN
      IF NEW.phone IS NOT NULL AND NEW.phone <> '' AND NEW.phone NOT REGEXP '^1[3-9][0-9]{9}$' THEN
        SIGNAL SQLSTATE '45000'
          SET MESSAGE_TEXT = '手机号必须是有效的中国大陆手机号，例如 13800000000';
      END IF;
    END
    """,
    """
    CREATE TRIGGER trg_userprofile_phone_before_update
    BEFORE UPDATE ON accounts_userprofile
    FOR EACH ROW
    BEGIN
      IF NEW.phone IS NOT NULL AND NEW.phone <> '' AND NEW.phone NOT REGEXP '^1[3-9][0-9]{9}$' THEN
        SIGNAL SQLSTATE '45000'
          SET MESSAGE_TEXT = '手机号必须是有效的中国大陆手机号，例如 13800000000';
      END IF;
    END
    """,
    """
    CREATE TRIGGER trg_customer_phone_before_insert
    BEFORE INSERT ON customers_customer
    FOR EACH ROW
    BEGIN
      IF NEW.phone IS NULL OR NEW.phone NOT REGEXP '^1[3-9][0-9]{9}$' THEN
        SIGNAL SQLSTATE '45000'
          SET MESSAGE_TEXT = '客户手机号必须是有效的中国大陆手机号，例如 13800000000';
      END IF;
    END
    """,
    """
    CREATE TRIGGER trg_customer_phone_before_update
    BEFORE UPDATE ON customers_customer
    FOR EACH ROW
    BEGIN
      IF NEW.phone IS NULL OR NEW.phone NOT REGEXP '^1[3-9][0-9]{9}$' THEN
        SIGNAL SQLSTATE '45000'
          SET MESSAGE_TEXT = '客户手机号必须是有效的中国大陆手机号，例如 13800000000';
      END IF;
    END
    """,
]


class Command(BaseCommand):
    help = "Install MySQL indexes, views, and triggers used by the logistics application."

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            created_indexes = 0
            for sql in INDEXES:
                try:
                    cursor.execute(sql)
                    created_indexes += 1
                except Exception as exc:
                    if "Duplicate key name" not in str(exc):
                        raise
            for sql in VIEWS:
                cursor.execute(sql)
            for sql in TRIGGERS:
                cursor.execute(sql)

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM information_schema.TRIGGERS
                WHERE TRIGGER_SCHEMA = DATABASE()
                  AND TRIGGER_NAME IN (
                    'trg_payment_after_insert',
                    'trg_payment_after_update',
                    'trg_order_fee_before_insert',
                    'trg_order_fee_before_update',
                    'trg_userprofile_phone_before_insert',
                    'trg_userprofile_phone_before_update',
                    'trg_customer_phone_before_insert',
                    'trg_customer_phone_before_update'
                  )
                """
            )
            trigger_count = cursor.fetchone()[0]

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM information_schema.VIEWS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME IN (
                    'daily_order_summary',
                    'driver_performance_view',
                    'area_order_summary'
                  )
                """
            )
            view_count = cursor.fetchone()[0]

        self.stdout.write(self.style.SUCCESS(f"Indexes checked, newly created: {created_indexes}"))
        self.stdout.write(self.style.SUCCESS(f"Views installed: {view_count}/3"))
        self.stdout.write(self.style.SUCCESS(f"Triggers installed: {trigger_count}/8"))
