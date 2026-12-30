-- Lab 7.1, second half: keep history when a customer changes category (slowly changing dimension type 2)
CREATE TABLE etl.CustomerChange (CustomerID int NOT NULL, Category varchar(50) NOT NULL);
GO
INSERT INTO etl.CustomerChange VALUES (1001, 'Wholesale'), (1002, 'Wholesale');
GO
CREATE TABLE etl.CustomerWork (CustomerID int NOT NULL, Category varchar(50) NOT NULL);
GO
CREATE OR ALTER PROCEDURE etl.usp_customer_history @ChangeDate date AS
BEGIN
    TRUNCATE TABLE etl.CustomerWork;
    INSERT INTO etl.CustomerWork
    SELECT x.CustomerID, x.Category FROM etl.CustomerChange AS x
    JOIN dim.Customer AS d ON d.CustomerID = x.CustomerID AND d.IsCurrent = 1 AND d.Category <> x.Category;

    UPDATE d SET ValidTo = DATEADD(day, -1, @ChangeDate), IsCurrent = 0
    FROM dim.Customer AS d JOIN etl.CustomerWork AS c ON d.CustomerID = c.CustomerID WHERE d.IsCurrent = 1;

    INSERT INTO dim.Customer
    SELECT (SELECT MAX(CustomerSK) FROM dim.Customer) + ROW_NUMBER() OVER (ORDER BY c.CustomerID), p.CustomerID, p.Customer, c.Category,
           p.BuyingGroup, p.PrimaryContact, @ChangeDate, '9999-12-31', 1
    FROM etl.CustomerWork AS c JOIN dim.Customer AS p ON p.CustomerID = c.CustomerID AND p.ValidTo = DATEADD(day, -1, @ChangeDate);
END;
GO
EXEC etl.usp_customer_history @ChangeDate = '2026-01-10';
EXEC etl.usp_customer_history @ChangeDate = '2026-01-10';      -- the second run must change nothing
SELECT COUNT(*) AS row_count, SUM(CAST(IsCurrent AS int)) AS current_rows FROM dim.Customer;     -- 403, 401
