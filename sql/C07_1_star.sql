-- Lab 7.1: run in wh_lakeshore. lh_source holds shortcuts to the silver tables, in the same workspace.
CREATE SCHEMA dim;
GO
CREATE SCHEMA fact;
GO
CREATE SCHEMA etl;
GO
CREATE TABLE dim.Territory AS SELECT DISTINCT CAST(SalesTerritory AS varchar(50)) AS SalesTerritory FROM lh_source.dbo.city;
GO
CREATE TABLE dim.City AS SELECT CityKey, CAST(City AS varchar(100)) AS City, CAST(StateProvince AS varchar(100)) AS StateProvince, CAST(SalesTerritory AS varchar(50)) AS SalesTerritory FROM lh_source.dbo.city;
GO
CREATE TABLE dim.StockItem AS SELECT StockItemKey, CAST(StockItem AS varchar(100)) AS StockItem, CAST(Brand AS varchar(50)) AS Brand, CAST(Color AS varchar(20)) AS Color, UnitPrice FROM lh_source.dbo.stockitem;
GO
CREATE TABLE dim.[Date] AS SELECT CAST([Date] AS date) AS [Date], CYYear, CYMonthNumber, CAST(MonthName AS varchar(20)) AS MonthName, FYYear FROM lh_source.dbo.[date];
GO
-- Customer keeps history: one row per version
CREATE TABLE dim.Customer AS
SELECT CustomerKey AS CustomerSK, CustomerID, CAST(Customer AS varchar(100)) AS Customer, CAST(Category AS varchar(50)) AS Category,
       CAST(BuyingGroup AS varchar(50)) AS BuyingGroup, CAST(PrimaryContact AS varchar(100)) AS PrimaryContact,
       CAST('2024-01-01' AS date) AS ValidFrom, CAST('9999-12-31' AS date) AS ValidTo, CAST(1 AS bit) AS IsCurrent
FROM lh_source.dbo.customer;
GO
CREATE TABLE fact.Sales AS
SELECT s.SaleKey, s.CityKey, s.CustomerKey AS CustomerSK, s.StockItemKey, CAST(s.InvoiceDateKey AS date) AS InvoiceDate, s.InvoiceID, s.Quantity,
       s.TotalExcludingTax, s.Profit, CAST(c.SalesTerritory AS varchar(50)) AS SalesTerritory
FROM lh_source.dbo.sales AS s JOIN lh_source.dbo.city AS c ON s.CityKey = c.CityKey;
GO
SELECT COUNT(*) AS row_count, SUM(TotalExcludingTax) AS sales FROM fact.Sales;      -- 269490, 104945327.11
