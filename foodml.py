"""
Food Delivery Console Application (Environment-Safe Version)

Features:
- User registration & login (JSON storage)
- Menu browsing
- Add/remove items to/from cart
- Checkout with confirmation ("done")
- Feedback collection
- Orders history

This version uses safe_input() to avoid OSError: [Errno 29] I/O errors
in environments that block interactive input.
"""

import json
import os
import uuid
from datetime import datetime

# ---------------- Safe Input Wrapper ----------------
def safe_input(prompt=""):
    """Prevents OSError: [Errno 29] in restricted environments."""
    try:
        return input(prompt)
    except OSError:
        print("Input not supported in this environment. Returning blank.")
        return ""

# ---------------- File Setup ----------------
DATA_DIR = "./data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
ORDERS_FILE = os.path.join(DATA_DIR, "orders.json")
FEEDBACK_FILE = os.path.join(DATA_DIR, "feedback.json")

os.makedirs(DATA_DIR, exist_ok=True)


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ---------------- Domain Classes ----------------
class User:
    def __init__(self, username, password, full_name=""):
        self.username = username
        self.password = password  # plain-text for demo only
        self.full_name = full_name
        self.id = str(uuid.uuid4())

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "password": self.password,
            "full_name": self.full_name,
        }

    @staticmethod
    def from_dict(d):
        u = User(d["username"], d["password"], d.get("full_name", ""))
        u.id = d.get("id", str(uuid.uuid4()))
        return u


class MenuItem:
    def __init__(self, code, name, price, description=""):
        self.code = code
        self.name = name
        self.price = float(price)
        self.description = description


class Menu:
    def __init__(self, items=None):
        self.items = items or []
        self.index = {i.code: i for i in self.items}

    def get(self, code):
        return self.index.get(code)

    @staticmethod
    def sample_menu():
        return Menu([
            MenuItem("M1", "Margherita Pizza", 699, "Cheese & tomato"),
            MenuItem("M2", "Veg Burger", 449, "Veg patty, lettuce"),
            MenuItem("M3", "Chicken Biryani", 899, "Aromatic & spicy"),
            MenuItem("M4", "Caesar Salad", 550, "Fresh salad"),
            MenuItem("M5", "French Fries", 299, "Crispy fries"),
            MenuItem("M6", "Cold Coffee", 250, "Iced coffee"),
        ])


class Order:
    def __init__(self, user_id, items=None):
        self.id = str(uuid.uuid4())
        self.user_id = user_id
        self.items = items or {}
        self.status = "placed"
        self.created_at = datetime.utcnow().isoformat()

    def add_item(self, code, qty):
        self.items[code] = self.items.get(code, 0) + qty
        if self.items[code] <= 0:
            del self.items[code]

    def remove_item(self, code, qty):
        if code in self.items:
            self.items[code] -= qty
            if self.items[code] <= 0:
                del self.items[code]

    def total_cost(self, menu):
        return sum(menu.get(c).price * q for c, q in self.items.items())


# ---------------- Main Application ----------------
class FoodDeliveryApp:
    def __init__(self):
        self.users = [User.from_dict(u) for u in load_json(USERS_FILE, [])]
        self.orders = [Order(o["user_id"], o["items"]) for o in load_json(ORDERS_FILE, [])]
        self.feedback = load_json(FEEDBACK_FILE, [])
        self.menu = Menu.sample_menu()

        self.current_user = None
        self.current_order = None

    # ---------- User Handling ----------
    def register(self):
        print("\n--- Register ---")
        username = safe_input("Choose username: ").strip()

        if any(u.username == username for u in self.users):
            print("Username already exists.")
            return

        full_name = safe_input("Full name: ").strip()
        password = safe_input("Password: ")

        user = User(username, password, full_name)
        self.users.append(user)
        save_json(USERS_FILE, [u.to_dict() for u in self.users])

        print("Registration successful! You can now log in.")

    def login(self):
        print("\n--- Login ---")
        username = safe_input("Username: ")
        password = safe_input("Password: ")

        for u in self.users:
            if u.username == username and u.password == password:
                self.current_user = u
                self.current_order = Order(u.id)
                print(f"Welcome, {u.full_name or u.username}!")
                return

        print("Invalid login.")

    def logout(self):
        print("Logged out.")
        self.current_user = None
        self.current_order = None

    # ---------- Cart & Menu ----------
    def show_menu(self):
        print("\n--- MENU ---")
        for item in self.menu.items:
            print(f"{item.code}: {item.name} - ₹{item.price:.2f}")
        print("-------------")

    def add_to_cart(self):
        code = safe_input("Item code: ").strip()
        item = self.menu.get(code)

        if not item:
            print("Invalid item code.")
            return

        qty = safe_input("Quantity: ")
        if not qty.isdigit():
            print("Invalid quantity.")
            return

        self.current_order.add_item(code, int(qty))
        print("Item added.")

    def remove_from_cart(self):
        code = safe_input("Item code to remove: ").strip()

        if code not in self.current_order.items:
            print("Item not in cart.")
            return

        qty = safe_input("Quantity to remove: ")
        if not qty.isdigit():
            print("Invalid.")
            return

        self.current_order.remove_item(code, int(qty))
        print("Updated cart:")
        self.view_cart()

    def view_cart(self):
        print("\n--- CART ---")
        if not self.current_order.items:
            print("(Empty)")
            return

        for code, qty in self.current_order.items.items():
            item = self.menu.get(code)
            print(f"{item.name} x {qty} = ₹{item.price * qty:.2f}")

        print(f"Total = ₹{self.current_order.total_cost(self.menu):.2f}")
        print("------------------")

    # ---------- Checkout ----------
    def checkout(self):
        self.view_cart()
        confirm = safe_input("Type 'done' to confirm: ").lower()

        if confirm != "done":
            print("Cancelled.")
            return

        total = self.current_order.total_cost(self.menu)
        print(f"Total to pay: ₹{total:.2f}")

        method = safe_input("Payment method (cash/card): ").lower()
        print("Payment successful!")

        self.orders.append(self.current_order)
        save_json(ORDERS_FILE, [o.__dict__ for o in self.orders])

        print(f"Order {self.current_order.id} placed!")
        self.current_order = Order(self.current_user.id)

    # ---------- Feedback ----------
    def give_feedback(self):
        rating = safe_input("Rating (1-5): ")

        if not rating.isdigit() or not (1 <= int(rating) <= 5):
            print("Invalid rating.")
            return

        comment = safe_input("Comments: ")

        self.feedback.append({
            "user_id": self.current_user.id,
            "rating": int(rating),
            "comment": comment
        })

        save_json(FEEDBACK_FILE, self.feedback)
        print("Thanks for your feedback!")

    # ---------- Run App ----------
    def run(self):
        print("Welcome to Food Delivery System!")

        while True:
            if not self.current_user:
                print("\nOptions: register | login | menu | exit")
                c = safe_input("> ").lower()

                if c == "register": self.register()
                elif c == "login": self.login()
                elif c == "menu": self.show_menu()
                elif c == "exit": break
                else: print("Invalid option.")

            else:
                print(f"\nLogged in as: {self.current_user.username}")
                print("Options: menu | add | remove | view | checkout | feedback | logout | exit")
                c = safe_input("> ").lower()

                if c == "menu": self.show_menu()
                elif c == "add": self.add_to_cart()
                elif c == "remove": self.remove_from_cart()
                elif c == "view": self.view_cart()
                elif c == "checkout": self.checkout()
                elif c == "feedback": self.give_feedback()
                elif c == "logout": self.logout()
                elif c == "exit": break
                else: print("Invalid option.")


# ---------------- Run App ----------------
if __name__ == "__main__":
    FoodDeliveryApp().run()
