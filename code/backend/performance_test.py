import os
import time

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.db import connection, transaction
from django.utils import timezone

from apps.customers.models import Customer
from apps.fleet.models import Driver
from apps.orders.models import DeliveryOrder
from apps.payments.models import Payment
from apps.stations.models import ServiceArea, Station


def main():


    customer = Customer.objects.first()
    area = ServiceArea.objects.first()
    stations = list(Station.objects.filter(service_area=area)[:2])
    if len(stations) < 2:
        stations = list(Station.objects.all()[:2])
    if not customer or not area or len(stations) < 2:
        raise SystemExit("Not enough seed data for performance test.")

    driver = Driver.objects.first()
    order_number = "PERF" + timezone.now().strftime("%Y%m%d%H%M%S%f")
    results = []

    print("Logistics Performance Test - Actual MySQL Operations")
    print(f"Test time: {timezone.localtime().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Test order_number: {order_number}")
    print(
        f"Customer ID: {customer.id}, Service Area ID: {area.id}, "
        f"Pickup Station ID: {stations[0].id}, Delivery Station ID: {stations[1].id}"
    )
    print()

    with connection.cursor() as cursor:
        print("[1] INSERT test order into orders_deliveryorder")
        print(
            "SQL: INSERT INTO orders_deliveryorder "
            "(order_number, customer_id, service_area_id, status, priority, "
            "weight_kg, estimated_fee, payment_status, ...) VALUES (...)"
        )
        start = time.perf_counter()
        cursor.execute(
            """
            INSERT INTO orders_deliveryorder
            (order_number, customer_id, service_area_id, pickup_station_id, delivery_station_id,
             pickup_address, delivery_address, pickup_contact_name, pickup_contact_phone,
             delivery_contact_name, delivery_contact_phone, status, priority, weight_kg,
             distance_km, estimated_fee, payment_status, dispatch_mode, auto_dispatch_status,
             dispatch_review_reason, auto_dispatch_attempted_at, created_at, updated_at)
            VALUES
            (%s, %s, %s, %s, %s,
             %s, %s, %s, %s,
             %s, %s, 'pending', 'normal', 5.00,
             12.50, 35.00, 'unpaid', 'manual', 'not_attempted',
             '', NULL, NOW(6), NOW(6))
            """,
            [
                order_number,
                customer.id,
                area.id,
                stations[0].id,
                stations[1].id,
                stations[0].address,
                stations[1].address,
                "Perf Sender",
                "13800001111",
                "Perf Receiver",
                "13800002222",
            ],
        )
        order_id = cursor.lastrowid
        elapsed = time.perf_counter() - start
        results.append(("Insert test order", elapsed))
        print(f"Inserted order id: {order_id}; affected rows: {cursor.rowcount}; elapsed: {elapsed:.6f} seconds")
        print()

    with connection.cursor() as cursor:
        print("[2] INSERT corresponding unpaid payment into payments_payment")
        print(
            "SQL: INSERT INTO payments_payment "
            "(order_id, amount, method, payment_status, paid_at, transaction_no) VALUES (...)"
        )
        cursor.execute(
            """
            INSERT INTO payments_payment
            (order_id, amount, method, payment_status, paid_at, transaction_no)
            VALUES (%s, 35.00, '', 'unpaid', NULL, NULL)
            """,
            [order_id],
        )
        payment_id = cursor.lastrowid
        print(f"Inserted payment id: {payment_id}; affected rows: {cursor.rowcount}")
        print()

    def timed_query(label, sql, params=None, display_sql=""):
        print(label)
        if display_sql:
            print("SQL: " + display_sql)
        start = time.perf_counter()
        with connection.cursor() as cursor:
            cursor.execute(sql, params or [])
            rows = cursor.fetchall()
        elapsed = time.perf_counter() - start
        results.append((label.split("] ", 1)[-1], elapsed))
        print(f"Returned rows: {len(rows)}; elapsed: {elapsed:.6f} seconds")
        print()

    timed_query(
        "[3] SELECT customer order history",
        """
        SELECT order_number, status, payment_status, created_at, estimated_fee
        FROM orders_deliveryorder
        WHERE customer_id = %s
        ORDER BY created_at DESC
        LIMIT 50
        """,
        [customer.id],
        "SELECT order_number, status, payment_status, created_at, estimated_fee "
        "FROM orders_deliveryorder WHERE customer_id = ? ORDER BY created_at DESC LIMIT 50",
    )

    if driver:
        timed_query(
            "[4] SELECT driver active tasks",
            """
            SELECT id, order_id, task_status, assigned_at
            FROM dispatch_dispatchtask
            WHERE driver_id = %s
              AND task_status IN ('pending', 'delivering')
            ORDER BY assigned_at DESC
            LIMIT 50
            """,
            [driver.id],
            "SELECT id, order_id, task_status, assigned_at FROM dispatch_dispatchtask "
            "WHERE driver_id = ? AND task_status IN ('pending','delivering') "
            "ORDER BY assigned_at DESC LIMIT 50",
        )

    timed_query(
        "[5] SELECT tracking logs for one order",
        """
        SELECT location_text, longitude, latitude, recorded_at
        FROM tracking_trackinglog
        WHERE order_id = (SELECT order_id FROM tracking_trackinglog LIMIT 1)
        ORDER BY recorded_at ASC
        LIMIT 100
        """,
        display_sql=(
            "SELECT location_text, longitude, latitude, recorded_at FROM tracking_trackinglog "
            "WHERE order_id = (...) ORDER BY recorded_at ASC LIMIT 100"
        ),
    )

    Payment.objects.filter(id=payment_id).delete()
    with connection.cursor() as cursor:
        print("[6] DELETE unpaid and undispatched test order")
        print(
            "SQL: DELETE FROM orders_deliveryorder WHERE id = ? "
            "AND payment_status = 'unpaid' AND status = 'pending' AND id NOT IN (...)"
        )
        start = time.perf_counter()
        cursor.execute(
            """
            DELETE FROM orders_deliveryorder
            WHERE id = %s
              AND payment_status = 'unpaid'
              AND status = 'pending'
              AND id NOT IN (SELECT order_id FROM dispatch_dispatchtask)
            """,
            [order_id],
        )
        elapsed = time.perf_counter() - start
        results.append(("Delete test order", elapsed))
        print(f"Deleted order id: {order_id}; affected rows: {cursor.rowcount}; elapsed: {elapsed:.6f} seconds")
        print()

    print("Summary")
    for label, elapsed in results:
        print(f"- {label}: {elapsed:.6f} seconds")



if __name__ == "__main__":
    with transaction.atomic():
        main()
        transaction.set_rollback(True)
