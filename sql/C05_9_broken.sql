-- Break and fix, Lab 5.7. Run in wh_ingest. Replace <account>. Three faults, one after another.
-- It must end with 144 rows.
CREATE TABLE stg.fix_item (
    StockItemKey int NOT NULL, StockItemID int NOT NULL, StockItem varchar(20) NOT NULL, Color varchar(20), SellingPackage varchar(20),
    BuyingPackage varchar(20), Brand varchar(50), Size varchar(20), LeadTimeDays int, QuantityPerOuter int, IsChillerStock varchar(5),
    Barcode varchar(20), TaxRate decimal(18,2), UnitPrice decimal(18,2), RecommendedRetailPrice decimal(18,2), WeightPerUnit decimal(18,2)
);
GO
COPY INTO stg.fix_item
FROM 'https://<account>.blob.core.windows.net/landing/ch05/DimStockitem.csv'
WITH (FILE_TYPE = 'CSV');
GO
SELECT COUNT(*) FROM stg.fix_item;
