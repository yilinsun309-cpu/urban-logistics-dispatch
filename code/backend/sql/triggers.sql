-- Triggers used for database-level consistency demonstration.
-- The Django application also calculates order fees and synchronizes payment
-- status in application code. These triggers show the same constraints at the
-- MySQL layer for the logistics application.

DROP TRIGGER IF EXISTS trg_payment_after_insert;
DROP TRIGGER IF EXISTS trg_payment_after_update;
DROP TRIGGER IF EXISTS trg_order_fee_before_insert;
DROP TRIGGER IF EXISTS trg_order_fee_before_update;
DROP TRIGGER IF EXISTS trg_userprofile_phone_before_insert;
DROP TRIGGER IF EXISTS trg_userprofile_phone_before_update;
DROP TRIGGER IF EXISTS trg_customer_phone_before_insert;
DROP TRIGGER IF EXISTS trg_customer_phone_before_update;

DELIMITER //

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
END//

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
END//

CREATE TRIGGER trg_payment_after_insert
AFTER INSERT ON payments_payment
FOR EACH ROW
BEGIN
  UPDATE orders_deliveryorder
  SET payment_status = NEW.payment_status
  WHERE id = NEW.order_id;
END//

CREATE TRIGGER trg_payment_after_update
AFTER UPDATE ON payments_payment
FOR EACH ROW
BEGIN
  UPDATE orders_deliveryorder
  SET payment_status = NEW.payment_status
  WHERE id = NEW.order_id;
END//

CREATE TRIGGER trg_userprofile_phone_before_insert
BEFORE INSERT ON accounts_userprofile
FOR EACH ROW
BEGIN
  IF NEW.phone IS NOT NULL AND NEW.phone <> '' AND NEW.phone NOT REGEXP '^1[3-9][0-9]{9}$' THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = '手机号必须是有效的中国大陆手机号，例如 13800000000';
  END IF;
END//

CREATE TRIGGER trg_userprofile_phone_before_update
BEFORE UPDATE ON accounts_userprofile
FOR EACH ROW
BEGIN
  IF NEW.phone IS NOT NULL AND NEW.phone <> '' AND NEW.phone NOT REGEXP '^1[3-9][0-9]{9}$' THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = '手机号必须是有效的中国大陆手机号，例如 13800000000';
  END IF;
END//

CREATE TRIGGER trg_customer_phone_before_insert
BEFORE INSERT ON customers_customer
FOR EACH ROW
BEGIN
  IF NEW.phone IS NULL OR NEW.phone NOT REGEXP '^1[3-9][0-9]{9}$' THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = '客户手机号必须是有效的中国大陆手机号，例如 13800000000';
  END IF;
END//

CREATE TRIGGER trg_customer_phone_before_update
BEFORE UPDATE ON customers_customer
FOR EACH ROW
BEGIN
  IF NEW.phone IS NULL OR NEW.phone NOT REGEXP '^1[3-9][0-9]{9}$' THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = '客户手机号必须是有效的中国大陆手机号，例如 13800000000';
  END IF;
END//

DELIMITER ;
