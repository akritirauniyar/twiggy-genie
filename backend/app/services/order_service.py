
import uuid

from app.models.order import Order
from app.services.dish_service import get_dish_by_id
from app.services.restaurant_service import get_restaurant_by_id
from app.services.user_service import get_user


# Store orders in memory
orders = {}


def create_order(user_id, restaurant_id, items, confirmed=False):

    if not get_user(user_id):
        return {
            "success": False,
            "message": "User not found."
        }

    if not confirmed:
        return {
            "success": False,
            "message": "Please confirm your order before placing it."
        }

    restaurant = get_restaurant_by_id(restaurant_id)

    if not restaurant:
        return {
            "success": False,
            "message": "Restaurant not found."
        }

    if not restaurant["is_open"]:
        return {
            "success": False,
            "message": "This restaurant is currently closed."
        }

    if not items:
        return {
            "success": False,
            "message": "Your cart is empty."
        }

    total_amount = 0
    order_items = []

    for item in items:
        dish = get_dish_by_id(item["dish_id"])

        if not dish or dish["restaurant_id"] != restaurant_id:
            return {
                "success": False,
                "message": f"Invalid dish: {item['dish_id']}"
            }

        quantity = item.get("quantity", 1)

        if (
            not isinstance(quantity, int)
            or isinstance(quantity, bool)
            or quantity <= 0
        ):
            return {
                "success": False,
                "message": "Invalid item quantity."
            }

        subtotal = dish["price"] * quantity
        total_amount += subtotal

        order_items.append({
            "dish_id": dish["id"],
            "name": dish["name"],
            "quantity": quantity,
            "price": dish["price"],
            "subtotal": subtotal
        })

    order = Order(
        order_id=str(uuid.uuid4()),
        user_id=user_id,
        restaurant_id=restaurant_id,
        items=order_items,
        total_amount=total_amount,
        status="confirmed"
    )

    order_data = order.to_dict()

    # Save order
    orders[order.order_id] = order_data

    return {
        "success": True,
        "message": "Order placed successfully.",
        "order": order_data
    }


def track_order(user_id, order_id):
    order = orders.get(order_id)

    if not order or order["user_id"] != user_id:
        return None

    return order


def cancel_order(user_id, order_id):
    order = orders.get(order_id)

    if not order or order["user_id"] != user_id:
        return {
            "success": False,
            "message": "Order not found."
        }

    if order["status"] in ["cancelled", "delivered"]:
        return {
            "success": False,
            "message": f"Order cannot be cancelled. Current status: {order['status']}."
        }

    order["status"] = "cancelled"

    return {
        "success": True,
        "message": "Order cancelled successfully.",
        "order": order
    }


def get_user_orders(user_id):
    if not get_user(user_id):
        return None

    return [
        order
        for order in orders.values()
        if order["user_id"] == user_id
    ]
