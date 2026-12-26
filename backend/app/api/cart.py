
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.cart_service import Cart
from app.services.user_service import get_user

router = APIRouter()

# Separate cart for each user
user_carts = {}


def get_user_cart(user_id: str):
    user = get_user(user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found."
        )

    if user_id not in user_carts:
        user_carts[user_id] = Cart()

    return user_carts[user_id]


class AddCartRequest(BaseModel):
    user_id: str
    dish_id: str
    quantity: int = 1


class UpdateCartRequest(BaseModel):
    user_id: str
    dish_id: str
    quantity: int


@router.get("/")
def get_cart(user_id: str):
    cart = get_user_cart(user_id)
    return cart.get_cart()


@router.post("/add")
def add_to_cart(request: AddCartRequest):
    cart = get_user_cart(request.user_id)

    return cart.add_item(
        request.dish_id,
        request.quantity
    )


@router.put("/update")
def update_cart(request: UpdateCartRequest):
    cart = get_user_cart(request.user_id)

    return cart.update_quantity(
        request.dish_id,
        request.quantity
    )


@router.delete("/remove/{dish_id}")
def remove_from_cart(dish_id: str, user_id: str):
    cart = get_user_cart(user_id)
    return cart.remove_item(dish_id)


@router.delete("/clear")
def clear_cart(user_id: str):
    cart = get_user_cart(user_id)
    return cart.clear_cart()
