USE master;
IF SUSER_ID('rosh_customer') IS NULL CREATE LOGIN rosh_customer WITH PASSWORD = 'Customer@1234', CHECK_POLICY = OFF;
IF SUSER_ID('rosh_admin')    IS NULL CREATE LOGIN rosh_admin    WITH PASSWORD = 'Admin@1234',    CHECK_POLICY = OFF;
GO
USE ROSH_DB;
IF USER_ID('rosh_customer') IS NULL CREATE USER rosh_customer FOR LOGIN rosh_customer;
IF USER_ID('rosh_admin')    IS NULL CREATE USER rosh_admin    FOR LOGIN rosh_admin;
IF DATABASE_PRINCIPAL_ID('role_customer') IS NULL CREATE ROLE role_customer;
IF DATABASE_PRINCIPAL_ID('role_admin')    IS NULL CREATE ROLE role_admin;
ALTER ROLE role_customer ADD MEMBER rosh_customer;
ALTER ROLE role_admin    ADD MEMBER rosh_admin;
GO
GRANT SELECT ON dbo.CATEGORY TO role_customer;
GRANT SELECT ON dbo.PRODUCT TO role_customer;
GRANT SELECT ON dbo.PRODUCT_VARIANT TO role_customer;
GRANT SELECT ON dbo.CUSTOMER TO role_customer;
GRANT SELECT ON dbo.ADMIN TO role_customer;
GRANT SELECT ON dbo.ADDRESS TO role_customer;
GRANT SELECT ON dbo.CART TO role_customer;
GRANT SELECT ON dbo.CART_ITEM TO role_customer;
GRANT SELECT ON dbo.ORDERS TO role_customer;
GRANT SELECT ON dbo.ORDER_ITEM TO role_customer;
GRANT SELECT ON dbo.PAYMENT TO role_customer;
GRANT SELECT ON dbo.RETURN_REQUEST TO role_customer;
GRANT SELECT ON dbo.RETURN_ITEM TO role_customer;

GRANT INSERT ON dbo.CUSTOMER TO role_customer;
GRANT INSERT ON dbo.ADMIN TO role_customer;
GRANT INSERT ON dbo.ADDRESS TO role_customer;
GRANT INSERT ON dbo.CART TO role_customer;
GRANT INSERT ON dbo.CART_ITEM TO role_customer;
GRANT INSERT ON dbo.ORDERS TO role_customer;
GRANT INSERT ON dbo.ORDER_ITEM TO role_customer;
GRANT INSERT ON dbo.PAYMENT TO role_customer;
GRANT INSERT ON dbo.RETURN_REQUEST TO role_customer;
GRANT INSERT ON dbo.RETURN_ITEM TO role_customer;
GRANT UPDATE ON dbo.ADDRESS TO role_customer;
GRANT UPDATE ON dbo.CART_ITEM TO role_customer;
GRANT UPDATE ON dbo.PRODUCT_VARIANT (StockQuantity) TO role_customer;
GRANT DELETE ON dbo.CART_ITEM TO role_customer;
GRANT SELECT, INSERT, UPDATE, DELETE ON SCHEMA::dbo TO role_admin;
DENY DELETE ON dbo.ORDERS TO role_admin;
DENY DELETE ON dbo.ORDER_ITEM TO role_admin;
DENY DELETE ON dbo.PAYMENT TO role_admin;
DENY DELETE ON dbo.RETURN_REQUEST TO role_admin;
DENY DELETE ON dbo.RETURN_ITEM TO role_admin;
GO
