"""MenuItem and Menu classes for managing restaurant dishes."""

from restaurant.exceptions import RestaurantError


def validate_price(price):
    """Check that a price is a positive number and round it to 2 decimals."""
    try:
        val = round(float(price), 2)
    except ValueError:
        raise RestaurantError(f"'{price}' is not a valid price.")
    if val <= 0:
        raise RestaurantError("Price must be greater than 0.")
    return val


class MenuItem:
    """One dish or drink on the menu."""

    def __init__(self, item_id, name, category, price, available=True):
        self.item_id = item_id.strip().upper()
        self.name = name.strip()
        self.category = category.strip().title()
        self.price = validate_price(price)
        self.available = available

    def update_price(self, new_price):
        """Update the item's price after validating it."""
        self.price = validate_price(new_price)

    def set_availability(self, available):
        """Mark the dish as available or sold out."""
        self.available = available

    def matches(self, keyword):
        """Return True if the dish name or category contains keyword."""
        kw = keyword.strip().lower()
        return kw in self.name.lower() or kw in self.category.lower()

    def __str__(self):
        line = f"{self.item_id}  {self.name:<26} £{self.price:.2f}"
        if not self.available:
            line += " (sold out)"
        return line


class Menu:
    """Stores all menu items in a dictionary keyed by item_id."""

    def __init__(self):
        self.items = {}

    def add_item(self, item):
        """Add a MenuItem if its ID is not already taken."""
        if item.item_id in self.items:
            raise ValueError(f"Item ID {item.item_id} already exists.")
        self.items[item.item_id] = item

    def get_item(self, item_id):
        """Find a dish by its ID (case-insensitive)."""
        key = item_id.strip().upper()
        if key not in self.items:
            raise RestaurantError(f"No menu item with ID '{key}'.")
        return self.items[key]

    def remove_item(self, item_id):
        """Delete a dish from the menu."""
        item = self.get_item(item_id)
        del self.items[item.item_id]

    def categories(self):
        """Return unique categories in the order they appear."""
        cats = []
        for item in self.items.values():
            if item.category not in cats:
                cats.append(item.category)
        return cats

    def items_in_category(self, category):
        """Return all items belonging to a category."""
        return [i for i in self.items.values() if i.category == category]

    def search(self, keyword):
        """Return all dishes matching the search keyword."""
        return [i for i in self.items.values() if i.matches(keyword)]

    def next_item_id(self):
        """Find the next unused menu ID like M17."""
        num = len(self.items) + 1
        while f"M{num:02d}" in self.items:
            num += 1
        return f"M{num:02d}"

    def __str__(self):
        if not self.items:
            return "Menu is empty."
        output = []
        for cat in self.categories():
            output.append(f"\n-- {cat} --")
            for item in self.items_in_category(cat):
                output.append(str(item))
        return "\n".join(output)
