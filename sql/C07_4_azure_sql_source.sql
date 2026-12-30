-- Lab 7.4: run in the Azure SQL database, not in Fabric
CREATE TABLE dbo.Suppliers (SupplierID int NOT NULL PRIMARY KEY, SupplierName varchar(100) NOT NULL, Country char(2) NOT NULL, LeadTimeDays int NOT NULL, UpdatedAt date NOT NULL);
GO
INSERT INTO dbo.Suppliers VALUES
(1, 'Alder Supply', 'US', 7, '2026-01-02'),
(2, 'Birch Supply', 'US', 23, '2026-01-02'),
(3, 'Cedar Supply', 'CA', 5, '2026-01-02'),
(4, 'Dogwood Supply', 'PT', 6, '2026-01-02'),
(5, 'Elm Supply', 'US', 21, '2026-01-02'),
(6, 'Fir Supply', 'CA', 19, '2026-01-02'),
(7, 'Granite Supply', 'CA', 4, '2026-01-02'),
(8, 'Harbour Supply', 'CA', 16, '2026-01-02'),
(9, 'Island Supply', 'US', 5, '2026-01-02'),
(10, 'Juniper Supply', 'CA', 5, '2026-01-02'),
(11, 'Kelp Supply', 'PT', 16, '2026-01-02'),
(12, 'Larch Supply', 'CA', 29, '2026-01-02'),
(13, 'Maple Supply', 'PT', 6, '2026-01-02'),
(14, 'North Supply', 'CA', 23, '2026-01-02'),
(15, 'Oak Supply', 'PT', 21, '2026-01-02'),
(16, 'Pine Supply', 'CA', 21, '2026-01-02'),
(17, 'Quarry Supply', 'PT', 15, '2026-01-02'),
(18, 'River Supply', 'CA', 10, '2026-01-02'),
(19, 'Spruce Supply', 'CA', 20, '2026-01-02'),
(20, 'Tamarack Supply', 'CA', 12, '2026-01-02');
GO
SELECT COUNT(*) AS suppliers, SUM(LeadTimeDays) AS lead_days FROM dbo.Suppliers;
GO
-- After the mirror shows Running, make three changes and watch them arrive
INSERT INTO dbo.Suppliers VALUES (21, 'Willow Supply', 'CA', 5, '2026-01-10');
UPDATE dbo.Suppliers SET LeadTimeDays = 99, UpdatedAt = '2026-01-10' WHERE SupplierID = 1;
DELETE FROM dbo.Suppliers WHERE SupplierID = 2;
