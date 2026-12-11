"""Table class for tracking seats and active orders."""

from restaurant.exceptions import RestaurantError


class Table:
    """Represents a dining table and its current order."""

    def __init__(self, number, seats):
        self.number = number
        self.seats = seats
        self.guests = 0
        self.current_order = None

    def is_available(self):
        return self.guests == 0

    def seat_guests(self, guests, order):
        """Seat guests at this table and link their order."""
        if not self.is_available():
            raise RestaurantError(f"Table {self.number} is already occupied.")
        if guests <= 0:
            raise RestaurantError("Number of guests must be at least 1.")
        if guests > self.seats:
            raise RestaurantError(
                f"Table {self.number} only has {self.seats} seats."
            )
        self.guests = guests
        self.current_order = order

    def get_order(self):
        """Return the active order or raise an error if none exists."""
        if self.current_order is None:
            raise RestaurantError(f"Table {self.number} has no open order.")
        return self.current_order

    def clear(self):
        """Free the table after guests pay and leave."""
        self.guests = 0
        self.current_order = None

    def __str__(self):
        if self.is_available():
            status = "free"
        else:
            oid = self.current_order.order_id
            status = f"occupied ({self.guests} guests, order #{oid})"
        return f"Table {self.number} ({self.seats} seats) - {status}"
