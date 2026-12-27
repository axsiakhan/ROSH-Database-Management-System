USE ROSH_DB;
GO

CREATE OR ALTER PROCEDURE dbo.sp_PlaceOrder
    @CustomerID      INT,
    @AddressID       INT,
    @Method          VARCHAR(20),
    @SimulateFailure BIT = 0,
    @OrderID         INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    BEGIN TRY
        BEGIN TRANSACTION;

        IF NOT EXISTS (SELECT 1 FROM dbo.ADDRESS
                       WHERE AddressID = @AddressID AND CustomerID = @CustomerID)
            THROW 50001, 'That delivery address does not belong to this account.', 1;

        IF @Method NOT IN ('Online', 'Cash on Delivery')
            THROW 50002, 'Payment method must be Online or Cash on Delivery.', 1;

        DECLARE @Cart TABLE (
            VariantID   INT PRIMARY KEY,
            Quantity    INT,
            Price       DECIMAL(10, 2),
            Stock       INT,
            ProductName NVARCHAR(150),
            Size        VARCHAR(20));

        INSERT INTO @Cart (VariantID, Quantity, Price, Stock, ProductName, Size)
        SELECT ci.VariantID, ci.Quantity, p.Price, v.StockQuantity, p.ProductName, v.Size
        FROM dbo.CART_ITEM ci
        JOIN dbo.CART ct ON ct.CartID = ci.CartID
        JOIN dbo.PRODUCT_VARIANT v WITH (UPDLOCK, ROWLOCK) ON v.VariantID = ci.VariantID
        JOIN dbo.PRODUCT p ON p.ProductID = v.ProductID
        WHERE ct.CustomerID = @CustomerID;

        IF NOT EXISTS (SELECT 1 FROM @Cart)
            THROW 50003, 'Your cart is empty.', 1;

        DECLARE @Problem NVARCHAR(300);
        SELECT TOP 1 @Problem = CONCAT('Sorry, only ', Stock, ' left of ', ProductName,
                                       ' (size ', Size, '). Please change your cart.')
        FROM @Cart WHERE Quantity > Stock;
        IF @Problem IS NOT NULL
            THROW 50004, @Problem, 1;

        DECLARE @Now DATETIME = DATEADD(MILLISECOND, -DATEPART(MILLISECOND, GETDATE()), GETDATE());
        DECLARE @Total DECIMAL(12, 2) = (SELECT SUM(Price * Quantity) FROM @Cart);

        INSERT INTO dbo.ORDERS (CustomerID, AddressID, OrderDate, Status, TotalAmount)
        VALUES (@CustomerID, @AddressID, @Now, 'Pending', @Total);
        SET @OrderID = SCOPE_IDENTITY();

        INSERT INTO dbo.ORDER_ITEM (OrderID, VariantID, Quantity, UnitPrice)
        SELECT @OrderID, VariantID, Quantity, Price FROM @Cart;

        UPDATE v
        SET v.StockQuantity = v.StockQuantity - c.Quantity
        FROM dbo.PRODUCT_VARIANT v
        JOIN @Cart c ON c.VariantID = v.VariantID;

        INSERT INTO dbo.PAYMENT (OrderID, Method, PaymentStatus, PaidAt)
        VALUES (@OrderID, @Method,
                CASE WHEN @Method = 'Online' THEN 'Paid' ELSE 'Pending' END,
                CASE WHEN @Method = 'Online' THEN @Now END);

        DELETE ci
        FROM dbo.CART_ITEM ci
        JOIN dbo.CART ct ON ct.CartID = ci.CartID
        WHERE ct.CustomerID = @CustomerID;

        IF @SimulateFailure = 1
            THROW 50099, 'Simulated failure after all the inserts - the whole order is rolled back.', 1;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;
        SET @OrderID = NULL;
        THROW;
    END CATCH
END
GO

CREATE OR ALTER PROCEDURE dbo.sp_SalesReport
    @From DATETIME,
    @To   DATETIME
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        COUNT(*) AS AllOrders,
        COALESCE(SUM(CASE WHEN o.Status <> 'Cancelled' THEN 1 ELSE 0 END), 0) AS ValidOrders,
        COALESCE(SUM(CASE WHEN o.Status = 'Cancelled' THEN 1 ELSE 0 END), 0) AS CancelledOrders,
        COALESCE(SUM(CASE WHEN o.Status <> 'Cancelled' THEN o.TotalAmount END), 0) AS Gross,
        COALESCE(SUM(CASE WHEN o.Status = 'Cancelled' THEN o.TotalAmount END), 0) AS CancelledValue,
        COALESCE(SUM(CASE WHEN o.Status <> 'Cancelled' AND p.PaymentStatus IN ('Paid', 'Refunded')
                          THEN o.TotalAmount END), 0) AS Collected,
        COALESCE(SUM(CASE WHEN o.Status <> 'Cancelled'
                          AND (p.PaymentStatus = 'Pending' OR p.PaymentStatus IS NULL)
                          THEN o.TotalAmount END), 0) AS Outstanding,
        (SELECT COALESCE(SUM(ri.Quantity * oi.UnitPrice), 0)
         FROM dbo.RETURN_REQUEST rr
         JOIN dbo.RETURN_ITEM ri ON ri.ReturnID = rr.ReturnID
         JOIN dbo.ORDER_ITEM oi ON oi.OrderItemID = ri.OrderItemID
         JOIN dbo.ORDERS ro ON ro.OrderID = rr.OrderID
         WHERE rr.Status = 'Approved' AND ro.OrderDate >= @From AND ro.OrderDate < @To) AS Refunded,
        (SELECT COUNT(*)
         FROM dbo.RETURN_REQUEST rr
         JOIN dbo.ORDERS ro ON ro.OrderID = rr.OrderID
         WHERE rr.Status = 'Approved' AND ro.OrderDate >= @From AND ro.OrderDate < @To) AS ReturnCount
    FROM dbo.ORDERS o
    LEFT JOIN dbo.PAYMENT p ON p.OrderID = o.OrderID
    WHERE o.OrderDate >= @From AND o.OrderDate < @To;

    SELECT cat.CategoryName, SUM(oi.Quantity) AS Qty, SUM(oi.Quantity * oi.UnitPrice) AS Revenue
    FROM dbo.ORDER_ITEM oi
    JOIN dbo.ORDERS o ON o.OrderID = oi.OrderID
    JOIN dbo.PRODUCT_VARIANT v ON v.VariantID = oi.VariantID
    JOIN dbo.PRODUCT pr ON pr.ProductID = v.ProductID
    JOIN dbo.CATEGORY cat ON cat.CategoryID = pr.CategoryID
    WHERE o.Status <> 'Cancelled' AND o.OrderDate >= @From AND o.OrderDate < @To
    GROUP BY cat.CategoryName
    ORDER BY Revenue DESC;

    SELECT pr.ProductID, pr.ProductName, cat.CategoryName,
           SUM(oi.Quantity) AS Qty, SUM(oi.Quantity * oi.UnitPrice) AS Revenue
    FROM dbo.ORDER_ITEM oi
    JOIN dbo.ORDERS o ON o.OrderID = oi.OrderID
    JOIN dbo.PRODUCT_VARIANT v ON v.VariantID = oi.VariantID
    JOIN dbo.PRODUCT pr ON pr.ProductID = v.ProductID
    JOIN dbo.CATEGORY cat ON cat.CategoryID = pr.CategoryID
    WHERE o.Status <> 'Cancelled' AND o.OrderDate >= @From AND o.OrderDate < @To
    GROUP BY pr.ProductID, pr.ProductName, cat.CategoryName
    ORDER BY Revenue DESC, Qty DESC;

    SELECT o.OrderID, o.OrderDate, o.Status, o.TotalAmount, c.FullName AS CustomerName,
           p.Method, p.PaymentStatus
    FROM dbo.ORDERS o
    JOIN dbo.CUSTOMER c ON c.CustomerID = o.CustomerID
    LEFT JOIN dbo.PAYMENT p ON p.OrderID = o.OrderID
    WHERE o.OrderDate >= @From AND o.OrderDate < @To
    ORDER BY o.OrderDate, o.OrderID;
END
GO

CREATE OR ALTER PROCEDURE dbo.sp_SearchOrders
    @Search NVARCHAR(100) = NULL,
    @Status VARCHAR(20)   = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SET @Search = LTRIM(RTRIM(REPLACE(ISNULL(@Search, ''), '#', '')));
    DECLARE @Like NVARCHAR(102) = N'%' + @Search + N'%';
    DECLARE @OrderNo INT = TRY_CAST(@Search AS INT);

    SELECT o.OrderID, o.OrderDate, o.Status, o.TotalAmount,
           c.FullName AS CustomerName, p.Method, p.PaymentStatus, a.FullName AS AdminName
    FROM dbo.ORDERS o
    JOIN dbo.CUSTOMER c ON c.CustomerID = o.CustomerID
    LEFT JOIN dbo.PAYMENT p ON p.OrderID = o.OrderID
    LEFT JOIN dbo.ADMIN a ON a.AdminID = o.AdminID
    WHERE (@Search = ''
           OR o.OrderID = @OrderNo
           OR c.FullName LIKE @Like
           OR c.Email    LIKE @Like
           OR c.Phone    LIKE @Like)
      AND (@Status IS NULL OR o.Status = @Status)
    ORDER BY o.OrderID DESC;
END
GO

CREATE OR ALTER PROCEDURE dbo.sp_UpdateOrderStatus
    @OrderID   INT,
    @AdminID   INT,
    @OldStatus VARCHAR(20),
    @NewStatus VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRY
        BEGIN TRANSACTION;

        IF NOT (   (@OldStatus = 'Pending'    AND @NewStatus = 'Processing')
                OR (@OldStatus = 'Processing' AND @NewStatus = 'Shipped')
                OR (@OldStatus = 'Shipped'    AND @NewStatus = 'Delivered'))
        BEGIN
            DECLARE @Msg NVARCHAR(200) = CONCAT('An order cannot go from ', @OldStatus, ' to ', @NewStatus, '.');
            THROW 50051, @Msg, 1;
        END

        UPDATE dbo.ORDERS SET Status = @NewStatus, AdminID = @AdminID
        WHERE OrderID = @OrderID AND Status = @OldStatus;
        IF @@ROWCOUNT = 0
            THROW 50050, 'This order was changed by someone else. Please try again.', 1;

        IF @NewStatus = 'Delivered'
            UPDATE dbo.PAYMENT SET PaymentStatus = 'Paid', PaidAt = GETDATE()
            WHERE OrderID = @OrderID AND PaymentStatus = 'Pending';

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END
GO

CREATE OR ALTER PROCEDURE dbo.sp_CancelOrder
    @OrderID   INT,
    @AdminID   INT,
    @OldStatus VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRY
        BEGIN TRANSACTION;

        IF @OldStatus NOT IN ('Pending', 'Processing')
            THROW 50052, 'Only Pending or Processing orders can be cancelled.', 1;

        UPDATE dbo.ORDERS SET Status = 'Cancelled', AdminID = @AdminID
        WHERE OrderID = @OrderID AND Status = @OldStatus;
        IF @@ROWCOUNT = 0
            THROW 50050, 'This order was changed by someone else. Please try again.', 1;

        UPDATE v
        SET v.StockQuantity = v.StockQuantity + oi.Qty
        FROM dbo.PRODUCT_VARIANT v
        JOIN (SELECT VariantID, SUM(Quantity) AS Qty
              FROM dbo.ORDER_ITEM WHERE OrderID = @OrderID
              GROUP BY VariantID) oi ON oi.VariantID = v.VariantID;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END
GO

CREATE OR ALTER PROCEDURE dbo.sp_SubmitReturn
    @OrderID    INT,
    @CustomerID INT,
    @Reason     NVARCHAR(500),
    @Items      VARCHAR(1000),
    @ReturnID   INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRY
        BEGIN TRANSACTION;

        DECLARE @Status VARCHAR(20) =
            (SELECT Status FROM dbo.ORDERS WHERE OrderID = @OrderID AND CustomerID = @CustomerID);
        IF @Status IS NULL
            THROW 50030, 'That order was not found on your account.', 1;
        IF @Status <> 'Delivered'
            THROW 50031, 'Only delivered orders can be returned.', 1;
        IF LTRIM(RTRIM(ISNULL(@Reason, ''))) = ''
            THROW 50033, 'Please tell us the reason for the return.', 1;
        IF LEN(@Reason) > 300
            THROW 50035, 'Please keep the reason under 300 characters.', 1;

        DECLARE @Lines TABLE (OrderItemID INT PRIMARY KEY, Quantity INT);
        INSERT INTO @Lines (OrderItemID, Quantity)
        SELECT CAST(LEFT(value, CHARINDEX(':', value) - 1) AS INT),
               CAST(SUBSTRING(value, CHARINDEX(':', value) + 1, 10) AS INT)
        FROM STRING_SPLIT(@Items, ',')
        WHERE CHARINDEX(':', value) > 0;

        IF NOT EXISTS (SELECT 1 FROM @Lines)
            THROW 50032, 'Please tick at least one item to return.', 1;

        DECLARE @Problem NVARCHAR(300);
        SELECT TOP 1 @Problem = CASE
                   WHEN oi.OrderItemID IS NULL THEN 'One of the items is not part of this order.'
                   WHEN l.Quantity <= 0 THEN 'Return quantities must be at least 1.'
                   ELSE CONCAT('You can return at most ', oi.Quantity - ISNULL(done.Qty, 0),
                               ' of ', p.ProductName, '.') END
        FROM @Lines l
        LEFT JOIN dbo.ORDER_ITEM oi ON oi.OrderItemID = l.OrderItemID AND oi.OrderID = @OrderID
        LEFT JOIN dbo.PRODUCT_VARIANT v ON v.VariantID = oi.VariantID
        LEFT JOIN dbo.PRODUCT p ON p.ProductID = v.ProductID
        LEFT JOIN (SELECT ri.OrderItemID, SUM(ri.Quantity) AS Qty
                   FROM dbo.RETURN_ITEM ri
                   JOIN dbo.RETURN_REQUEST rr ON rr.ReturnID = ri.ReturnID
                   WHERE rr.Status <> 'Rejected'
                   GROUP BY ri.OrderItemID) done ON done.OrderItemID = l.OrderItemID
        WHERE oi.OrderItemID IS NULL
           OR l.Quantity <= 0
           OR l.Quantity > oi.Quantity - ISNULL(done.Qty, 0);
        IF @Problem IS NOT NULL
            THROW 50034, @Problem, 1;

        INSERT INTO dbo.RETURN_REQUEST (OrderID, CustomerID, Reason, RequestDate, Status)
        VALUES (@OrderID, @CustomerID, LTRIM(RTRIM(@Reason)), GETDATE(), 'Requested');
        SET @ReturnID = SCOPE_IDENTITY();

        INSERT INTO dbo.RETURN_ITEM (ReturnID, OrderItemID, Quantity)
        SELECT @ReturnID, OrderItemID, Quantity FROM @Lines;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        SET @ReturnID = NULL;
        THROW;
    END CATCH
END
GO

CREATE OR ALTER PROCEDURE dbo.sp_ProcessReturn
    @ReturnID INT,
    @AdminID  INT,
    @Decision VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @Report TABLE (ProductName NVARCHAR(150), Size VARCHAR(20), Quantity INT,
                           StockBefore INT, StockAfter INT);
    BEGIN TRY
        BEGIN TRANSACTION;

        IF @Decision NOT IN ('Approved', 'Rejected')
            THROW 50040, 'The decision must be Approved or Rejected.', 1;

        UPDATE dbo.RETURN_REQUEST
        SET Status = @Decision, ProcessedDate = GETDATE(), AdminID = @AdminID
        WHERE ReturnID = @ReturnID AND Status = 'Requested';
        IF @@ROWCOUNT = 0
            THROW 50041, 'This request was already processed.', 1;

        IF @Decision = 'Approved'
        BEGIN
            INSERT INTO @Report (ProductName, Size, Quantity, StockBefore, StockAfter)
            SELECT p.ProductName, v.Size, ri.Quantity, v.StockQuantity, v.StockQuantity + ri.Quantity
            FROM dbo.RETURN_ITEM ri
            JOIN dbo.ORDER_ITEM oi ON oi.OrderItemID = ri.OrderItemID
            JOIN dbo.PRODUCT_VARIANT v WITH (UPDLOCK) ON v.VariantID = oi.VariantID
            JOIN dbo.PRODUCT p ON p.ProductID = v.ProductID
            WHERE ri.ReturnID = @ReturnID;

            UPDATE v
            SET v.StockQuantity = v.StockQuantity + r.Qty
            FROM dbo.PRODUCT_VARIANT v
            JOIN (SELECT oi.VariantID, SUM(ri.Quantity) AS Qty
                  FROM dbo.RETURN_ITEM ri
                  JOIN dbo.ORDER_ITEM oi ON oi.OrderItemID = ri.OrderItemID
                  WHERE ri.ReturnID = @ReturnID
                  GROUP BY oi.VariantID) r ON r.VariantID = v.VariantID;

            UPDATE dbo.PAYMENT SET PaymentStatus = 'Refunded'
            WHERE OrderID = (SELECT OrderID FROM dbo.RETURN_REQUEST WHERE ReturnID = @ReturnID);
        END

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH

    SELECT ProductName, Size, Quantity, StockBefore, StockAfter FROM @Report;
END
GO

CREATE OR ALTER PROCEDURE dbo.sp_RegisterCustomer
    @FullName     NVARCHAR(100),
    @Email        NVARCHAR(150),
    @Phone        VARCHAR(20),
    @PasswordHash CHAR(64),
    @CustomerID   INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRY
        BEGIN TRANSACTION;

        IF EXISTS (SELECT 1 FROM dbo.CUSTOMER WITH (UPDLOCK, HOLDLOCK) WHERE Email = @Email)
            THROW 50060, 'That email is already registered. Please log in instead.', 1;

        INSERT INTO dbo.CUSTOMER (FullName, Email, Phone, PasswordHash, RegisteredAt)
        VALUES (@FullName, @Email, @Phone, @PasswordHash, GETDATE());
        SET @CustomerID = SCOPE_IDENTITY();

        INSERT INTO dbo.CART (CustomerID, CreatedAt) VALUES (@CustomerID, GETDATE());

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        SET @CustomerID = NULL;
        THROW;
    END CATCH
END
GO

GRANT EXECUTE ON dbo.sp_PlaceOrder         TO role_customer;
GRANT EXECUTE ON dbo.sp_SubmitReturn       TO role_customer;
GRANT EXECUTE ON dbo.sp_RegisterCustomer   TO role_customer;
GRANT EXECUTE ON dbo.sp_RegisterCustomer   TO role_admin;
GRANT EXECUTE ON dbo.sp_SalesReport        TO role_admin;
GRANT EXECUTE ON dbo.sp_SearchOrders       TO role_admin;
GRANT EXECUTE ON dbo.sp_UpdateOrderStatus  TO role_admin;
GRANT EXECUTE ON dbo.sp_CancelOrder        TO role_admin;
GRANT EXECUTE ON dbo.sp_ProcessReturn      TO role_admin;
GO
