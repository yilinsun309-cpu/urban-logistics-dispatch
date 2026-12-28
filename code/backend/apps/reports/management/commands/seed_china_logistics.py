import random
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.db import connection, transaction
from django.utils import timezone

from apps.accounts.models import UserProfile
from apps.customers.models import Customer
from apps.dispatch.models import DispatchTask
from apps.fleet.models import Driver, Vehicle
from apps.orders.models import DeliveryOrder, OrderItem
from apps.payments.models import Payment
from apps.stations.models import ServiceArea, Station
from apps.tracking.models import OrderStatusHistory, TrackingLog


FAMILY_NAMES = "赵钱孙李周吴郑王冯陈褚卫蒋沈韩杨朱秦尤许何吕施张孔曹严华金魏陶姜"
GIVEN_NAMES = ["子涵", "浩然", "一诺", "梓萱", "宇轩", "欣怡", "思源", "雨桐", "明哲", "嘉琪", "俊杰", "诗涵"]
CITY_DISTRICTS = {
    "北京": ["朝阳区", "海淀区", "丰台区", "西城区", "通州区"],
    "上海": ["浦东新区", "徐汇区", "静安区", "闵行区", "宝山区"],
    "广州": ["天河区", "越秀区", "海珠区", "白云区", "番禺区"],
    "深圳": ["南山区", "福田区", "罗湖区", "宝安区", "龙岗区"],
    "杭州": ["西湖区", "上城区", "滨江区", "萧山区", "余杭区"],
    "成都": ["锦江区", "武侯区", "青羊区", "成华区", "高新区"],
}
STREETS = ["人民路", "中山路", "解放路", "建设路", "科技大道", "创新路", "和平路", "长江路"]
BUILDINGS = ["万达广场", "绿地中心", "阳光花园", "时代大厦", "华润中心", "幸福里", "创业园", "物流园"]
ITEMS = ["文件资料", "服装", "电子配件", "生鲜水果", "医药用品", "日用品", "办公设备", "图书"]
PROVINCE_CODES = ["京", "沪", "粤", "浙", "川", "苏", "鄂", "陕", "渝"]


def chinese_name():
    return random.choice(FAMILY_NAMES) + random.choice(GIVEN_NAMES)


def phone():
    return "1" + random.choice(["3", "5", "7", "8", "9"]) + "".join(random.choice("0123456789") for _ in range(9))


def address(city=None, district=None):
    city = city or random.choice(list(CITY_DISTRICTS))
    district = district or random.choice(CITY_DISTRICTS[city])
    return f"{city}{district}{random.choice(STREETS)}{random.randint(1, 399)}号{random.choice(BUILDINGS)}{random.randint(1, 28)}栋{random.randint(101, 2508)}室"


def plate_number():
    return random.choice(PROVINCE_CODES) + random.choice("ABCDEFGHJKLMNPQRSTUVWXYZ") + "".join(random.choice("0123456789ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(5))


def order_number(i):
    return f"CN{timezone.now():%Y%m%d}{i:08d}"


class Command(BaseCommand):
    help = "生成中国城市物流演示数据"

    def add_arguments(self, parser):
        parser.add_argument("--scale", choices=["small", "large"], default="small")
        parser.add_argument("--clear", action="store_true", help="先清空业务数据")

    def handle(self, *args, **options):
        scale = options["scale"]
        counts = {
            "small": {"areas": 12, "stations": 30, "customers": 200, "drivers": 80, "vehicles": 80, "orders": 1000},
            "large": {"areas": 100, "stations": 500, "customers": 20000, "drivers": 5000, "vehicles": 5000, "orders": 80000},
        }[scale]
        if options["clear"]:
            self.clear_data()
        with transaction.atomic():
            self.create_demo_users()
            areas = self.create_areas(counts["areas"])
            stations = self.create_stations(areas, counts["stations"])
            customers = self.create_customers(counts["customers"])
            vehicles = self.create_vehicles(stations, counts["vehicles"])
            drivers = self.create_drivers(stations, vehicles, counts["drivers"])
        self.create_orders(customers, areas, stations, drivers, vehicles, counts["orders"])
        self.spread_demo_timestamps()
        call_command("install_db_objects", verbosity=0)
        self.stdout.write(self.style.SUCCESS("中国物流数据生成完成"))

    def clear_data(self):
        for model in [TrackingLog, OrderStatusHistory, Payment, DispatchTask, OrderItem, DeliveryOrder, Vehicle, Driver, Station, ServiceArea, Customer]:
            model.objects.all().delete()
        User.objects.exclude(is_superuser=True).delete()

    def create_demo_users(self):
        admin, created = User.objects.get_or_create(username="admin", defaults={"is_staff": True, "is_superuser": True})
        if created:
            admin.set_password("admin123456")
            admin.save()
        UserProfile.objects.get_or_create(user=admin, defaults={"role": UserProfile.ROLE_ADMIN, "display_name": "系统管理员", "phone": "13800000000"})
        dispatcher, created = User.objects.get_or_create(username="dispatcher")
        if created:
            dispatcher.set_password("dispatcher123")
            dispatcher.save()
        UserProfile.objects.get_or_create(user=dispatcher, defaults={"role": UserProfile.ROLE_DISPATCHER, "display_name": "调度员王敏", "phone": "13800000001"})
        driver_user, created = User.objects.get_or_create(username="driver")
        if created:
            driver_user.set_password("driver123")
            driver_user.save()
        UserProfile.objects.get_or_create(user=driver_user, defaults={"role": UserProfile.ROLE_DRIVER, "display_name": "司机李强", "phone": "13800000002"})
        customer_user, created = User.objects.get_or_create(username="customer")
        if created:
            customer_user.set_password("customer123")
            customer_user.save()
        UserProfile.objects.get_or_create(user=customer_user, defaults={"role": UserProfile.ROLE_CUSTOMER, "display_name": "客户张婷", "phone": "13800000003"})

    def create_areas(self, count):
        existing = list(ServiceArea.objects.all())
        if len(existing) >= count:
            return existing[:count]
        areas = []
        for i in range(count - len(existing)):
            city = random.choice(list(CITY_DISTRICTS))
            district = random.choice(CITY_DISTRICTS[city])
            areas.append(ServiceArea(name=f"{district}同城配送区{i + 1}", city=city, district=district, description=f"{city}{district}核心配送范围"))
        ServiceArea.objects.bulk_create(areas, ignore_conflicts=True)
        return list(ServiceArea.objects.all()[:count])

    def create_stations(self, areas, count):
        existing = list(Station.objects.all())
        if len(existing) >= count:
            return existing[:count]
        stations = []
        for i in range(count - len(existing)):
            area = random.choice(areas)
            stations.append(Station(service_area=area, name=f"{area.district}第{i + 1}配送站", address=address(area.city, area.district), manager_name=chinese_name(), phone=phone()))
        Station.objects.bulk_create(stations)
        return list(Station.objects.all()[:count])

    def create_customers(self, count):
        existing = list(Customer.objects.all())
        if len(existing) >= count:
            return existing[:count]
        customers = []
        for _ in range(count - len(existing)):
            city = random.choice(list(CITY_DISTRICTS))
            district = random.choice(CITY_DISTRICTS[city])
            customers.append(Customer(name=chinese_name(), phone=phone(), email="", city=city, district=district, default_address=address(city, district), membership_level=random.choice([Customer.LEVEL_NORMAL, Customer.LEVEL_SILVER, Customer.LEVEL_GOLD])))
        Customer.objects.bulk_create(customers, batch_size=2000)
        result = list(Customer.objects.all()[:count])
        customer_user = User.objects.filter(username="customer").first()
        if customer_user and result:
            Customer.objects.filter(pk=result[0].pk).update(user=customer_user, name="张婷", phone="13800000003")
        return list(Customer.objects.all()[:count])

    def create_drivers(self, stations, vehicles, count):
        existing = list(Driver.objects.all())
        if len(existing) >= count:
            return existing[:count]
        drivers = []
        base = Driver.objects.count()
        available_vehicles = vehicles.copy()
        random.shuffle(available_vehicles)
        for i in range(count - len(existing)):
            assigned_vehicle = available_vehicles[i] if i < len(available_vehicles) else None
            current_station = assigned_vehicle.station if assigned_vehicle else random.choice(stations)
            drivers.append(Driver(name=chinese_name(), phone=phone(), license_no=f"DR{base + i + 1:08d}", status=Driver.STATUS_AVAILABLE, rating=Decimal(str(round(random.uniform(3.8, 5.0), 2))), current_station=current_station, assigned_vehicle=assigned_vehicle))
        Driver.objects.bulk_create(drivers, batch_size=2000)
        result = list(Driver.objects.all()[:count])
        driver_user = User.objects.filter(username="driver").first()
        if driver_user and result:
            Driver.objects.filter(pk=result[0].pk).update(user=driver_user, name="李强", phone="13800000002", status=Driver.STATUS_AVAILABLE)
        return list(Driver.objects.all()[:count])

    def create_vehicles(self, stations, count):
        existing = list(Vehicle.objects.all())
        if len(existing) >= count:
            return existing[:count]
        vehicles = []
        seen = set(Vehicle.objects.values_list("plate_number", flat=True))
        while len(vehicles) < count - len(existing):
            plate = plate_number()
            if plate in seen:
                continue
            seen.add(plate)
            vehicles.append(Vehicle(plate_number=plate, vehicle_type=random.choice([Vehicle.TYPE_VAN, Vehicle.TYPE_TRUCK, Vehicle.TYPE_ELECTRIC, Vehicle.TYPE_COLD_CHAIN]), capacity_kg=Decimal(random.choice(["80", "300", "800", "1500", "3000"])), status=random.choice([Vehicle.STATUS_AVAILABLE, Vehicle.STATUS_IN_USE]), station=random.choice(stations)))
        Vehicle.objects.bulk_create(vehicles, batch_size=2000)
        return list(Vehicle.objects.all()[:count])

    def create_orders(self, customers, areas, stations, drivers, vehicles, count):
        existing = DeliveryOrder.objects.count()
        if existing >= count:
            return
        orders = []
        for i in range(existing + 1, count + 1):
            customer = random.choice(customers)
            area = random.choice(areas)
            area_stations = [station for station in stations if station.service_area_id == area.id] or stations
            weight = Decimal(str(round(random.uniform(0.5, 30.0), 2)))
            pickup_station = random.choice(area_stations)
            delivery_candidates = [station for station in area_stations if station.id != pickup_station.id] or area_stations
            delivery_station = random.choice(delivery_candidates)
            distance = DeliveryOrder.estimate_distance(pickup_station, delivery_station)
            priority = random.choice([DeliveryOrder.PRIORITY_NORMAL, DeliveryOrder.PRIORITY_URGENT, DeliveryOrder.PRIORITY_EXPRESS])
            fee = DeliveryOrder.calculate_fee(distance, weight, priority)
            status = random.choices(
                [DeliveryOrder.STATUS_PENDING, DeliveryOrder.STATUS_DISPATCHED, DeliveryOrder.STATUS_DELIVERING, DeliveryOrder.STATUS_DELIVERED],
                weights=[18, 22, 25, 35],
                k=1,
            )[0]
            payment_status = random.choice([DeliveryOrder.PAYMENT_UNPAID, DeliveryOrder.PAYMENT_PAID]) if status == DeliveryOrder.STATUS_PENDING else DeliveryOrder.PAYMENT_PAID
            created_at = timezone.now() - timedelta(days=random.randint(0, 89), minutes=random.randint(0, 1440))
            orders.append(DeliveryOrder(order_number=order_number(i), customer=customer, service_area=area, pickup_station=pickup_station, delivery_station=delivery_station, pickup_address=pickup_station.address, delivery_address=delivery_station.address, pickup_contact_name=chinese_name(), pickup_contact_phone=phone(), delivery_contact_name=chinese_name(), delivery_contact_phone=phone(), status=status, priority=priority, weight_kg=weight, distance_km=distance, estimated_fee=fee, payment_status=payment_status, created_at=created_at))
            if len(orders) >= 2000:
                DeliveryOrder.objects.bulk_create(orders, batch_size=2000)
                orders.clear()
                self.stdout.write(f"orders: {i}/{count}")
        if orders:
            DeliveryOrder.objects.bulk_create(orders, batch_size=2000)
        self.create_order_children(stations, drivers, vehicles)

    def create_order_children(self, stations, drivers, vehicles):
        orders = list(DeliveryOrder.objects.all())
        items, tasks, histories, logs, payments = [], [], [], [], []
        now = timezone.now()
        task_driver_pool = drivers[: max(1, int(len(drivers) * 0.75))]
        for order in orders:
            for _ in range(random.randint(1, 3)):
                items.append(OrderItem(order=order, item_name=random.choice(ITEMS), category=random.choice(["文件", "服装", "电子", "生鲜", "医药", "日用"]), quantity=random.randint(1, 5), weight_kg=Decimal(str(round(random.uniform(0.2, 8.0), 2))), fragile=random.choice([False, False, True])))
            histories.append(OrderStatusHistory(order=order, old_status="", new_status=DeliveryOrder.STATUS_PENDING, remark="订单创建"))
            if order.status != DeliveryOrder.STATUS_PENDING:
                area_drivers = [
                    driver for driver in task_driver_pool
                    if driver.current_station.service_area_id == order.service_area_id and driver.assigned_vehicle
                ] or [driver for driver in task_driver_pool if driver.assigned_vehicle] or task_driver_pool
                driver = random.choice(area_drivers)
                if order.status == DeliveryOrder.STATUS_DISPATCHED:
                    task_status = DispatchTask.STATUS_PENDING
                elif order.status == DeliveryOrder.STATUS_DELIVERING:
                    task_status = DispatchTask.STATUS_DELIVERING
                else:
                    task_status = DispatchTask.STATUS_COMPLETED
                station = driver.current_station
                vehicle = driver.assigned_vehicle or random.choice(vehicles)
                tasks.append(DispatchTask(order=order, driver=driver, vehicle=vehicle, station=station, task_status=task_status))
                flow = [DeliveryOrder.STATUS_DISPATCHED]
                if order.status in [DeliveryOrder.STATUS_DELIVERING, DeliveryOrder.STATUS_DELIVERED]:
                    flow.append(DeliveryOrder.STATUS_DELIVERING)
                if order.status == DeliveryOrder.STATUS_DELIVERED:
                    flow.append(DeliveryOrder.STATUS_DELIVERED)
                previous = DeliveryOrder.STATUS_PENDING
                for status in flow:
                    histories.append(OrderStatusHistory(order=order, old_status=previous, new_status=status, remark="系统模拟状态更新"))
                    previous = status
                for j in range(random.randint(7, 10)):
                    logs.append(TrackingLog(order=order, driver=driver, longitude=Decimal(str(round(random.uniform(113.5, 121.8), 6))), latitude=Decimal(str(round(random.uniform(22.5, 40.1), 6))), location_text=address(), recorded_at=now - timedelta(minutes=15 * j)))
            p_status = Payment.STATUS_UNPAID if order.payment_status == DeliveryOrder.PAYMENT_UNPAID else Payment.STATUS_PAID
            p_method = "" if p_status == Payment.STATUS_UNPAID else random.choice([Payment.METHOD_WECHAT, Payment.METHOD_ALIPAY, Payment.METHOD_BANK_CARD, Payment.METHOD_CASH])
            p_txn = f"PAY{order.order_number}" if p_status == Payment.STATUS_PAID else None
            p_paid_at = order.created_at + timedelta(hours=random.randint(0, 48), minutes=random.randint(0, 59)) if p_status == Payment.STATUS_PAID else None
            payments.append(Payment(order=order, amount=order.estimated_fee, method=p_method, payment_status=p_status, transaction_no=p_txn, paid_at=p_paid_at))
        OrderItem.objects.bulk_create(items, batch_size=3000, ignore_conflicts=True)
        DispatchTask.objects.bulk_create(tasks, batch_size=3000, ignore_conflicts=True)
        OrderStatusHistory.objects.bulk_create(histories, batch_size=3000, ignore_conflicts=True)
        TrackingLog.objects.bulk_create(logs, batch_size=3000, ignore_conflicts=True)
        Payment.objects.bulk_create(payments, batch_size=3000, ignore_conflicts=True)

    def spread_demo_timestamps(self):
        with connection.cursor() as cursor:
            cursor.execute("DROP TRIGGER IF EXISTS trg_payment_after_insert")
            cursor.execute("DROP TRIGGER IF EXISTS trg_payment_after_update")
            cursor.execute(
                """
                UPDATE orders_deliveryorder
                SET created_at = DATE_SUB(
                    DATE_SUB(NOW(), INTERVAL FLOOR(RAND(id) * 90) DAY),
                    INTERVAL FLOOR(RAND(id + 17) * 86400) SECOND
                )
                """
            )
            cursor.execute(
                """
                UPDATE payments_payment p
                JOIN orders_deliveryorder o ON o.id = p.order_id
                SET p.paid_at = CASE
                    WHEN p.payment_status = 'paid'
                    THEN DATE_ADD(o.created_at, INTERVAL FLOOR(RAND(p.id + 23) * 172800) SECOND)
                    ELSE NULL
                END
                """
            )
            cursor.execute(
                """
                UPDATE tracking_trackinglog l
                JOIN orders_deliveryorder o ON o.id = l.order_id
                SET l.recorded_at = DATE_ADD(o.created_at, INTERVAL FLOOR(RAND(l.id + 31) * 259200) SECOND)
                """
            )
            cursor.execute(
                """
                UPDATE tracking_orderstatushistory h
                JOIN orders_deliveryorder o ON o.id = h.order_id
                SET h.changed_at = DATE_ADD(o.created_at, INTERVAL FLOOR(RAND(h.id + 47) * 259200) SECOND)
                """
            )
