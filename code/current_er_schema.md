# Current ER Design and Schema

This document describes the current Django models and the corresponding MySQL tables used by the logistics management system in this folder.

## Database

- DBMS: MySQL
- Database name: `urban_demo`
- Django project path: `backend/`
- Current exported schema file: `backend/sql/schema_create_tables.sql`

## Main Entities

| ER entity | Django model | MySQL table | Primary key |
| --- | --- | --- | --- |
| User | `django.contrib.auth.models.User` | `auth_user` | `id` |
| UserProfile | `accounts.UserProfile` | `accounts_userprofile` | `id` |
| Customer | `customers.Customer` | `customers_customer` | `id` |
| ServiceArea | `stations.ServiceArea` | `stations_servicearea` | `id` |
| Station | `stations.Station` | `stations_station` | `id` |
| Driver | `fleet.Driver` | `fleet_driver` | `id` |
| Vehicle | `fleet.Vehicle` | `fleet_vehicle` | `id` |
| DeliveryOrder | `orders.DeliveryOrder` | `orders_deliveryorder` | `id` |
| OrderItem | `orders.OrderItem` | `orders_orderitem` | `id` |
| DispatchTask | `dispatch.DispatchTask` | `dispatch_dispatchtask` | `id` |
| Payment | `payments.Payment` | `payments_payment` | `id` |
| OrderStatusHistory | `tracking.OrderStatusHistory` | `tracking_orderstatushistory` | `id` |
| TrackingLog | `tracking.TrackingLog` | `tracking_trackinglog` | `id` |

## Main Relationships

| Relationship | Cardinality | Django field / MySQL FK |
| --- | --- | --- |
| User - UserProfile | 1:1 | `accounts_userprofile.user_id -> auth_user.id` |
| User - Customer | 1:0..1 | `customers_customer.user_id -> auth_user.id` |
| User - Driver | 1:0..1 | `fleet_driver.user_id -> auth_user.id` |
| Customer - DeliveryOrder | 1:N | `orders_deliveryorder.customer_id -> customers_customer.id` |
| ServiceArea - Station | 1:N | `stations_station.service_area_id -> stations_servicearea.id` |
| ServiceArea - DeliveryOrder | 1:N | `orders_deliveryorder.service_area_id -> stations_servicearea.id` |
| Station - DeliveryOrder as pickup station | 1:N optional | `orders_deliveryorder.pickup_station_id -> stations_station.id` |
| Station - DeliveryOrder as delivery station | 1:N optional | `orders_deliveryorder.delivery_station_id -> stations_station.id` |
| Station - Driver | 1:N | `fleet_driver.current_station_id -> stations_station.id` |
| Station - Vehicle | 1:N | `fleet_vehicle.station_id -> stations_station.id` |
| Driver - Vehicle | 1:0..1 | `fleet_driver.assigned_vehicle_id -> fleet_vehicle.id` |
| DeliveryOrder - OrderItem | 1:N | `orders_orderitem.order_id -> orders_deliveryorder.id` |
| DeliveryOrder - Payment | 1:1 | `payments_payment.order_id -> orders_deliveryorder.id` |
| DeliveryOrder - DispatchTask | 1:0..1 | `dispatch_dispatchtask.order_id -> orders_deliveryorder.id` |
| Driver - DispatchTask | 1:N | `dispatch_dispatchtask.driver_id -> fleet_driver.id` |
| Vehicle - DispatchTask | 1:N | `dispatch_dispatchtask.vehicle_id -> fleet_vehicle.id` |
| Station - DispatchTask | 1:N | `dispatch_dispatchtask.station_id -> stations_station.id` |
| User - DispatchTask as assigner | 1:N optional | `dispatch_dispatchtask.assigned_by_id -> auth_user.id` |
| DeliveryOrder - OrderStatusHistory | 1:N | `tracking_orderstatushistory.order_id -> orders_deliveryorder.id` |
| User - OrderStatusHistory as operator | 1:N optional | `tracking_orderstatushistory.changed_by_id -> auth_user.id` |
| DeliveryOrder - TrackingLog | 1:N | `tracking_trackinglog.order_id -> orders_deliveryorder.id` |
| Driver - TrackingLog | 1:N optional | `tracking_trackinglog.driver_id -> fleet_driver.id` |

## User Role Design

The current MySQL schema does not implement a physical ISA table hierarchy for four user types. Instead, it uses:

- `auth_user` as the common account table.
- `accounts_userprofile.role` to distinguish `admin`, `dispatcher`, `driver`, and `customer`.
- Optional one-to-one profile tables:
  - `customers_customer.user_id` for customer-specific information.
  - `fleet_driver.user_id` for driver-specific information.

Conceptually, the project can be explained as an ISA-like specialization of `User`, but physically it is implemented as role + optional one-to-one profile tables rather than four subtype tables.

## Important Constraints

- `DeliveryOrder.order_number` is unique.
- `DeliveryOrder` stores `dispatch_mode`, `auto_dispatch_status`, `dispatch_review_reason`, and `auto_dispatch_attempted_at` for the automatic-dispatch and dispatcher-review workflow.
- `Payment.order_id` is unique, so one order has at most one payment record.
- `DispatchTask.order_id` is unique, so one order has at most one dispatch task.
- `Driver.assigned_vehicle_id` is unique and nullable, so one vehicle can be bound to at most one driver.
- `Customer`, `ServiceArea`, `Station`, `Driver`, and `Vehicle` use foreign keys to protect important operational relationships.
- Pending unpaid orders can be deleted by allowed users; paid or dispatched orders are protected by application logic.
- Dispatching requires the order to be `pending` and `paid`.
- Driver acceptance requires the order to be `dispatched` and `paid`.
- Delivery completion requires the order to be `delivering`.

## Current Status Values

`DeliveryOrder.status`

- `pending`: pending / not dispatched
- `dispatched`: dispatched, waiting for driver acceptance
- `delivering`: in delivery
- `delivered`: delivered

`DeliveryOrder.payment_status` and `Payment.payment_status`

- `unpaid`
- `paid`

`DispatchTask.task_status`

- `pending`: assigned, waiting for driver acceptance
- `delivering`: driver accepted and delivering
- `completed`: delivery completed

`Driver.status`

- `available`
- `assigned`
- `delivering`

`Vehicle.status`

- `available`
- `in_use`

## SQL Files

- `backend/sql/schema_create_tables.sql`: current MySQL `CREATE TABLE` export.
- `backend/sql/indexes.sql`: important index examples for search/delete performance.
- `backend/sql/views.sql`: dashboard/statistical SQL views.
- `backend/sql/triggers.sql`: optional trigger demonstrations for fee and payment consistency.
- `backend/sql/performance_queries.sql`: common queries for performance demonstration.
