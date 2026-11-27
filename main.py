# SMART PHARMACY MANAGEMENT SYSTEM
# OOP Classes

from datetime import date


def is_medicine_expired(medicine):
    """Treat a medicine as expired on or before its expiry date."""
    if not medicine.expiry_date:
        return False
    try:
        return date.fromisoformat(str(medicine.expiry_date)) <= date.today()
    except ValueError:
        return False


class Medicine:
    def __init__(self, medicine_id, name, price, quantity, expiry_date=None):
        self.medicine_id = medicine_id
        self.name = name
        self.price = price
        self.quantity = quantity
        self.expiry_date = expiry_date

    def display_info(self):
        return {
            "ID": self.medicine_id,
            "Name": self.name,
            "Price": self.price,
            "Quantity": self.quantity,
            "Expiry Date": self.expiry_date or "Not set"
        }


class Inventory:
    def __init__(self):
        self.medicines = []

    def add_medicine(self, medicine):
        for item in self.medicines:
            if item.medicine_id == medicine.medicine_id:
                return False, "Medicine ID already exists!"
        self.medicines.append(medicine)
        return True, "Medicine added successfully!"

    def display_medicines(self):
        return [medicine.display_info() for medicine in self.medicines]

    def search_medicine(self, medicine_id):
        for medicine in self.medicines:
            if medicine.medicine_id == medicine_id:
                return medicine
        return None

    def update_stock(self, medicine_id, quantity):
        medicine = self.search_medicine(medicine_id)
        if medicine is None:
            return False, "Medicine not found!"
        if quantity < 0:
            return False, "Quantity cannot be negative!"
        medicine.quantity = quantity
        return True, "Stock updated successfully!"

    def delete_medicine(self, medicine_id):
        medicine = self.search_medicine(medicine_id)
        if medicine is None:
            return False, "Medicine not found!"
        self.medicines.remove(medicine)
        return True, "Medicine deleted successfully!"

    def low_stock_alert(self):
        return [m for m in self.medicines if m.quantity <= 10]

    def expired_medicines(self):
        return [m for m in self.medicines if is_medicine_expired(m)]

    def expiring_soon(self, days=30):
        today = date.today()
        result = []
        for medicine in self.medicines:
            if not medicine.expiry_date:
                continue
            try:
                expiry = date.fromisoformat(str(medicine.expiry_date))
            except ValueError:
                continue
            days_left = (expiry - today).days
            if 0 < days_left <= days:
                result.append(medicine)
        return result


class Customer:
    def __init__(self, customer_id, name, phone):
        self.customer_id = customer_id
        self.name = name
        self.phone = phone


class Cart:
    def __init__(self):
        self.items = []

    def add_to_cart(self, medicine, quantity):
        if quantity <= 0:
            return False, "Enter a valid quantity!"
        if is_medicine_expired(medicine):
            return False, "This medicine is expired and cannot be sold!"

        for item in self.items:
            if item["medicine"] == medicine:
                new_quantity = item["quantity"] + quantity
                if new_quantity > medicine.quantity:
                    return False, "Insufficient stock!"
                item["quantity"] = new_quantity
                return True, "Cart updated successfully!"

        if quantity > medicine.quantity:
            return False, "Insufficient stock!"

        self.items.append({"medicine": medicine, "quantity": quantity})
        return True, "Medicine added to cart!"

    def remove_from_cart(self, medicine_id):
        for item in self.items:
            if item["medicine"].medicine_id == medicine_id:
                self.items.remove(item)
                return True, "Medicine removed from cart!"
        return False, "Medicine not found in cart!"

    def calculate_total(self):
        return sum(item["medicine"].price * item["quantity"] for item in self.items)

    def clear_cart(self):
        self.items.clear()


class Bill:
    def __init__(self):
        self.sales = []

    def generate_bill(self, customer, cart):
        if not cart.items:
            return None

        for item in cart.items:
            medicine = item["medicine"]
            if item["quantity"] > medicine.quantity or is_medicine_expired(medicine):
                return None

        total = cart.calculate_total()
        bill_data = {
            "customer": customer.name,
            "phone": customer.phone,
            "items": [
                {
                    "name": item["medicine"].name,
                    "quantity": item["quantity"],
                    "subtotal": item["medicine"].price * item["quantity"]
                }
                for item in cart.items
            ],
            "total": total
        }

        for item in cart.items:
            item["medicine"].quantity -= item["quantity"]

        self.sales.append(bill_data)
        cart.clear_cart()
        return bill_data

    def show_sales_history(self):
        return self.sales


class Pharmacy:
    def __init__(self):
        self.inventory = Inventory()
        self.cart = Cart()
        self.bill = Bill()

    def get_dashboard_stats(self):
        total_medicines = len(self.inventory.medicines)
        total_stock = sum(m.quantity for m in self.inventory.medicines)
        stock_value = sum(m.price * m.quantity for m in self.inventory.medicines)
        total_sales = sum(sale["total"] for sale in self.bill.sales)

        return {
            "total_medicines": total_medicines,
            "total_stock": total_stock,
            "stock_value": stock_value,
            "total_sales": total_sales
        }
