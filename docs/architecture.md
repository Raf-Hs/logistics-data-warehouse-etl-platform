# Logistics Data Warehouse & ETL Platform

## 1. Project Overview

An end-to-end data engineering platform designed to integrate, process, store, and analyze logistics and supply chain data from multiple sources.

## 2. Architecture

The platform follows a layered data architecture:

1. **Source Layer:** ERP, WMS, TMS and external APIs.
2. **Bronze Layer:** Raw data ingestion and historical preservation.
3. **Silver Layer:** Data cleaning, standardization and validation.
4. **Data Vault 2.0:** Historical enterprise data integration using Hubs, Links and Satellites.
5. **Data Warehouse:** Dimensional modeling using facts and dimensions.
6. **Gold Layer / Data Marts:** Business-oriented analytical datasets.

## 3. Technology Stack

- Python 3.12
- Pandas
- SQL Server
- SQLAlchemy
- PyODBC
- Azure Data Factory
- Azure Data Lake Storage Gen2
- Git and GitHub
- Docker
- Pytest
- Ruff
- GitHub Actions

## 4. Business Domains

- Shipment Management
- Inventory Management
- Warehouse Operations
- Carrier Performance
- Transportation Costs

## 5. Engineering Principles

- Modular architecture
- Incremental data loading
- Idempotent pipelines
- Data quality validation
- Historical data preservation
- Error handling and logging
- Automated testing
- Version control