-- Lab 7.2: run in wh_lakeshore, one block at a time
CREATE SCHEMA sec;
GO
CREATE TABLE sec.UserTerritory (UserName varchar(200) NOT NULL, SalesTerritory varchar(50) NOT NULL);
GO
INSERT INTO sec.UserTerritory SELECT USER_NAME(), 'West';        -- you, limited to West
INSERT INTO sec.UserTerritory VALUES ('<test user sign-in name>', 'Atlantic');
GO
CREATE FUNCTION sec.fn_territory (@SalesTerritory AS varchar(50)) RETURNS TABLE WITH SCHEMABINDING AS
RETURN SELECT 1 AS allowed FROM sec.UserTerritory AS u WHERE u.UserName = USER_NAME() AND u.SalesTerritory = @SalesTerritory;
GO
CREATE SECURITY POLICY sec.TerritoryPolicy ADD FILTER PREDICATE sec.fn_territory(SalesTerritory) ON fact.Sales WITH (STATE = ON);
GO
SELECT COUNT(*) AS row_count, SUM(TotalExcludingTax) AS sales FROM fact.Sales;       -- 47437, 18632314.55: even the owner is filtered
GO
-- Masking and column security affect people without elevated rights, so test them as the test user
ALTER TABLE dim.Customer ALTER COLUMN PrimaryContact ADD MASKED WITH (FUNCTION = 'partial(1,"***",0)');
GO
GRANT SELECT ON SCHEMA::dim TO [<test user sign-in name>];
GRANT SELECT ON SCHEMA::fact TO [<test user sign-in name>];
DENY SELECT ON fact.Sales (Profit) TO [<test user sign-in name>];
GO
-- As the test user, run these three:
SELECT TOP 5 Customer, PrimaryContact FROM dim.Customer WHERE CustomerSK > 0;        -- masked names
SELECT COUNT(*) AS row_count, SUM(TotalExcludingTax) AS sales FROM fact.Sales;       -- 40633, 15595576.48
SELECT TOP 5 Profit FROM fact.Sales;                                                 -- permission error
GO
-- Clean up as yourself, so the later labs see every row
DROP SECURITY POLICY sec.TerritoryPolicy;
GO
SELECT COUNT(*) AS row_count FROM fact.Sales;                                        -- 269490 again
