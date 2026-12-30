-- Lab 5.4: run in wh_ingest. Replace <account> with your storage account name.
CREATE SCHEMA stg;
GO
CREATE TABLE stg.dim_stockitem (
    StockItemKey int NOT NULL, StockItemID int NOT NULL, StockItem varchar(100) NOT NULL, Color varchar(20), SellingPackage varchar(20),
    BuyingPackage varchar(20), Brand varchar(50), Size varchar(20), LeadTimeDays int, QuantityPerOuter int, IsChillerStock varchar(5),
    Barcode varchar(20), TaxRate decimal(18,2), UnitPrice decimal(18,2), RecommendedRetailPrice decimal(18,2), WeightPerUnit decimal(18,2)
);
GO
-- No key in the code: the warehouse signs in to storage with your own Entra account
COPY INTO stg.dim_stockitem
FROM 'https://<account>.blob.core.windows.net/landing/ch05/DimStockItem.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"');
GO
SELECT COUNT(*) AS row_count, SUM(CASE WHEN IsChillerStock = 'True' THEN 1 ELSE 0 END) AS chilled FROM stg.dim_stockitem;   -- 144, 12
