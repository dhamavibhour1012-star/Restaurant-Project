"""Console interface for the Spice Garden Restaurant Management System."""

import os
from restaurant import Bill, Menu, MenuItem, Order, Table
from restaurant.exceptions import RestaurantError

SALES_LOG = os.path.join("receipts", "sales_log.txt")


def create_default_menu():
    """Create the restaurant's starter menu."""
    menu = Menu()
    dishes = [
        ("M01", "Vegetable Samosa (2 pcs)", "Starters", 4.50, True),
        ("M02", "Onion Bhaji", "Starters", 4.25, True),
        ("M03", "Chicken Tikka", "Starters", 6.95, True),
        ("M04", "Paneer Tikka", "Starters", 6.50, True),
        ("M05", "Butter Chicken", "Mains", 12.95, True),
        ("M06", "Lamb Rogan Josh", "Mains", 14.50, True),
        ("M07", "Chana Masala", "Mains", 9.95, True),
        ("M08", "Palak Paneer", "Mains", 10.95, True),
        ("M09", "Prawn Malabar Curry", "Mains", 15.95, False),
        ("M10", "Steamed Basmati Rice", "Sides", 3.25, True),
        ("M11", "Garlic Naan", "Sides", 3.50, True),
        ("M12", "Tadka Dal", "Sides", 5.95, True),
        ("M13", "Gulab Jamun", "Desserts", 4.95, True),
        ("M14", "Mango Kulfi", "Desserts", 5.25, True),
        ("M15", "Mango Lassi", "Drinks", 3.95, True),
        ("M16", "Masala Chai", "Drinks", 2.75, True),
    ]
    for item_id, name, category, price, available in dishes:
        menu.add_item(MenuItem(item_id, name, category, price, available))
    return menu


def create_default_tables():
    """Create the 7 dining tables."""
    seats_by_table = {1: 2, 2: 2, 3: 4, 4: 4, 5: 4, 6: 6, 7: 8}
    return {num: Table(num, seats) for num, seats in seats_by_table.items()}


def get_int(prompt, min_val, max_val):
    """Keep asking until the user enters an integer in range."""
    while True:
        raw = input(prompt)
        try:
            num = int(raw)
        except ValueError:
            print("Please enter a whole number.")
            continue
        if min_val <= num <= max_val:
            return num
        print(f"Please enter a number between {min_val} and {max_val}.")


def get_text(prompt):
    """Keep asking until the user enters non-empty text."""
    while True:
        val = input(prompt).strip()
        if val:
            return val
        print("Input cannot be empty.")


def ask_yes_no(prompt):
    """Ask a y/n question and return True or False."""
    while True:
        ans = input(prompt + " (y/n): ").strip().lower()
        if ans in ("y", "yes"):
            return True
        if ans in ("n", "no"):
            return False
        print("Please type y or n.")


class RestaurantApp:
    """Main console app for Spice Garden."""

    def __init__(self, sales_log=SALES_LOG):
        self.menu = create_default_menu()
        self.tables = create_default_tables()
        self.sales_log = sales_log
        self.sales = self.load_sales()
        self.next_order_id = self.get_next_order_id()

    def load_sales(self):
        """Read past sales from the text log file if it exists."""
        sales = []
        if not os.path.exists(self.sales_log):
            return sales
        try:
            with open(self.sales_log, "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.strip().split("|")
                    if len(parts) != 6:
                        continue
                    sales.append({
                        "order_id": int(parts[0]),
                        "date": parts[1],
                        "table": int(parts[2]),
                        "items": int(parts[3]),
                        "tax": float(parts[4]),
                        "total": float(parts[5]),
                    })
        except (OSError, ValueError):
            print("Warning: could not read some entries from sales log.")
        return sales

    def save_sale(self, bill):
        """Append a paid bill summary to the text sales log."""
        info = bill.summary()
        self.sales.append(info)
        os.makedirs(os.path.dirname(self.sales_log) or ".", exist_ok=True)
        line = (
            f"{info['order_id']}|{info['date']}|{info['table']}|"
            f"{info['items']}|{info['tax']:.2f}|{info['total']:.2f}\n"
        )
        try:
            with open(self.sales_log, "a", encoding="utf-8") as f:
                f.write(line)
        except OSError:
            raise RestaurantError("Could not write to sales log file.")

    def get_next_order_id(self):
        if not self.sales:
            return 1
        return max(s["order_id"] for s in self.sales) + 1

    def choose_table(self):
        num = get_int("Table number: ", 1, 99)
        if num not in self.tables:
            raise RestaurantError(f"There is no table {num}.")
        return self.tables[num]

    def view_menu(self):
        print(self.menu)

    def search_menu(self):
        results = self.menu.search(get_text("Search for: "))
        if not results:
            print("No matching dishes.")
            return
        for item in results:
            print(item)

    def view_tables(self):
        for table in self.tables.values():
            print(table)

    def seat_guests(self):
        print("Free tables:")
        for table in self.tables.values():
            if table.is_available():
                print(" ", table)

        table = self.choose_table()
        if not table.is_available():
            raise RestaurantError(f"Table {table.number} is already occupied.")

        guests = get_int("Number of guests: ", 1, 20)
        order = Order(self.next_order_id, table.number)
        table.seat_guests(guests, order)
        self.next_order_id += 1
        print(
            f"Seated {guests} guests at table {table.number}. "
            f"Opened order #{order.order_id}."
        )

    def edit_order(self):
        order = self.choose_table().get_order()
        while True:
            print()
            print(order)
            prompt = "[A]dd item, [R]emove item, [D]one: "
            action = input(prompt).strip().lower()
            if action == "d":
                break
            try:
                if action == "a":
                    item = self.menu.get_item(get_text("Item ID: "))
                    qty = get_int("Quantity: ", 1, 20)
                    order.add_item(item, qty)
                    print(f"Added {qty} x {item.name}.")
                elif action == "r":
                    item_id = get_text("Item ID to remove: ")
                    qty = get_int("How many to remove (0 = all): ", 0, 20)
                    order.remove_item(item_id, qty)
                    print("Removed.")
                else:
                    print("Please enter A, R, or D.")
            except RestaurantError as err:
                print(f"Error: {err}")

    def view_order(self):
        print(self.choose_table().get_order())

    def bill_and_pay(self):
        table = self.choose_table()
        order = table.get_order()
        if order.is_empty():
            print("This order is empty. Add some items first.")
            return

        bill = Bill(order)
        if ask_yes_no("Apply a discount?"):
            while True:
                try:
                    bill.apply_discount(input("Discount % (0-50): "))
                    break
                except RestaurantError as err:
                    print(err)

        print(bill.receipt_text())
        if not ask_yes_no("Has the customer paid?"):
            print("Order left open.")
            return

        order.mark_paid()
        self.save_sale(bill)
        path = bill.save_receipt("receipts")
        table.clear()
        print(f"Payment recorded. Receipt saved to {path}")

    def manage_menu(self):
        print("1. Add item")
        print("2. Change price")
        print("3. Toggle sold out")
        print("4. Remove item")
        print("0. Back")
        choice = get_int("Choose: ", 0, 4)
        if choice == 0:
            return

        if choice == 1:
            item = MenuItem(
                self.menu.next_item_id(),
                get_text("Name: "),
                get_text("Category: "),
                get_text("Price (£): "),
            )
            self.menu.add_item(item)
            print(f"Added: {item}")
        else:
            item = self.menu.get_item(get_text("Item ID: "))
            if choice == 2:
                item.update_price(get_text(f"New price for {item.name}: "))
                print(f"Updated: {item}")
            elif choice == 3:
                item.set_availability(not item.available)
                print(f"Updated: {item}")
            elif choice == 4:
                if ask_yes_no(f"Remove {item.name}?"):
                    self.menu.remove_item(item.item_id)
                    print("Removed.")

    def sales_report(self):
        if not self.sales:
            print("No sales recorded yet.")
            return

        total_orders = len(self.sales)
        total_items = sum(s["items"] for s in self.sales)
        total_revenue = sum(s["total"] for s in self.sales)
        total_tax = sum(s["tax"] for s in self.sales)

        by_date = {}
        for sale in self.sales:
            day = sale["date"][:10]
            by_date[day] = by_date.get(day, 0.0) + sale["total"]

        print("\n--- Sales Report ---")
        for day in sorted(by_date):
            print(f"{day}: £{by_date[day]:.2f}")
        print("--------------------")
        print(f"Orders paid:         {total_orders}")
        print(f"Items sold:          {total_items}")
        print(f"Total revenue:       £{total_revenue:.2f}")
        print(f"VAT collected:       £{total_tax:.2f}")
        print(f"Average order value: £{total_revenue / total_orders:.2f}")

    def confirm_exit(self):
        unpaid = [
            t.number for t in self.tables.values() if not t.is_available()
        ]
        if not unpaid:
            return True
        msg = f"Tables {unpaid} still have unpaid orders. Exit anyway?"
        return ask_yes_no(msg)

    def run(self):
        """Run the main menu loop until the user exits."""
        while True:
            print("\n=== Spice Garden Restaurant ===")
            print("1. View menu")
            print("2. Search menu")
            print("3. View tables")
            print("4. Seat guests / new order")
            print("5. Add / remove items")
            print("6. View table order")
            print("7. Bill & payment")
            print("8. Manage menu items")
            print("9. Sales report")
            print("0. Exit")

            choice = get_int("Select an option: ", 0, 9)

            if choice == 0:
                if self.confirm_exit():
                    print("Goodbye!")
                    break
                continue

            try:
                if choice == 1:
                    self.view_menu()
                elif choice == 2:
                    self.search_menu()
                elif choice == 3:
                    self.view_tables()
                elif choice == 4:
                    self.seat_guests()
                elif choice == 5:
                    self.edit_order()
                elif choice == 6:
                    self.view_order()
                elif choice == 7:
                    self.bill_and_pay()
                elif choice == 8:
                    self.manage_menu()
                elif choice == 9:
                    self.sales_report()
            except (RestaurantError, ValueError) as err:
                print(f"Error: {err}")


if __name__ == "__main__":
    app = RestaurantApp()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\nGoodbye!")
