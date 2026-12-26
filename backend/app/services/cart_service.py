
from app.services.dish_service import get_dish_by_id
from app.services.restaurant_service import get_restaurant_by_id


class Cart:
    def __init__(self):
        self.items = []
        self.restaurant_id = None

    def add_item(self, dish_id, quantity=1):
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            return {"success": False, "message": "Invalid quantity."}

        dish = get_dish_by_id(dish_id)

        if not dish:
            return {"success": False, "message": "Dish not found."}

        restaurant = get_restaurant_by_id(dish["restaurant_id"])

        if not restaurant or not restaurant["is_open"]:
            return {"success": False, "message": "Restaurant is closed or unavailable."}

        if self.restaurant_id and self.restaurant_id != dish["restaurant_id"]:
            return {
                "success": False,
                "message": "Cart can contain items from only one restaurant."
            }

        self.restaurant_id = dish["restaurant_id"]

        for item in self.items:
            if item["dish_id"] == dish_id:
                item["quantity"] += quantity
                return {"success": True, "message": "Quantity updated.", "cart": self.get_cart()}

        self.items.append({
            "dish_id": dish_id,
            "name": dish["name"],
            "price": dish["price"],
            "quantity": quantity
        })

        return {"success": True, "message": "Item added.", "cart": self.get_cart()}

    def remove_item(self, dish_id):
        self.items = [item for item in self.items if item["dish_id"] != dish_id]

        if not self.items:
            self.restaurant_id = None

        return {"success": True, "message": "Cart updated.", "cart": self.get_cart()}

    def update_quantity(self, dish_id, quantity):
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            return {"success": False, "message": "Invalid quantity."}

        for item in self.items:
            if item["dish_id"] == dish_id:
                item["quantity"] = quantity
                return {"success": True, "message": "Quantity updated.", "cart": self.get_cart()}

        return {"success": False, "message": "Item not found in cart."}

    def get_cart(self):
        total = sum(item["price"] * item["quantity"] for item in self.items)

        return {
            "restaurant_id": self.restaurant_id,
            "items": self.items,
            "total_amount": total
        }

    def clear_cart(self):
        self.items = []
        self.restaurant_id = None
        return {"success": True, "message": "Cart cleared."}
