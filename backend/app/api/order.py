from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

from app.services.order_service import (
    create_order,
    track_order,
    cancel_order,
    get_user_orders
)

router = APIRouter()


class OrderItem(BaseModel):
    dish_id: str
    quantity: int = 1


class OrderRequest(BaseModel):
    user_id: str
    restaurant_id: str
    items: List[OrderItem]
    confirmed: bool = False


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
        confirmed=request.confirmed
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