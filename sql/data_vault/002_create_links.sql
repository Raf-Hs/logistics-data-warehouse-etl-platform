
-- =========================================================
-- DATA VAULT 2.0
-- LINK TABLES
-- Database: LogisticsDB
-- =========================================================

-- 1. SHIPMENT - CUSTOMER
CREATE TABLE dv.LinkShipmentCustomer (
    shipment_customer_hk BINARY(32) NOT NULL PRIMARY KEY,
    shipment_hk BINARY(32) NOT NULL,
    customer_hk BINARY(32) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT FK_LSC_Shipment
        FOREIGN KEY (shipment_hk)
        REFERENCES dv.HubShipment(shipment_hk),

    CONSTRAINT FK_LSC_Customer
        FOREIGN KEY (customer_hk)
        REFERENCES dv.HubCustomer(customer_hk),

    CONSTRAINT UQ_LSC_Relationship
        UNIQUE (shipment_hk, customer_hk, record_source)
);
GO

-- 2. SHIPMENT - CARRIER
CREATE TABLE dv.LinkShipmentCarrier (
    shipment_carrier_hk BINARY(32) NOT NULL PRIMARY KEY,
    shipment_hk BINARY(32) NOT NULL,
    carrier_hk BINARY(32) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT FK_LSCar_Shipment
        FOREIGN KEY (shipment_hk)
        REFERENCES dv.HubShipment(shipment_hk),

    CONSTRAINT FK_LSCar_Carrier
        FOREIGN KEY (carrier_hk)
        REFERENCES dv.HubCarrier(carrier_hk),

    CONSTRAINT UQ_LSCar_Relationship
        UNIQUE (shipment_hk, carrier_hk, record_source)
);
GO

-- 3. SHIPMENT - ORIGIN WAREHOUSE
CREATE TABLE dv.LinkShipmentOriginWarehouse (
    shipment_origin_hk BINARY(32) NOT NULL PRIMARY KEY,
    shipment_hk BINARY(32) NOT NULL,
    warehouse_hk BINARY(32) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT FK_LSOW_Shipment
        FOREIGN KEY (shipment_hk)
        REFERENCES dv.HubShipment(shipment_hk),

    CONSTRAINT FK_LSOW_Warehouse
        FOREIGN KEY (warehouse_hk)
        REFERENCES dv.HubWarehouse(warehouse_hk),

    CONSTRAINT UQ_LSOW_Relationship
        UNIQUE (shipment_hk, warehouse_hk, record_source)
);
GO

-- 4. SHIPMENT - DESTINATION WAREHOUSE
CREATE TABLE dv.LinkShipmentDestinationWarehouse (
    shipment_destination_hk BINARY(32) NOT NULL PRIMARY KEY,
    shipment_hk BINARY(32) NOT NULL,
    warehouse_hk BINARY(32) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT FK_LSDW_Shipment
        FOREIGN KEY (shipment_hk)
        REFERENCES dv.HubShipment(shipment_hk),

    CONSTRAINT FK_LSDW_Warehouse
        FOREIGN KEY (warehouse_hk)
        REFERENCES dv.HubWarehouse(warehouse_hk),

    CONSTRAINT UQ_LSDW_Relationship
        UNIQUE (shipment_hk, warehouse_hk, record_source)
);
GO

-- 5. PRODUCT - SUPPLIER
CREATE TABLE dv.LinkProductSupplier (
    product_supplier_hk BINARY(32) NOT NULL PRIMARY KEY,
    product_hk BINARY(32) NOT NULL,
    supplier_hk BINARY(32) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT FK_LPS_Product
        FOREIGN KEY (product_hk)
        REFERENCES dv.HubProduct(product_hk),

    CONSTRAINT FK_LPS_Supplier
        FOREIGN KEY (supplier_hk)
        REFERENCES dv.HubSupplier(supplier_hk),

    CONSTRAINT UQ_LPS_Relationship
        UNIQUE (product_hk, supplier_hk, record_source)
);
GO

-- 6. SHIPMENT - SHIPMENT ITEM - PRODUCT
CREATE TABLE dv.LinkShipmentItem (
    shipment_item_link_hk BINARY(32) NOT NULL PRIMARY KEY,
    shipment_hk BINARY(32) NOT NULL,
    shipment_item_hk BINARY(32) NOT NULL,
    product_hk BINARY(32) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT FK_LSI_Shipment
        FOREIGN KEY (shipment_hk)
        REFERENCES dv.HubShipment(shipment_hk),

    CONSTRAINT FK_LSI_ShipmentItem
        FOREIGN KEY (shipment_item_hk)
        REFERENCES dv.HubShipmentItem(shipment_item_hk),

    CONSTRAINT FK_LSI_Product
        FOREIGN KEY (product_hk)
        REFERENCES dv.HubProduct(product_hk),

    CONSTRAINT UQ_LSI_Relationship
        UNIQUE (shipment_hk, shipment_item_hk, product_hk, record_source)
);
GO

-- 7. WAREHOUSE - PRODUCT (INVENTORY)
CREATE TABLE dv.LinkInventory (
    inventory_hk BINARY(32) NOT NULL PRIMARY KEY,
    warehouse_hk BINARY(32) NOT NULL,
    product_hk BINARY(32) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT FK_LI_Warehouse
        FOREIGN KEY (warehouse_hk)
        REFERENCES dv.HubWarehouse(warehouse_hk),

    CONSTRAINT FK_LI_Product
        FOREIGN KEY (product_hk)
        REFERENCES dv.HubProduct(product_hk),

    CONSTRAINT UQ_LI_Relationship
        UNIQUE (warehouse_hk, product_hk, record_source)
);
GO

-- 8. SHIPMENT - SHIPMENT EVENT
CREATE TABLE dv.LinkShipmentEvent (
    shipment_event_link_hk BINARY(32) NOT NULL PRIMARY KEY,
    shipment_hk BINARY(32) NOT NULL,
    shipment_event_hk BINARY(32) NOT NULL,
    load_datetime DATETIME2(3) NOT NULL,
    record_source NVARCHAR(50) NOT NULL,

    CONSTRAINT FK_LSE_Shipment
        FOREIGN KEY (shipment_hk)
        REFERENCES dv.HubShipment(shipment_hk),

    CONSTRAINT FK_LSE_Event
        FOREIGN KEY (shipment_event_hk)
        REFERENCES dv.HubShipmentEvent(shipment_event_hk),

    CONSTRAINT UQ_LSE_Relationship
        UNIQUE (shipment_hk, shipment_event_hk, record_source)
);
GO
