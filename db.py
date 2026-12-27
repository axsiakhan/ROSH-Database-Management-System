import hashlib
import re
from datetime import datetime

import pyodbc


SERVER=r"AYZAH-2005\AYZAHSQLSERVER"      
DATABASE="ROSH_DB"                    


def _pickDriver():
    found=[d for d in pyodbc.drivers() if "for SQL Server" in d and d.startswith("ODBC Driver")]
    found.sort(key=lambda d: int("".join(ch for ch in d.split()[2] if ch.isdigit()) or 0), reverse=True)
    return found[0] if found else "ODBC Driver 18 for SQL Server"


DRIVER=_pickDriver()
ENCRYPTION="Encrypt=yes;TrustServerCertificate=yes;"

CONNECTION_STRING=(
    f"DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};"
    f"Trusted_Connection=yes;{ENCRYPTION}"
)

ROLE_LOGINS={
    "customer": ("rosh_customer", "Customer@1234"),
    "admin": ("rosh_admin", "Admin@1234"),
}
_currentRole="customer"  
_roleWarned=set()


def useRole(role):
    global _currentRole
    _currentRole="admin" if role == "admin" else "customer"


ADMIN_ACCESS_CODE="ROSH-ADMIN-2026"


class AppError(Exception):
    pass


def now():
    return datetime.now().replace(microsecond=0)


def hashPassword(password):
    
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def friendlyError(exc):
    text=str(exc)
    low=text.lower()
    if isinstance(exc, AppError):
        return text
    match=re.search(r"\[SQL Server\](.*?)\s*\(5\d{4}\)", text)
    if match:
        return match.group(1).strip()
    if "could not find stored procedure" in low:
        return ("A stored procedure is missing.\n"
                "Please run database/03_procedures.sql in SQL Server Management Studio.")
    if "execute permission was denied" in low:
        return "Permission denied - please run database/03_procedures.sql again (it grants EXECUTE)."
    if "im002" in low or "08001" in low or "28000" in low or "login failed" in low:
        return ("Could not connect to SQL Server.\n"
                "Please check SERVER and DATABASE at the top of db.py, and that an ODBC Driver for SQL Server is installed.")
    if "unique" in low or "duplicate" in low:
        return "That value already exists - it has to be unique (for example a duplicate email or size)."
    if "check constraint" in low:
        return "That value is not allowed by the database rules (for example, stock cannot go below zero)."
    if "foreign key" in low or "reference constraint" in low:
        return "This record is connected to other records, so the database will not allow that change."
    return "Database error: " + text


def _connect(autocommit):
    login=ROLE_LOGINS.get(_currentRole)
    if login:                                     
        text=(f"DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};"
              f"UID={login[0]};PWD={login[1]};{ENCRYPTION}")
        try:
            return pyodbc.connect(text, autocommit=autocommit)
        except pyodbc.Error as exc:
            if "28000" in str(exc) or "login failed" in str(exc).lower():
                if _currentRole not in _roleWarned:
                    _roleWarned.add(_currentRole)
                    print(f"[db] WARNING: login '{login[0]}' failed - using Windows login instead. "
                          "Run database/02_roles.sql and enable Mixed Mode to use real roles.")
            else:
                raise
    return pyodbc.connect(CONNECTION_STRING, autocommit=autocommit)


def _run(cursor, sql, params):
    if params:
        cursor.execute(sql, params)
    else:
        cursor.execute(sql)


def _rowsAsDicts(cursor):
    names=[col[0] for col in cursor.description]
    return [dict(zip(names, row)) for row in cursor.fetchall()]


def fetchAll(sql, params=()):
    conn=_connect(autocommit=True)
    try:
        cur=conn.cursor()
        _run(cur, sql, params)
        return _rowsAsDicts(cur)
    finally:
        conn.close()


def fetchSets(sql, params=()):
    conn=_connect(autocommit=True)
    try:
        cur=conn.cursor()
        _run(cur, sql, params)
        sets=[]
        while True:
            if cur.description is not None:
                sets.append(_rowsAsDicts(cur))
            if not cur.nextset():
                break
        return sets
    finally:
        conn.close()


def fetchOne(sql, params=()):
    rows=fetchAll(sql, params)
    return rows[0] if rows else None


def execute(sql, params=()):
    conn=_connect(autocommit=True)
    try:
        cur=conn.cursor()
        _run(cur, sql, params)
        return cur.rowcount
    finally:
        conn.close()


def insert(sql, params=()):
    with transaction() as tx:
        return tx.insert(sql, params)


class transaction:

    def __enter__(self):
        self.conn=_connect(autocommit=False)
        self.cur=self.conn.cursor()
        return self

    def fetchAll(self, sql, params=()):
        _run(self.cur, sql, params)
        return _rowsAsDicts(self.cur)

    def fetchOne(self, sql, params=()):
        rows=self.fetchAll(sql, params)
        return rows[0] if rows else None

    def execute(self, sql, params=()):
        _run(self.cur, sql, params)
        return self.cur.rowcount

    def insert(self, sql, params=()):
        _run(self.cur, sql, params)
        self.cur.execute("SELECT @@IDENTITY")
        return int(self.cur.fetchone()[0])

    def __exit__(self, excType, exc, tb):
        try:
            if excType is None:
                self.conn.commit()
            else:
                self.conn.rollback()
        finally:
            self.conn.close()
        return False        


CART_ITEMS_SQL="""
    SELECT ci.VariantID, ci.Quantity, v.Size, v.StockQuantity,
           p.ProductID, p.ProductName, p.Price, c.CategoryName
    FROM CART_ITEM ci
    JOIN CART ct             ON ct.CartID = ci.CartID
    JOIN PRODUCT_VARIANT v   ON v.VariantID = ci.VariantID
    JOIN PRODUCT p           ON p.ProductID = v.ProductID
    JOIN CATEGORY c          ON c.CategoryID = p.CategoryID
    WHERE ct.CustomerID = ?
    ORDER BY ci.AddedAt, ci.VariantID
"""


def getCartId(customerId):

    row=fetchOne("SELECT CartID FROM CART WHERE CustomerID = ?", (customerId,))
    if row:
        return row["CartID"]
    return insert("INSERT INTO CART (CustomerID, CreatedAt) VALUES (?, ?)",
                  (customerId, now()))


def cartCount(customerId):
    row=fetchOne(
        "SELECT COALESCE(SUM(ci.Quantity), 0) AS N "
        "FROM CART_ITEM ci JOIN CART ct ON ct.CartID = ci.CartID "
        "WHERE ct.CustomerID = ?", (customerId,))
    return int(row["N"])
