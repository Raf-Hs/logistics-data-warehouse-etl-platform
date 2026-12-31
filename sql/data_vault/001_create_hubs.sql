
-- =========================================================
-- DATA VAULT 2.0
-- HUB TABLES
-- Database: LogisticsDB
-- =========================================================

-- Create Data Vault schema
IF NOT EXISTS (
    SELECT 1
    FROM sys.schemas
    WHERE name = 'dv'
)
BEGIN
    EXEC('CREATE SCHEMA dv');
END;
GO

-- 1. HUB CUSTOMER
CREATE TABLE dv.HubCustomer (
    customer_hk BINARY(32) NOT NULL PRIMARY KEY,
    customer_id NVARCHAR(100) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT UQ_HubCustomer_BK
        UNIQUE (customer_id, record_source)
);
GO

-- 2. HUB SUPPLIER
CREATE TABLE dv.HubSupplier (
    supplier_hk BINARY(32) NOT NULL PRIMARY KEY,
    supplier_id NVARCHAR(100) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT UQ_HubSupplier_BK
        UNIQUE (supplier_id, record_source)
);
GO

-- 3. HUB PRODUCT
CREATE TABLE dv.HubProduct (
    product_hk BINARY(32) NOT NULL PRIMARY KEY,
    product_id NVARCHAR(100) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT UQ_HubProduct_BK
        UNIQUE (product_id, record_source)
);
GO

-- 4. HUB WAREHOUSE
CREATE TABLE dv.HubWarehouse (
    warehouse_hk BINARY(32) NOT NULL PRIMARY KEY,
    warehouse_id NVARCHAR(100) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT UQ_HubWarehouse_BK
        UNIQUE (warehouse_id, record_source)
);
GO

-- 5. HUB CARRIER
CREATE TABLE dv.HubCarrier (
    carrier_hk BINARY(32) NOT NULL PRIMARY KEY,
    carrier_id NVARCHAR(100) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT UQ_HubCarrier_BK
        UNIQUE (carrier_id, record_source)
);
GO

-- 6. HUB SHIPMENT
CREATE TABLE dv.HubShipment (
    shipment_hk BINARY(32) NOT NULL PRIMARY KEY,
    shipment_id NVARCHAR(100) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT UQ_HubShipment_BK
        UNIQUE (shipment_id, record_source)
);
GO

-- 7. HUB SHIPMENT ITEM
CREATE TABLE dv.HubShipmentItem (
    shipment_item_hk BINARY(32) NOT NULL PRIMARY KEY,
    shipment_item_id NVARCHAR(100) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT UQ_HubShipmentItem_BK
        UNIQUE (shipment_item_id, record_source)
);
GO

-- 8. HUB SHIPMENT EVENT
CREATE TABLE dv.HubShipmentEvent (
    shipment_event_hk BINARY(32) NOT NULL PRIMARY KEY,
    event_id NVARCHAR(100) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT UQ_HubShipmentEvent_BK
        UNIQUE (event_id, record_source)
);
GO
