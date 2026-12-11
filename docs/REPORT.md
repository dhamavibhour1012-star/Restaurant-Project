# Spice Garden Restaurant Management System - Project Report

## 1. Introduction

For this project, I built a Python console application for **Spice Garden**, a small fictional Indian restaurant with 7 dining tables and 16 dishes and drinks on its menu.

In many small restaurants, staff still write orders down on paper and calculate totals by hand. That leads to three everyday problems: mistakes on bills when applying discounts, VAT, or service charges; accidentally taking orders for dishes that have sold out; and having no quick record of daily revenue.

The purpose of this program is to give front-of-house staff a simple menu-driven terminal tool to handle day-to-day service. Its scope covers:

- viewing, searching, and updating the menu (prices, new dishes, sold-out flags)
- checking table availability and seating groups within seat limits
- opening and editing table orders
- calculating itemised bills with optional discounts, 20% VAT, and 10% service charge
- saving text receipts and recording sales to a text log for reporting

Things like kitchen display screens, ingredient stock control, staff logins, and card payment terminals are outside the scope of this project.

## 2. System Design

I designed the system around six main classes, each responsible for one part of the restaurant:

- **`MenuItem` (`restaurant/menu.py`):** stores one dish's ID, name, category, price, and availability, with methods to update prices, toggle availability, and match search keywords.
- **`Menu` (`restaurant/menu.py`):** stores all `MenuItem` objects in a dictionary keyed by `item_id`, supporting lookups, searching, category listing, adding/removing items, and generating new IDs.
- **`Table` (`restaurant/table.py`):** tracks a table's seat capacity, current guest count, and active `Order`, preventing double-seating or exceeding the table's seats.
- **`Order` (`restaurant/order.py`):** holds the dishes and quantities ordered at a table, computes the subtotal and item count, blocks sold-out dishes, and locks the order once paid.
- **`Bill` (`restaurant/bill.py`):** wraps an `Order` to calculate discount, 20% VAT, 10% service charge, and final total, formats the receipt, and saves it to a `.txt` file.
- **`RestaurantApp` (`main.py`):** runs the interactive menu loop, validates user input via helper functions (`get_int`, `get_text`, `ask_yes_no`), and connects user choices to the classes above.

Every class has at least 5 methods (from 5 to 15). Relationships between the classes are shown in the class diagram:

![Class diagram](diagrams/class_diagram.svg)

**Data management and file handling:** The starter menu and 7 tables are initialized in Python so the program runs immediately with no external setup. For file I/O, every paid bill is saved in two places using plain text files:

1. `Bill.save_receipt()` writes a formatted receipt to `receipts/receipt_N.txt`.
2. `RestaurantApp.save_sale()` appends a pipe-separated summary line to `receipts/sales_log.txt`, and `RestaurantApp.load_sales()` reads that file back on startup so the sales report and order numbering continue across runs.

## 3. Implementation Overview

- **Classes and objects:** Real-world entities (`MenuItem`, `Menu`, `Table`, `Order`, `Bill`, `RestaurantApp`) are separated into their own classes so each one stays short and focused.
- **Control structures:** `while True` loops drive the main menu, order-editing loop, and input validation helpers. `for` loops iterate over menu categories, order lines, tables, and sales records. `if/elif/else` checks handle menu routing and enforce rules like table capacity, sold-out items, and discount bounds (0-50%).
- **File I/O:** Both reading (`"r"`) and writing/appending (`"w"`, `"a"`) are done using `with open(..., encoding="utf-8")` so files always close cleanly and the `£` currency symbol works reliably.
- **Exception handling:** A custom `RestaurantError` class in `restaurant/exceptions.py` is raised whenever a business rule fails (such as ordering a sold-out dish, editing a paid order, or entering a bad price). In `main.py`, a `try/except (RestaurantError, ValueError)` block catches errors and prints a message without crashing the program. `KeyboardInterrupt` is also caught so `Ctrl+C` exits cleanly.
- **Modularity and PEP 8:** The code is split into `main.py` and the `restaurant/` package (5 modules). All files follow PEP 8 naming (`snake_case` for functions/variables, `CapWords` for classes, `UPPER_CASE` for constants), keep lines within 79 characters, and include docstrings and comments.

## 4. Testing and Demonstration

I tested the program both manually in the terminal and with **15 automated unit tests** in `tests/test_restaurant.py` using `unittest`.

The unit tests cover:
- menu lookups (case-insensitive), missing IDs, invalid/negative prices, duplicate IDs, searching, and updating items
- order subtotals, item counts, partial and full item removal, blocking sold-out dishes and zero quantities, and locking paid orders
- bill discount, VAT, service charge, total calculations, and rejecting discounts over 50%
- table capacity limits, occupied table checks, and clearing tables
- file I/O: saving receipts to a temporary directory and writing/reloading `sales_log.txt`

Running `python3 -m unittest discover tests -v` passes all 15 tests (`Ran 15 tests in 0.001s - OK`).

Examples of manual testing and error handling:
- Entering `abc` for a table number prints `Please enter a whole number.` and prompts again.
- Selecting menu option `12` prints `Please enter a number between 0 and 9.`.
- Ordering `M09` (Prawn Malabar Curry, marked sold out) prints `Error: Prawn Malabar Curry is sold out.`.
- Trying to seat 5 guests at a 4-seat table prints `Error: Table 3 only has 4 seats.`.
- Applying a `75`% discount prints `Discount must be between 0 and 50%.` and asks again.
- Exiting while a table is still unpaid asks `Tables [3] still have unpaid orders. Exit anyway? (y/n):`.

## 5. Reflection

**Challenges:** Early on I noticed that seating guests asked for the guest count *before* checking whether the chosen table was already occupied, so I moved the availability check earlier. I also had to make sure editing an order caught errors inside the order loop rather than kicking the user back out to the main menu on a typo.

**Lessons learned:** Splitting the program into small classes inside a package made debugging much easier because I could test `Menu`, `Order`, `Bill`, and `Table` independently before wiring up the CLI. Writing unit tests alongside the code also gave me confidence when refactoring file handling and input validation.

**Future improvements:**
- Save menu edits and currently open (unpaid) orders to disk so nothing is lost if the terminal closes mid-service.
- Support splitting a bill between guests and recording payment methods (cash/card).
- Add a simple graphical interface using Tkinter so staff can click dishes instead of typing item IDs.
