-- Complete CREATE TABLE schema exported from the current MySQL database
-- Source: urban_demo used by the Django project in this folder
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS `accounts_userprofile`;
CREATE TABLE `accounts_userprofile` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `role` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `display_name` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  KEY `accounts_userprofile_role_f557a06b` (`role`),
  KEY `accounts_userprofile_phone_8e09b259` (`phone`),
  KEY `accounts_us_role_e05d98_idx` (`role`,`created_at`),
  CONSTRAINT `accounts_userprofile_user_id_92240672_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=36 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `auth_group`;
CREATE TABLE `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `auth_group_permissions`;
CREATE TABLE `auth_group_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `auth_permission`;
CREATE TABLE `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=81 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `auth_user`;
CREATE TABLE `auth_user` (
  `id` int NOT NULL AUTO_INCREMENT,
  `password` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `first_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `last_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(254) COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `auth_user_groups`;
CREATE TABLE `auth_user_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`),
  CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `auth_user_user_permissions`;
CREATE TABLE `auth_user_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `customers_customer`;
CREATE TABLE `customers_customer` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(254) COLLATE utf8mb4_unicode_ci NOT NULL,
  `city` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `district` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `default_address` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `membership_level` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `user_id` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  KEY `customers_customer_name_427cefae` (`name`),
  KEY `customers_customer_phone_01182399` (`phone`),
  KEY `customers_customer_city_56690332` (`city`),
  KEY `customers_customer_district_a663cf93` (`district`),
  KEY `customers_c_city_ce45c9_idx` (`city`,`district`),
  CONSTRAINT `customers_customer_user_id_a9568d6c_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=1212 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `dispatch_dispatchtask`;
CREATE TABLE `dispatch_dispatchtask` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `task_status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `assigned_at` datetime(6) NOT NULL,
  `accepted_at` datetime(6) DEFAULT NULL,
  `completed_at` datetime(6) DEFAULT NULL,
  `assigned_by_id` int DEFAULT NULL,
  `driver_id` bigint NOT NULL,
  `order_id` bigint NOT NULL,
  `station_id` bigint NOT NULL,
  `vehicle_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `order_id` (`order_id`),
  KEY `dispatch_dispatchtask_assigned_by_id_c0ae23c0_fk_auth_user_id` (`assigned_by_id`),
  KEY `dispatch_dispatchtask_task_status_c65a0a3a` (`task_status`),
  KEY `dispatch_dispatchtask_assigned_at_bb418c09` (`assigned_at`),
  KEY `dispatch_dispatchtask_completed_at_a20d24b1` (`completed_at`),
  KEY `dispatch_di_driver__81b8bc_idx` (`driver_id`,`task_status`),
  KEY `dispatch_di_vehicle_bc0c07_idx` (`vehicle_id`,`task_status`),
  KEY `dispatch_di_station_9b6d59_idx` (`station_id`,`task_status`),
  KEY `dispatch_di_task_st_3a92c1_idx` (`task_status`,`assigned_at`),
  CONSTRAINT `dispatch_dispatchtas_order_id_f31f6b1f_fk_orders_de` FOREIGN KEY (`order_id`) REFERENCES `orders_deliveryorder` (`id`),
  CONSTRAINT `dispatch_dispatchtask_assigned_by_id_c0ae23c0_fk_auth_user_id` FOREIGN KEY (`assigned_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `dispatch_dispatchtask_driver_id_57996577_fk_fleet_driver_id` FOREIGN KEY (`driver_id`) REFERENCES `fleet_driver` (`id`),
  CONSTRAINT `dispatch_dispatchtask_station_id_c9cfa492_fk_stations_station_id` FOREIGN KEY (`station_id`) REFERENCES `stations_station` (`id`),
  CONSTRAINT `dispatch_dispatchtask_vehicle_id_835462c2_fk_fleet_vehicle_id` FOREIGN KEY (`vehicle_id`) REFERENCES `fleet_vehicle` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4472 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `django_admin_log`;
CREATE TABLE `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext COLLATE utf8mb4_unicode_ci,
  `object_repr` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_auth_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `django_content_type`;
CREATE TABLE `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `model` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `django_migrations`;
CREATE TABLE `django_migrations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=43 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `django_session`;
CREATE TABLE `django_session` (
  `session_key` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `session_data` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `fleet_driver`;
CREATE TABLE `fleet_driver` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `license_no` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `rating` decimal(3,2) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `current_station_id` bigint NOT NULL,
  `user_id` int DEFAULT NULL,
  `assigned_vehicle_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `license_no` (`license_no`),
  UNIQUE KEY `user_id` (`user_id`),
  UNIQUE KEY `assigned_vehicle_id` (`assigned_vehicle_id`),
  KEY `fleet_driver_current_station_id_76d3b97e_fk_stations_station_id` (`current_station_id`),
  KEY `fleet_driver_name_3ea61eef` (`name`),
  KEY `fleet_driver_phone_214e0453` (`phone`),
  KEY `fleet_driver_status_0c7b36f1` (`status`),
  KEY `fleet_drive_status_c427b0_idx` (`status`,`current_station_id`),
  KEY `fleet_drive_phone_7fe99f_idx` (`phone`,`name`),
  CONSTRAINT `fleet_driver_assigned_vehicle_id_ddd0f6b2_fk_fleet_vehicle_id` FOREIGN KEY (`assigned_vehicle_id`) REFERENCES `fleet_vehicle` (`id`),
  CONSTRAINT `fleet_driver_current_station_id_76d3b97e_fk_stations_station_id` FOREIGN KEY (`current_station_id`) REFERENCES `stations_station` (`id`),
  CONSTRAINT `fleet_driver_user_id_cee1be24_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=488 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `fleet_vehicle`;
CREATE TABLE `fleet_vehicle` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `plate_number` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `vehicle_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `capacity_kg` decimal(10,2) NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `station_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `plate_number` (`plate_number`),
  KEY `fleet_vehic_status_175329_idx` (`status`,`station_id`),
  KEY `fleet_vehic_vehicle_3796c3_idx` (`vehicle_type`,`status`),
  KEY `fleet_vehicle_station_id_7be9120f_fk_stations_station_id` (`station_id`),
  KEY `fleet_vehicle_vehicle_type_2fa1c5a4` (`vehicle_type`),
  KEY `fleet_vehicle_status_bcda10a9` (`status`),
  CONSTRAINT `fleet_vehicle_station_id_7be9120f_fk_stations_station_id` FOREIGN KEY (`station_id`) REFERENCES `stations_station` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=492 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `orders_deliveryorder`;
CREATE TABLE `orders_deliveryorder` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `order_number` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `pickup_address` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `delivery_address` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `pickup_contact_name` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `pickup_contact_phone` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `delivery_contact_name` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `delivery_contact_phone` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `priority` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `weight_kg` decimal(10,2) NOT NULL,
  `distance_km` decimal(10,2) NOT NULL,
  `estimated_fee` decimal(10,2) NOT NULL,
  `payment_status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `dispatch_mode` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `auto_dispatch_status` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `dispatch_review_reason` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `auto_dispatch_attempted_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `customer_id` bigint NOT NULL,
  `service_area_id` bigint NOT NULL,
  `delivery_station_id` bigint DEFAULT NULL,
  `pickup_station_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `order_number` (`order_number`),
  KEY `orders_deli_status_2ad15d_idx` (`status`,`created_at`),
  KEY `orders_deli_custome_3364fa_idx` (`customer_id`,`created_at`),
  KEY `orders_deli_service_891f97_idx` (`service_area_id`,`status`),
  KEY `orders_deli_payment_37d506_idx` (`payment_status`,`created_at`),
  KEY `orders_deliveryorder_pickup_contact_phone_646e1da4` (`pickup_contact_phone`),
  KEY `orders_deliveryorder_delivery_contact_phone_9b985856` (`delivery_contact_phone`),
  KEY `orders_deliveryorder_status_60b00f57` (`status`),
  KEY `orders_deliveryorder_priority_de95e22f` (`priority`),
  KEY `orders_deliveryorder_payment_status_efcbd1b0` (`payment_status`),
  KEY `orders_deliveryorder_dispatch_mode_idx` (`dispatch_mode`),
  KEY `orders_deliveryorder_auto_dispatch_status_idx` (`auto_dispatch_status`),
  KEY `orders_deliveryorder_auto_dispatch_attempted_at_idx` (`auto_dispatch_attempted_at`),
  KEY `orders_deli_auto_di_e5b137_idx` (`auto_dispatch_status`,`created_at`),
  KEY `orders_deli_dispatc_1dac5e_idx` (`dispatch_mode`,`status`),
  KEY `orders_deli_service_639ad7_idx` (`service_area_id`,`auto_dispatch_status`),
  KEY `orders_deliveryorder_created_at_e9136986` (`created_at`),
  KEY `orders_deliveryorder_delivery_station_id_7dbfc66f_fk_stations_` (`delivery_station_id`),
  KEY `orders_deliveryorder_pickup_station_id_bff5c7d9_fk_stations_` (`pickup_station_id`),
  CONSTRAINT `orders_deliveryorder_customer_id_60ba5340_fk_customers` FOREIGN KEY (`customer_id`) REFERENCES `customers_customer` (`id`),
  CONSTRAINT `orders_deliveryorder_delivery_station_id_7dbfc66f_fk_stations_` FOREIGN KEY (`delivery_station_id`) REFERENCES `stations_station` (`id`),
  CONSTRAINT `orders_deliveryorder_pickup_station_id_bff5c7d9_fk_stations_` FOREIGN KEY (`pickup_station_id`) REFERENCES `stations_station` (`id`),
  CONSTRAINT `orders_deliveryorder_service_area_id_cf3a6f2f_fk_stations_` FOREIGN KEY (`service_area_id`) REFERENCES `stations_servicearea` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6021 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `orders_orderitem`;
CREATE TABLE `orders_orderitem` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `item_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `category` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `quantity` int unsigned NOT NULL,
  `weight_kg` decimal(10,2) NOT NULL,
  `fragile` tinyint(1) NOT NULL,
  `remark` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `order_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `orders_orde_order_i_120a76_idx` (`order_id`,`category`),
  KEY `orders_orderitem_category_b563b2a5` (`category`),
  KEY `orders_orderitem_fragile_aadcffc5` (`fragile`),
  CONSTRAINT `orders_orderitem_order_id_fe61a34d_fk_orders_deliveryorder_id` FOREIGN KEY (`order_id`) REFERENCES `orders_deliveryorder` (`id`),
  CONSTRAINT `orders_orderitem_chk_1` CHECK ((`quantity` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=12041 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `payments_payment`;
CREATE TABLE `payments_payment` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `amount` decimal(10,2) NOT NULL,
  `method` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `payment_status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `paid_at` datetime(6) DEFAULT NULL,
  `transaction_no` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `order_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `order_id` (`order_id`),
  UNIQUE KEY `transaction_no` (`transaction_no`),
  KEY `payments_payment_method_67b28e8a` (`method`),
  KEY `payments_payment_payment_status_9fb28f5d` (`payment_status`),
  KEY `payments_payment_paid_at_7ac2790e` (`paid_at`),
  KEY `payments_pa_payment_7272e5_idx` (`payment_status`,`paid_at`),
  KEY `payments_pa_method_3e5211_idx` (`method`,`payment_status`),
  CONSTRAINT `payments_payment_order_id_22c479b7_fk_orders_deliveryorder_id` FOREIGN KEY (`order_id`) REFERENCES `orders_deliveryorder` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6521 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `stations_servicearea`;
CREATE TABLE `stations_servicearea` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `city` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `district` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `stations_servicearea_city_district_name_51abb5f9_uniq` (`city`,`district`,`name`),
  KEY `stations_servicearea_city_63a73f98` (`city`),
  KEY `stations_servicearea_district_922b24bb` (`district`),
  KEY `stations_servicearea_status_f772450d` (`status`)
) ENGINE=InnoDB AUTO_INCREMENT=84 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `stations_station`;
CREATE TABLE `stations_station` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `address` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `manager_name` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `service_area_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `stations_station_service_area_id_30f49a14_fk_stations_` (`service_area_id`),
  KEY `stations_station_status_d532b3af` (`status`),
  KEY `stations_st_status_cde55d_idx` (`status`,`service_area_id`),
  CONSTRAINT `stations_station_service_area_id_30f49a14_fk_stations_` FOREIGN KEY (`service_area_id`) REFERENCES `stations_servicearea` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=196 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `tracking_orderstatushistory`;
CREATE TABLE `tracking_orderstatushistory` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `old_status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `new_status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `changed_at` datetime(6) NOT NULL,
  `remark` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `changed_by_id` int DEFAULT NULL,
  `order_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `tracking_orderstatus_changed_by_id_e92caef6_fk_auth_user` (`changed_by_id`),
  KEY `tracking_orderstatushistory_new_status_32d1a5c0` (`new_status`),
  KEY `tracking_orderstatushistory_changed_at_ac1f54dc` (`changed_at`),
  KEY `tracking_or_order_i_86e564_idx` (`order_id`,`changed_at`),
  KEY `tracking_or_new_sta_b919d5_idx` (`new_status`,`changed_at`),
  CONSTRAINT `tracking_orderstatus_changed_by_id_e92caef6_fk_auth_user` FOREIGN KEY (`changed_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `tracking_orderstatus_order_id_bb655e70_fk_orders_de` FOREIGN KEY (`order_id`) REFERENCES `orders_deliveryorder` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=17687 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `tracking_trackinglog`;
CREATE TABLE `tracking_trackinglog` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `longitude` decimal(10,6) NOT NULL,
  `latitude` decimal(10,6) NOT NULL,
  `location_text` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `recorded_at` datetime(6) NOT NULL,
  `driver_id` bigint DEFAULT NULL,
  `order_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `tracking_trackinglog_recorded_at_aa3c665e` (`recorded_at`),
  KEY `tracking_tr_order_i_5bae9d_idx` (`order_id`,`recorded_at`),
  KEY `tracking_tr_driver__31e805_idx` (`driver_id`,`recorded_at`),
  CONSTRAINT `tracking_trackinglog_driver_id_c9478ce8_fk_fleet_driver_id` FOREIGN KEY (`driver_id`) REFERENCES `fleet_driver` (`id`),
  CONSTRAINT `tracking_trackinglog_order_id_de930880_fk_orders_de` FOREIGN KEY (`order_id`) REFERENCES `orders_deliveryorder` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=35735 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;
