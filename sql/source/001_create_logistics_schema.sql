
-- =============================================
-- Logistics Data Warehouse & ETL Platform
-- Source Operational Database
-- SQL Server
-- =============================================

-- 1. CUSTOMERS
CREATE TABLE dbo.Customers (
    customer_id INT IDENTITY(1,1) PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    email VARCHAR(150),
    phone VARCHAR(30),
    country VARCHAR(100),
    city VARCHAR(100),
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);

-- 2. SUPPLIERS
CREATE TABLE dbo.Suppliers (
    supplier_id INT IDENTITY(1,1) PRIMARY KEY,
    supplier_name VARCHAR(150) NOT NULL,
    country VARCHAR(100),
    contact_email VARCHAR(150),
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);

-- 3. PRODUCTS
CREATE TABLE dbo.Products (
    product_id INT IDENTITY(1,1) PRIMARY KEY,
    sku VARCHAR(50) NOT NULL UNIQUE,
    product_name VARCHAR(150) NOT NULL,
    category VARCHAR(100),
    unit_weight DECIMAL(10,3),
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),

    CONSTRAINT CK_Products_Weight
        CHECK (unit_weight IS NULL OR unit_weight >= 0)
);

-- 4. PRODUCT SUPPLIERS
CREATE TABLE dbo.ProductSuppliers (
    product_supplier_id INT IDENTITY(1,1) PRIMARY KEY,
    product_id INT NOT NULL,
    supplier_id INT NOT NULL,
    supplier_price DECIMAL(12,2),

    CONSTRAINT FK_ProductSuppliers_Products
        FOREIGN KEY (product_id)
        REFERENCES dbo.Products(product_id),

    CONSTRAINT FK_ProductSuppliers_Suppliers
        FOREIGN KEY (supplier_id)
        REFERENCES dbo.Suppliers(supplier_id),

    CONSTRAINT UQ_ProductSuppliers
        UNIQUE (product_id, supplier_id),

    CONSTRAINT CK_ProductSuppliers_Price
        CHECK (supplier_price IS NULL OR supplier_price >= 0)
);

-- 5. WAREHOUSES
CREATE TABLE dbo.Warehouses (
    warehouse_id INT IDENTITY(1,1) PRIMARY KEY,
    warehouse_name VARCHAR(150) NOT NULL,
    country VARCHAR(100),
    city VARCHAR(100),
    capacity INT,
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),

    CONSTRAINT CK_Warehouses_Capacity
        CHECK (capacity IS NULL OR capacity >= 0)
);

-- 6. CARRIERS
CREATE TABLE dbo.Carriers (
    carrier_id INT IDENTITY(1,1) PRIMARY KEY,
    carrier_name VARCHAR(150) NOT NULL,
    contact_email VARCHAR(150),
    country VARCHAR(100),
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);

-- 7. SHIPMENTS
CREATE TABLE dbo.Shipments (
    shipment_id INT IDENTITY(1,1) PRIMARY KEY,
    customer_id INT NOT NULL,
    carrier_id INT NOT NULL,
    origin_warehouse_id INT NOT NULL,
    destination_warehouse_id INT NOT NULL,

    shipment_status VARCHAR(30) NOT NULL DEFAULT 'Pending',
    shipment_date DATETIME2 NOT NULL,
    delivery_date DATETIME2,
    shipping_cost DECIMAL(12,2) NOT NULL DEFAULT 0,

    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),

    CONSTRAINT FK_Shipments_Customers
        FOREIGN KEY (customer_id)
        REFERENCES dbo.Customers(customer_id),

    CONSTRAINT FK_Shipments_Carriers
        FOREIGN KEY (carrier_id)
        REFERENCES dbo.Carriers(carrier_id),

    CONSTRAINT FK_Shipments_Origin
        FOREIGN KEY (origin_warehouse_id)
        REFERENCES dbo.Warehouses(warehouse_id),

    CONSTRAINT FK_Shipments_Destination
        FOREIGN KEY (destination_warehouse_id)
        REFERENCES dbo.Warehouses(warehouse_id),

    CONSTRAINT CK_Shipments_Status
        CHECK (shipment_status IN
        ('Pending', 'In Transit', 'Delivered', 'Cancelled')),

    CONSTRAINT CK_Shipments_Warehouses
        CHECK (origin_warehouse_id <> destination_warehouse_id),

    CONSTRAINT CK_Shipments_Cost
        CHECK (shipping_cost >= 0),

    CONSTRAINT CK_Shipments_Dates
        CHECK (delivery_date IS NULL OR delivery_date >= shipment_date)
);

-- 8. SHIPMENT ITEMS
CREATE TABLE dbo.ShipmentItems (
    shipment_item_id INT IDENTITY(1,1) PRIMARY KEY,
    shipment_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(12,2),

    CONSTRAINT FK_ShipmentItems_Shipments
        FOREIGN KEY (shipment_id)
        REFERENCES dbo.Shipments(shipment_id),

    CONSTRAINT FK_ShipmentItems_Products
        FOREIGN KEY (product_id)
        REFERENCES dbo.Products(product_id),

    CONSTRAINT UQ_ShipmentItems
        UNIQUE (shipment_id, product_id),

    CONSTRAINT CK_ShipmentItems_Quantity
        CHECK (quantity > 0),

    CONSTRAINT CK_ShipmentItems_Price
        CHECK (unit_price IS NULL OR unit_price >= 0)
);

-- 9. INVENTORY
CREATE TABLE dbo.Inventory (
    inventory_id INT IDENTITY(1,1) PRIMARY KEY,
    warehouse_id INT NOT NULL,
    product_id INT NOT NULL,

    stock_quantity INT NOT NULL DEFAULT 0,
    reserved_quantity INT NOT NULL DEFAULT 0,

    last_updated DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),

    CONSTRAINT FK_Inventory_Warehouses
        FOREIGN KEY (warehouse_id)
        REFERENCES dbo.Warehouses(warehouse_id),

    CONSTRAINT FK_Inventory_Products
        FOREIGN KEY (product_id)
        REFERENCES dbo.Products(product_id),

    CONSTRAINT UQ_Inventory
        UNIQUE (warehouse_id, product_id),

    CONSTRAINT CK_Inventory_Stock
        CHECK (stock_quantity >= 0),

    CONSTRAINT CK_Inventory_Reserved
        CHECK (
            reserved_quantity >= 0
            AND reserved_quantity <= stock_quantity
        )
);

-- 10. SHIPMENT EVENTS
CREATE TABLE dbo.ShipmentEvents (
    event_id INT IDENTITY(1,1) PRIMARY KEY,
    shipment_id INT NOT NULL,

    event_type VARCHAR(50) NOT NULL,
    event_timestamp DATETIME2 NOT NULL,
    location VARCHAR(150),
    event_description VARCHAR(500),

    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),

    CONSTRAINT FK_ShipmentEvents_Shipments
        FOREIGN KEY (shipment_id)
        REFERENCES dbo.Shipments(shipment_id)
);

-- =============================================
-- END OF SOURCE DATABASE SCHEMA
-- =============================================
