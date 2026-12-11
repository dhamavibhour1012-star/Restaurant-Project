"""Order class for tracking items ordered by a table."""

from datetime import datetime
from restaurant.exceptions import RestaurantError


class Order:
    """Tracks the dishes ordered at one table."""

    def __init__(self, order_id, table_number):
        self.order_id = order_id
        self.table_number = table_number
        self.created_at = datetime.now()
        self.status = "open"
        self.lines = {}  # item_id -> {"item": MenuItem, "quantity": int}

    def check_open(self):
        if self.status == "paid":
            raise RestaurantError(
                f"Order #{self.order_id} is already paid."
            )

    def add_item(self, menu_item, quantity=1):
        """Add portions of a dish to the order."""
        self.check_open()
        if quantity <= 0:
            raise RestaurantError("Quantity must be at least 1.")
        if not menu_item.available:
            raise RestaurantError(f"{menu_item.name} is sold out.")

        if menu_item.item_id in self.lines:
            self.lines[menu_item.item_id]["quantity"] += quantity
        else:
            self.lines[menu_item.item_id] = {
                "item": menu_item,
                "quantity": quantity,
            }

    def remove_item(self, item_id, quantity=0):
        """Remove some or all portions of an item (0 removes all)."""
        self.check_open()
        key = item_id.strip().upper()
        if key not in self.lines:
            raise RestaurantError(f"Item '{key}' is not in this order.")

        if quantity == 0 or quantity >= self.lines[key]["quantity"]:
            del self.lines[key]
        else:
            self.lines[key]["quantity"] -= quantity

    def subtotal(self):
        total = 0
        for line in self.lines.values():
            total += line["item"].price * line["quantity"]
        return round(total, 2)

    def item_count(self):
        return sum(line["quantity"] for line in self.lines.values())

    def is_empty(self):
        return len(self.lines) == 0

    def mark_paid(self):
        """Lock the order once payment is taken."""
        self.check_open()
        if self.is_empty():
            raise RestaurantError("Cannot pay for an empty order.")
        self.status = "paid"

    def __str__(self):
        header = (
            f"Order #{self.order_id} | Table {self.table_number} | "
            f"{self.status.upper()}"
        )
        if self.is_empty():
            return header + "\n  (no items yet)"
        rows = [header]
        for line in self.lines.values():
            item = line["item"]
            qty = line["quantity"]
            cost = item.price * qty
            rows.append(
                f"  {item.item_id}  {item.name:<24} x{qty:<3} £{cost:.2f}"
            )
        rows.append(f"  Subtotal: £{self.subtotal():.2f}")
        return "\n".join(rows)
