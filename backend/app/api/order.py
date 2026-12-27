
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

from app.services.order_service import (
    create_order,
    create_order_confirmation,
    track_order,
    cancel_order,
    get_user_orders
)

from app.services.dish_service import get_dish_by_id


router = APIRouter()


class OrderItem(BaseModel):
    dish_id: str
    quantity: int = 1


class OrderRequest(BaseModel):
    user_id: str
    restaurant_id: str
    items: List[OrderItem]
    confirmation_id: str


class OrderPreviewRequest(BaseModel):
    user_id: str
    restaurant_id: str
    items: List[OrderItem]


@router.post("/preview")
def preview_order(request: OrderPreviewRequest):

    items = [
        {
            "dish_id": item.dish_id,
            "quantity": item.quantity
        }
        for item in request.items
    ]

    if not items:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty."
        )

    total_amount = 0

    for item in items:
        dish = get_dish_by_id(item["dish_id"])

        if not dish or dish["restaurant_id"] != request.restaurant_id:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid dish: {item['dish_id']}"
            )

        quantity = item["quantity"]

        if (
            not isinstance(quantity, int)
            or isinstance(quantity, bool)
            or quantity <= 0
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid item quantity."
            )

        total_amount += dish["price"] * quantity

    result = create_order_confirmation(
        user_id=request.user_id,
        restaurant_id=request.restaurant_id,
        items=items,
        total_amount=total_amount
    )

    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    return result


@router.post("/")
def place_order(request: OrderRequest):

    items = [
        {
            "dish_id": item.dish_id,
            "quantity": item.quantity
        }
        for item in request.items
    ]

    result = create_order(
        user_id=request.user_id,
        restaurant_id=request.restaurant_id,
        items=items,
        confirmation_id=request.confirmation_id
    )

    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    return result


@router.get("/user/{user_id}")
def list_user_orders(user_id: str):

    result = get_user_orders(user_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="User not found."
        )

    return {
        "success": True,
        "orders": result
    }


@router.get("/{order_id}")
def get_order(order_id: str, user_id: str):

    order = track_order(user_id, order_id)

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found."
        )

    return order


@router.post("/{order_id}/cancel")
def cancel_user_order(order_id: str, user_id: str):

    result = cancel_order(user_id, order_id)

    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    return result
