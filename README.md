# ROSH: Online Clothing Store Management System

A desktop application for a modest-wear store, built with Python, PyQt6 and Microsoft SQL Server. Database course project by Group 8.

## Features

- **Guests:** browse the catalogue and register or log in
- **Customers:** manage a cart, check out, track or cancel orders and request returns
- **Admins:** manage products, orders and returns, view sales reports
- PDF invoices and sales reports

## Database

- 13 tables with indexes and 2 views
- Stored procedures for orders, returns, registration, search and sales reports
- Transactions and row locking during order placement
- Separate database roles for customers and admins

## Requirements

- Python 3
- Microsoft SQL Server and SQL Server Management Studio (SSMS)
- ODBC Driver 18 (or 17) for SQL Server

```bash
pip install PyQt6 pyodbc
```

## Setup

1. In SSMS, run these files from `database/` in order:
   1. `ROSH_DB.sql` creates the database and sample data. **Rerunning it resets the tables.**
   2. `02_roles.sql` creates the logins and roles.
   3. `03_procedures.sql` creates the stored procedures.
2. Enable **SQL Server and Windows Authentication mode** and restart SQL Server, so the role logins work.
3. In `db.py`, set `SERVER` to your SQL Server instance name.
4. Run the app:

```bash
python main.py
```

The files `04` to `06` in `database/` are optional demonstrations.

## Security notes

This is a course project and is not ready for real use:

- Database logins and the admin registration code are stored in the source code.
- Passwords are hashed with unsalted SHA-256.
- The customer database role can insert into the `ADMIN` table.
- If a role login fails, the app falls back to Windows authentication.

## Credits

Product images and the ROSH name belong to their owners ([rosh.com.pk](https://rosh.com.pk)).
