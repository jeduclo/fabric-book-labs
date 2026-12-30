-- Break and fix, Lab 7.5. Run in wh_lakeshore, one block at a time. Four faults.

-- Fault 1. Must run and return 6 rows
SELECT c.SalesTerritory, c.City, SUM(s.TotalExcludingTax) AS sales
FROM fact.Sales AS s JOIN dim.City AS c ON s.CityKey = c.CityKey
GROUP BY c.SalesTerritory;
GO
-- Fault 2. Must return 104945327.11, not more (run after Lab 7.1)
SELECT SUM(s.TotalExcludingTax) AS sales
FROM fact.Sales AS s
JOIN lh_source.dbo.customer AS x ON x.CustomerKey = s.CustomerSK
JOIN dim.Customer AS c ON c.CustomerID = x.CustomerID;
GO
-- Fault 3. Must load 401 rows
CREATE TABLE etl.fix_hash (CustomerSK int NOT NULL, RowHash varbinary(32) NOT NULL);
GO
INSERT INTO etl.fix_hash
SELECT CustomerSK, HASHBYTES('SHA2_256', CONCAT(Customer, '|', Category)) FROM dim.Customer WHERE IsCurrent = 1;
GO
-- Fault 4. Must return 74254270.21, the sales of lines of 500 or more
SELECT SUM(TotalExcludingTax) AS sales FROM fact.Sales WHERE CAST(TotalExcludingTax AS varchar(20)) >= '500';
