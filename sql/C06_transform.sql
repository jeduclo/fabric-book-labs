-- Lab 6.2: run in wh_transform, in the same workspace as lh_transform. Run one block at a time.

-- 1. A view with a conditional column
CREATE OR ALTER VIEW dbo.vw_sales_band AS
SELECT SaleKey, TotalExcludingTax,
       CASE WHEN TotalExcludingTax < 100 THEN 'Small' WHEN TotalExcludingTax < 500 THEN 'Medium' ELSE 'Large' END AS band
FROM lh_transform.dbo.sales;
GO
SELECT band, COUNT(*) AS line_count, SUM(TotalExcludingTax) AS sales FROM dbo.vw_sales_band GROUP BY band ORDER BY sales DESC;
GO
-- 2. Ranking: the best item in each territory
WITH item_sales AS (
    SELECT c.SalesTerritory, i.StockItem, SUM(s.TotalExcludingTax) AS sales
    FROM lh_transform.dbo.sales AS s
    JOIN lh_transform.dbo.city AS c ON s.CityKey = c.CityKey
    JOIN lh_transform.dbo.stockitem AS i ON s.StockItemKey = i.StockItemKey
    WHERE c.CityKey > 0
    GROUP BY c.SalesTerritory, i.StockItem
), ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY SalesTerritory ORDER BY sales DESC) AS rn FROM item_sales
)
SELECT SalesTerritory, StockItem, sales FROM ranked WHERE rn = 1 ORDER BY SalesTerritory;
GO
-- 3. Window functions: running total and change from the month before
WITH m AS (SELECT [Month], SUM(TotalExcludingTax) AS sales FROM lh_transform.dbo.sales GROUP BY [Month])
SELECT [Month], sales,
       SUM(sales) OVER (ORDER BY [Month] ROWS UNBOUNDED PRECEDING) AS running_total,
       sales - LAG(sales) OVER (ORDER BY [Month]) AS change_from_previous
FROM m ORDER BY [Month];
GO
-- 4. A procedure with a parameter that is safe to run twice
CREATE TABLE dbo.month_summary (MonthNumber int NOT NULL, SalesTerritory varchar(50) NOT NULL, Sales decimal(18,2), Lines int);
GO
CREATE OR ALTER PROCEDURE dbo.usp_load_month @MonthNumber int AS
BEGIN
    DELETE FROM dbo.month_summary WHERE MonthNumber = @MonthNumber;
    INSERT INTO dbo.month_summary
    SELECT s.[Month], c.SalesTerritory, SUM(s.TotalExcludingTax), COUNT(*)
    FROM lh_transform.dbo.sales AS s JOIN lh_transform.dbo.city AS c ON s.CityKey = c.CityKey
    WHERE s.[Month] = @MonthNumber
    GROUP BY s.[Month], c.SalesTerritory;
END;
GO
EXEC dbo.usp_load_month @MonthNumber = 12;
EXEC dbo.usp_load_month @MonthNumber = 12;
SELECT COUNT(*) AS row_count, SUM(Sales) AS sales, SUM(Lines) AS line_count FROM dbo.month_summary;
