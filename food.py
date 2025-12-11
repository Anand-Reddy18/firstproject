# ----------------- FOOD ITEM CLASS -----------------
class FoodItem:
    def __init__(self, item_id, name, price):
        self.item_id = item_id
        self.name = name
        self.price = price

    def __str__(self):
        return f"{self.item_id}. {self.name} - ₹{self.price}"


# ----------------- MENU CLASS -----------------
class Menu:
    def __init__(self):
        self.items = []

    def add_item(self, food_item):
        self.items.append(food_item)

    def show_menu(self):
        print("\n------ MENU ------")
        for item in self.items:
            print(item)
        print("------------------")


# ----------------- ORDER CLASS -----------------
class Order:
    def __init__(self):
        self.order_items = []  # list of tuples (FoodItem, quantity)

    def add_to_order(self, food_item, quantity):
        self.order_items.append((food_item, quantity))

    def remove_quantity(self, index, qty_to_remove):
        item, qty = self.order_items[index]
        if qty_to_remove >= qty:
            self.order_items.pop(index)
            print(f"Removed all of {item.name}.")
        else:
            self.order_items[index] = (item, qty - qty_to_remove)
            print(f"Removed {qty_to_remove} quantity of {item.name}.")

    def show_current_order(self):
        print("\n------ CURRENT ORDER ------")
        if not self.order_items:
            print("No items added yet.")
        else:
            for i, (item, qty) in enumerate(self.order_items):
                print(f"{i+1}. {item.name} x {qty} = ₹{item.price * qty}")
        print("---------------------------")

    def calculate_total(self):
        return sum(item.price * qty for item, qty in self.order_items)

    def show_bill(self):
        print("\n------ BILL ------")
        for item, qty in self.order_items:
            print(f"{item.name} x {qty} = ₹{item.price * qty}")
        print("------------------")
        print(f"Total Amount: ₹{self.calculate_total()}")
        print("------------------")


# ----------------- FOOD ORDERING SYSTEM CLASS -----------------
class FoodOrderingSystem:
    def __init__(self):
        self.menu = Menu()
        self.order = Order()

    def setup_menu(self):
        self.menu.add_item(FoodItem(1, "Pizza", 250))
        self.menu.add_item(FoodItem(2, "Burger", 120))
        self.menu.add_item(FoodItem(3, "Pasta", 180))
        self.menu.add_item(FoodItem(4, "French Fries", 90))
        self.menu.add_item(FoodItem(5, "Cold Coffee", 110))

    def start(self):
        print("Welcome to Food Ordering System!")
        self.setup_menu()

        while True:
            self.menu.show_menu()
            print("Type 'done' to finish your order or 'remove' to remove an item/quantity.")

            choice = input("Enter item ID to order: ").lower()

            # -------- FINISH ORDER --------
            if choice == 'done':
                confirm = input("Are you sure you want to finish? (yes/no): ").lower()
                if confirm == "yes":
                    break
                continue

            # -------- REMOVE ITEM/QUANTITY --------
            if choice == 'remove':
                self.order.show_current_order()
                if not self.order.order_items:
                    continue
                try:
                    index = int(input("Select item number to remove: ")) - 1
                    if not (0 <= index < len(self.order.order_items)):
                        print("Invalid selection!")
                        continue
                    item, qty = self.order.order_items[index]
                    print(f"Selected: {item.name} (Quantity: {qty})")
                    qty_to_remove = int(input(f"Enter quantity to remove (1 to {qty}): "))
                    if qty_to_remove < 1 or qty_to_remove > qty:
                        print("Invalid quantity!")
                        continue
                    self.order.remove_quantity(index, qty_to_remove)
                    self.order.show_current_order()
                except ValueError:
                    print("Invalid input!")
                continue

            # -------- ADD ITEM --------
            try:
                choice = int(choice)
                selected_items = [item for item in self.menu.items if item.item_id == choice]
                if not selected_items:
                    print("Invalid item ID! Try again.")
                    continue
                quantity = int(input("Enter quantity: "))
                self.order.add_to_order(selected_items[0], quantity)
                print("Item added to your order!")
                self.order.show_current_order()
            except ValueError:
                print("Invalid input! Enter valid numbers.")

        # -------- SHOW FINAL BILL --------
        self.order.show_bill()


# ----------------- RUN PROGRAM -----------------
if __name__ == "__main__":
    system = FoodOrderingSystem()
    system.start()
