
-- =========================================================
-- DATA VAULT 2.0
-- SATELLITE TABLES
-- Database: LogisticsDB
-- =========================================================

-- 1. CUSTOMER DETAILS
CREATE TABLE dv.SatCustomerDetails (
    customer_hk BINARY(32) NOT NULL,
    hashdiff BINARY(32) NOT NULL,
    customer_name NVARCHAR(200),
    email NVARCHAR(255),
    phone NVARCHAR(50),
    country NVARCHAR(100),
    city NVARCHAR(100),
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT PK_SatCustomerDetails
        PRIMARY KEY (customer_hk, load_datetime),

    CONSTRAINT FK_SatCustomerDetails_Hub
        FOREIGN KEY (customer_hk)
        REFERENCES dv.HubCustomer(customer_hk)
);
GO

-- 2. SUPPLIER DETAILS
CREATE TABLE dv.SatSupplierDetails (
    supplier_hk BINARY(32) NOT NULL,
    hashdiff BINARY(32) NOT NULL,
    supplier_name NVARCHAR(200),
    country NVARCHAR(100),
    contact_email NVARCHAR(255),
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT PK_SatSupplierDetails
        PRIMARY KEY (supplier_hk, load_datetime),

    CONSTRAINT FK_SatSupplierDetails_Hub
        FOREIGN KEY (supplier_hk)
        REFERENCES dv.HubSupplier(supplier_hk)
);
GO

-- 3. PRODUCT DETAILS
CREATE TABLE dv.SatProductDetails (
    product_hk BINARY(32) NOT NULL,
    hashdiff BINARY(32) NOT NULL,
    sku NVARCHAR(100),
    product_name NVARCHAR(200),
    category NVARCHAR(100),
    unit_weight DECIMAL(18,4),
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT PK_SatProductDetails
        PRIMARY KEY (product_hk, load_datetime),

    CONSTRAINT FK_SatProductDetails_Hub
        FOREIGN KEY (product_hk)
        REFERENCES dv.HubProduct(product_hk)
);
GO

-- 4. WAREHOUSE DETAILS
CREATE TABLE dv.SatWarehouseDetails (
    warehouse_hk BINARY(32) NOT NULL,
    hashdiff BINARY(32) NOT NULL,
    warehouse_name NVARCHAR(200),
    country NVARCHAR(100),
    city NVARCHAR(100),
    capacity BIGINT,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT PK_SatWarehouseDetails
        PRIMARY KEY (warehouse_hk, load_datetime),

    CONSTRAINT FK_SatWarehouseDetails_Hub
        FOREIGN KEY (warehouse_hk)
        REFERENCES dv.HubWarehouse(warehouse_hk)
);
GO

-- 5. CARRIER DETAILS
CREATE TABLE dv.SatCarrierDetails (
    carrier_hk BINARY(32) NOT NULL,
    hashdiff BINARY(32) NOT NULL,
    carrier_name NVARCHAR(200),
    contact_email NVARCHAR(255),
    country NVARCHAR(100),
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT PK_SatCarrierDetails
        PRIMARY KEY (carrier_hk, load_datetime),

    CONSTRAINT FK_SatCarrierDetails_Hub
        FOREIGN KEY (carrier_hk)
        REFERENCES dv.HubCarrier(carrier_hk)
);
GO

-- 6. SHIPMENT DETAILS
CREATE TABLE dv.SatShipmentDetails (
    shipment_hk BINARY(32) NOT NULL,
    hashdiff BINARY(32) NOT NULL,
    shipment_status NVARCHAR(50),
    shipment_date DATETIME2(3),
    delivery_date DATETIME2(3),
    shipping_cost DECIMAL(18,2),
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT PK_SatShipmentDetails
        PRIMARY KEY (shipment_hk, load_datetime),

    CONSTRAINT FK_SatShipmentDetails_Hub
        FOREIGN KEY (shipment_hk)
        REFERENCES dv.HubShipment(shipment_hk)
);
GO

-- 7. SHIPMENT ITEM DETAILS
CREATE TABLE dv.SatShipmentItemDetails (
    shipment_item_hk BINARY(32) NOT NULL,
    hashdiff BINARY(32) NOT NULL,
    quantity INT,
    unit_price DECIMAL(18,2),
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT PK_SatShipmentItemDetails
        PRIMARY KEY (shipment_item_hk, load_datetime),

    CONSTRAINT FK_SatShipmentItemDetails_Hub
        FOREIGN KEY (shipment_item_hk)
        REFERENCES dv.HubShipmentItem(shipment_item_hk)
);
GO

-- 8. SHIPMENT EVENT DETAILS
CREATE TABLE dv.SatShipmentEventDetails (
    shipment_event_hk BINARY(32) NOT NULL,
    hashdiff BINARY(32) NOT NULL,
    event_type NVARCHAR(100),
    event_timestamp DATETIME2(3),
    location NVARCHAR(200),
    event_description NVARCHAR(500),
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT PK_SatShipmentEventDetails
        PRIMARY KEY (shipment_event_hk, load_datetime),

    CONSTRAINT FK_SatShipmentEventDetails_Hub
        FOREIGN KEY (shipment_event_hk)
        REFERENCES dv.HubShipmentEvent(shipment_event_hk)
);
GO

-- 9. PRODUCT-SUPPLIER DETAILS
CREATE TABLE dv.SatProductSupplierDetails (
    product_supplier_hk BINARY(32) NOT NULL,
    hashdiff BINARY(32) NOT NULL,
    supplier_price DECIMAL(18,2),
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT PK_SatProductSupplierDetails
        PRIMARY KEY (product_supplier_hk, load_datetime),

    CONSTRAINT FK_SatProductSupplierDetails_Link
        FOREIGN KEY (product_supplier_hk)
        REFERENCES dv.LinkProductSupplier(product_supplier_hk)
);
GO

-- 10. INVENTORY DETAILS
CREATE TABLE dv.SatInventoryDetails (
    inventory_hk BINARY(32) NOT NULL,
    hashdiff BINARY(32) NOT NULL,
    stock_quantity INT,
    reserved_quantity INT,
    last_updated DATETIME2(3),
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT PK_SatInventoryDetails
        PRIMARY KEY (inventory_hk, load_datetime),

    CONSTRAINT FK_SatInventoryDetails_Link
        FOREIGN KEY (inventory_hk)
        REFERENCES dv.LinkInventory(inventory_hk)
);
GO
