"""Bill class for calculating totals and saving text receipts."""

import os
from restaurant.exceptions import RestaurantError

RESTAURANT_NAME = "Spice Garden Restaurant"
VAT_RATE = 0.20
SERVICE_RATE = 0.10


class Bill:
    """Calculates discount, VAT, service charge, and saves receipts."""

    def __init__(self, order):
        self.order = order
        self.discount_percent = 0

    def apply_discount(self, percent):
        """Apply a discount between 0% and 50%."""
        try:
            percent = float(percent)
        except ValueError:
            raise RestaurantError("Discount must be a number.")
        if percent < 0 or percent > 50:
            raise RestaurantError("Discount must be between 0 and 50%.")
        self.discount_percent = percent

    def subtotal(self):
        return self.order.subtotal()

    def discount_amount(self):
        return round(self.subtotal() * self.discount_percent / 100, 2)

    def amount_after_discount(self):
        return round(self.subtotal() - self.discount_amount(), 2)

    def vat(self):
        return round(self.amount_after_discount() * VAT_RATE, 2)

    def service_charge(self):
        return round(self.amount_after_discount() * SERVICE_RATE, 2)

    def total(self):
        return round(
            self.amount_after_discount() + self.vat() + self.service_charge(),
            2,
        )

    def summary(self):
        """Return a dictionary of key bill values for logging sales."""
        return {
            "order_id": self.order.order_id,
            "date": self.order.created_at.strftime("%Y-%m-%d %H:%M"),
            "table": self.order.table_number,
            "items": self.order.item_count(),
            "subtotal": self.subtotal(),
            "discount": self.discount_amount(),
            "tax": self.vat(),
            "service": self.service_charge(),
            "total": self.total(),
        }

    def receipt_text(self):
        """Format the bill as a printable text receipt."""
        lines = [
            "==========================================",
            f"         {RESTAURANT_NAME}",
            "==========================================",
            f"Order #{self.order.order_id}   Table {self.order.table_number}",
            self.order.created_at.strftime("Date: %d/%m/%Y %H:%M"),
            "------------------------------------------",
        ]
        for line in self.order.lines.values():
            item = line["item"]
            qty = line["quantity"]
            cost = item.price * qty
            lines.append(f"{qty} x {item.name:<26} £{cost:>7.2f}")

        lines.append("------------------------------------------")
        lines.append(f"{'Subtotal':<30} £{self.subtotal():>7.2f}")
        if self.discount_percent > 0:
            label = f"Discount ({self.discount_percent:g}%)"
            lines.append(f"{label:<29}-£{self.discount_amount():>7.2f}")
        lines.append(f"{'VAT (20%)':<30} £{self.vat():>7.2f}")
        lines.append(f"{'Service (10%)':<30} £{self.service_charge():>7.2f}")
        lines.append("==========================================")
        lines.append(f"{'TOTAL':<30} £{self.total():>7.2f}")
        lines.append("==========================================")
        lines.append("      Thank you for dining with us!")
        return "\n".join(lines)

    def save_receipt(self, folder="receipts"):
        """Write the receipt to a .txt file and return its path."""
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, f"receipt_{self.order.order_id}.txt")
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.receipt_text() + "\n")
        except OSError:
            raise RestaurantError(f"Could not save receipt to {path}.")
        return path
