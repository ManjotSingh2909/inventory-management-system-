CREATE DATABASE IF NOT EXISTS inventory_db;
USE inventory_db;

CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    sku VARCHAR(50) NOT NULL UNIQUE,
    category VARCHAR(80),
    quantity INT NOT NULL DEFAULT 0,
    unit_price DECIMAL(10,2) NOT NULL DEFAULT 0,
    reorder_level INT NOT NULL DEFAULT 5,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS suppliers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    company_name VARCHAR(140) NOT NULL,
    contact_name VARCHAR(120),
    email VARCHAR(120),
    phone VARCHAR(30),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS stock_movements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    movement_type ENUM('IN','OUT') NOT NULL,
    quantity INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

INSERT IGNORE INTO products(name,sku,category,quantity,unit_price,reorder_level) VALUES
('Wireless Headphones','EL-1001','Electronics',42,2499.00,10),
('Desk Lamp','HM-2040','Home',8,899.00,10),
('Notebook Set','ST-3012','Stationery',125,249.00,20),
('USB-C Hub','EL-1022','Electronics',5,1799.00,8),
('Water Bottle','HM-2055','Home',31,499.00,8);

INSERT INTO suppliers(company_name,contact_name,email,phone)
SELECT 'Northstar Wholesale','Aman Verma','sales@northstar.example','9876501234'
WHERE NOT EXISTS (SELECT 1 FROM suppliers WHERE company_name='Northstar Wholesale');
