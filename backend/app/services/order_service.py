import uuid
import time
import copy

from app.models.order import Order
from app.services.dish_service import get_dish_by_id
from app.services.restaurant_service import get_restaurant_by_id
from app.services.user_service import get_user


# Store orders in memory
orders = {}

# Store temporary order confirmations
order_confirmations = {}

# Order lifecycle configuration
ORDER_STATUSES = [
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED"
]

STATUS_INTERVAL = 60


def update_order_status(order):
    """Automatically progress an order through its lifecycle."""

    if order["status"] in ["CANCELLED", "DELIVERED"]:
        return order

    now = time.time()
    last_update = order.get("status_updated_at", now)

    elapsed_steps = int((now - last_update) // STATUS_INTERVAL)

    if elapsed_steps <= 0:
        return order

    current_index = ORDER_STATUSES.index(order["status"])

    new_index = min(
        current_index + elapsed_steps,
        len(ORDER_STATUSES) - 1
    )

    order["status"] = ORDER_STATUSES[new_index]

    order["status_updated_at"] = (
        last_update
        + (new_index - current_index) * STATUS_INTERVAL
    )

    if order["status"] == "DELIVERED":
        order["delivered_at"] = now

    return order


def create_order_confirmation(user_id, restaurant_id, items, total_amount):

    if not get_user(user_id):
        return {
            "success": False,
            "message": "User not found."
        }

    if not items:
        return {
            "success": False,
            "message": "Your cart is empty."
        }

    confirmation_id = str(uuid.uuid4())

    order_confirmations[confirmation_id] = {
        "user_id": user_id,
        "restaurant_id": restaurant_id,
        "items": copy.deepcopy(items),
        "total_amount": total_amount,
        "expires_at": time.time() + 300
    }

    return {
        "success": True,
        "confirmation_id": confirmation_id,
        "expires_in": 300,
        "total_amount": total_amount,
        "message": "Order preview ready. Please confirm within 5 minutes."
    }


def get_valid_order_confirmation(user_id, confirmation_id):

    if not confirmation_id:
        return None

    confirmation = order_confirmations.get(confirmation_id)

    if not confirmation:
        return None

    if confirmation["user_id"] != user_id:
        return None

    if confirmation["expires_at"] <= time.time():
        order_confirmations.pop(confirmation_id, None)
        return None

    return confirmation


def create_order(user_id, restaurant_id, items, confirmation_id=None):

    if not get_user(user_id):
        return {
            "success": False,
            "message": "User not found."
        }

    confirmation = get_valid_order_confirmation(
        user_id,
        confirmation_id
    )

    if not confirmation:
        return {
            "success": False,
            "message": "Invalid, expired, or unauthorized confirmation ID."
        }

    if (
        confirmation["restaurant_id"] != restaurant_id
        or confirmation["items"] != items
    ):
        return {
            "success": False,
            "message": "Order details do not match the confirmed preview."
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

    if total_amount != confirmation["total_amount"]:
        return {
            "success": False,
            "message": "Order total does not match the confirmed preview."
        }

    now = time.time()

    order = Order(
        order_id=str(uuid.uuid4()),
        user_id=user_id,
        restaurant_id=restaurant_id,
        items=order_items,
        total_amount=total_amount,
        status="PLACED"
    )

    order_data = order.to_dict()

    # Calculate delivery ETA
    preparation_time = max(
        [
            get_dish_by_id(item["dish_id"])["prep_minutes"]
            for item in items
        ],
        default=0
    )

    delivery_buffer = 20

    order_data["preparation_time_minutes"] = preparation_time
    order_data["delivery_buffer_minutes"] = delivery_buffer
    order_data["estimated_delivery_minutes"] = (
        preparation_time + delivery_buffer
    )

    order_data["status"] = "PLACED"
    order_data["status_updated_at"] = now
    order_data["created_at"] = now

    orders[order.order_id] = order_data

    # Consume confirmation ID after successful order
    order_confirmations.pop(confirmation_id, None)

    return {
        "success": True,
        "message": "Order placed successfully.",
        "order": order_data
    }


def track_order(user_id, order_id):

    order = orders.get(order_id)

    if not order or order["user_id"] != user_id:
        return None

    return update_order_status(order)


def cancel_order(user_id, order_id):

    order = orders.get(order_id)

    if not order or order["user_id"] != user_id:
        return {
            "success": False,
            "message": "Order not found."
        }

    update_order_status(order)

    if order["status"] in ["CANCELLED", "DELIVERED"]:
        return {
            "success": False,
            "message": (
                f"Order cannot be cancelled. "
                f"Current status: {order['status']}."
            )
        }

    order["status"] = "CANCELLED"
    order["cancelled_at"] = time.time()

    return {
        "success": True,
        "message": "Order cancelled successfully.",
        "order": order
    }


def get_user_orders(user_id):

    if not get_user(user_id):
        return None

    user_orders = []

    for order in orders.values():

        if order["user_id"] == user_id:
            update_order_status(order)
            user_orders.append(order)

    return user_orders