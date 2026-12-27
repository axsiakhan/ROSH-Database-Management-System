import db

TABLES=["CUSTOMER","ADMIN","ADDRESS","CATEGORY","PRODUCT","PRODUCT_VARIANT","CART",
        "CART_ITEM","ORDERS","ORDER_ITEM","PAYMENT","RETURN_REQUEST","RETURN_ITEM"]

print("Driver :", db.DRIVER)
print("Server :", db.SERVER, " Database:", db.DATABASE)
try:
    for t in TABLES:
        print(f"  {t:16s} {db.fetchOne(f'SELECT COUNT(*) AS N FROM {t}')['N']} rows")
    for role in ("customer", "admin"):
        db.useRole(role)
        who=db.fetchOne("SELECT SUSER_NAME() AS L, USER_NAME() AS U")
        print(f"Role '{role}' connects as login={who['L']} user={who['U']}")
except Exception as exc:
    print("FAILED:", db.friendlyError(exc), "\n", exc)
