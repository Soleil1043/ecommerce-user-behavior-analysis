-- ============================================
-- 电商平台用户行为分析 - DDL建表脚本
-- ============================================

CREATE DATABASE IF NOT EXISTS ecommerce_analysis
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE ecommerce_analysis;

-- 用户表
DROP TABLE IF EXISTS users;
CREATE TABLE users (
    user_id        INT PRIMARY KEY,
    gender         ENUM('M', 'F') NOT NULL,
    age            INT NOT NULL,
    city           VARCHAR(20) NOT NULL,
    register_date  DATE NOT NULL,
    INDEX idx_register_date (register_date),
    INDEX idx_city (city)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 商品表
DROP TABLE IF EXISTS products;
CREATE TABLE products (
    product_id      INT PRIMARY KEY,
    category        VARCHAR(20) NOT NULL,
    sub_category    VARCHAR(30) NOT NULL,
    brand           VARCHAR(30) NOT NULL,
    price           DECIMAL(10, 2) NOT NULL,
    INDEX idx_category (category),
    INDEX idx_price (price)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 用户行为表（浏览/收藏/加购/购买）
DROP TABLE IF EXISTS user_behavior;
CREATE TABLE user_behavior (
    behavior_id     INT PRIMARY KEY,
    user_id         INT NOT NULL,
    product_id      INT NOT NULL,
    behavior_type   ENUM('pv', 'fav', 'cart', 'buy') NOT NULL,
    behavior_time   DATETIME NOT NULL,
    INDEX idx_user (user_id),
    INDEX idx_product (product_id),
    INDEX idx_type (behavior_type),
    INDEX idx_time (behavior_time),
    INDEX idx_user_time (user_id, behavior_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 订单表
DROP TABLE IF EXISTS orders;
CREATE TABLE orders (
    order_id        INT PRIMARY KEY,
    user_id         INT NOT NULL,
    product_id      INT NOT NULL,
    quantity        INT NOT NULL,
    amount          DECIMAL(10, 2) NOT NULL,
    order_date      DATE NOT NULL,
    payment_date    DATE,
    status          ENUM('paid', 'refunded', 'pending') NOT NULL DEFAULT 'paid',
    INDEX idx_user (user_id),
    INDEX idx_product (product_id),
    INDEX idx_order_date (order_date),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
