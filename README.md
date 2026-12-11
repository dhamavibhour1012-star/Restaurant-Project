# Spice Garden Restaurant Management System

A Python console application built for **Spice Garden**, a small fictional Indian restaurant. Staff use it from the terminal to manage the menu, seat guests at tables, take orders, print and save bills/receipts, and view a sales report.

## Purpose

Small restaurants that still take orders on paper and add bills by hand often run into calculation mistakes with VAT or discounts, lose track of sold-out dishes, and have no easy way to review daily sales. This program keeps menu items, table occupancy, orders, billing, and sales logs organized in one simple terminal app.

## Installation and Running

Requires **Python 3.8 or newer**. No external packages are needed since it only uses Python's standard library (`os`, `datetime`, `unittest`).

```bash
git clone <repository-url>
cd Restaurant_Management_System
python3 main.py
```

(On Windows, use `python main.py`.)

To run the unit tests:

```bash
python3 -m unittest discover tests -v
```

## Example Usage

```text
=== Spice Garden Restaurant ===
1. View menu
2. Search menu
3. View tables
4. Seat guests / new order
5. Add / remove items
6. View table order
7. Bill & payment
8. Manage menu items
9. Sales report
0. Exit
Select an option: 4
Free tables:
  Table 1 (2 seats) - free
  Table 2 (2 seats) - free
  Table 3 (4 seats) - free
...
Table number: 3
Number of guests: 3
Seated 3 guests at table 3. Opened order #1.

Select an option: 5
Table number: 3

Order #1 | Table 3 | OPEN
  (no items yet)
[A]dd item, [R]emove item, [D]one: a
Item ID: M05
Quantity: 2
Added 2 x Butter Chicken.
[A]dd item, [R]emove item, [D]one: a
Item ID: M09
Quantity: 1
Error: Prawn Malabar Curry is sold out.
[A]dd item, [R]emove item, [D]one: d

Select an option: 7
Table number: 3
Apply a discount? (y/n): y
Discount % (0-50): 10
==========================================
         Spice Garden Restaurant
==========================================
Order #1   Table 3
Date: 10/12/2026 11:05
------------------------------------------
2 x Butter Chicken             £  25.90
------------------------------------------
Subtotal                       £  25.90
Discount (10%)                -£   2.59
VAT (20%)                      £   4.66
Service (10%)                  £   2.33
==========================================
TOTAL                          £  30.30
==========================================
      Thank you for dining with us!
Has the customer paid? (y/n): y
Payment recorded. Receipt saved to receipts/receipt_1.txt
```

## Key Features

- View the menu by category, search dishes, add/remove items, update prices, and toggle sold-out status.
- View free and occupied tables and seat groups within each table's seat capacity.
- Open an order per table, add or remove dishes, block sold-out items, and lock orders after payment.
- Calculate bills with optional discount (0-50%), 20% VAT, and 10% service charge, and save receipts to `receipts/receipt_N.txt`.
- Save paid sales to `receipts/sales_log.txt` and load them back for the sales report.

## Files

- `main.py` - main console menu, `RestaurantApp`, and sales log file I/O
- `restaurant/__init__.py` - package exports
- `restaurant/menu.py` - `MenuItem` and `Menu` classes
- `restaurant/table.py` - `Table` class
- `restaurant/order.py` - `Order` class
- `restaurant/bill.py` - `Bill` class and receipt file saving
- `restaurant/exceptions.py` - `RestaurantError` exception
- `tests/test_restaurant.py` - 15 unit tests
- `docs/REPORT.md` - written project report
- `docs/diagrams/` - class diagram, program flow, and order lifecycle diagrams
