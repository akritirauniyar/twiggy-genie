
from fastapi import APIRouter, HTTPException

from app.services.dish_service import (
    get_all_dishes,
    get_dish_by_id,
    get_dishes_by_restaurant
)

router = APIRouter()


@router.get("/")
def list_dishes():
    return get_all_dishes()


@router.get("/{dish_id}")
def dish_details(dish_id: str):
    dish = get_dish_by_id(dish_id)

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    return dish


@router.get("/restaurant/{restaurant_id}")
def restaurant_dishes(restaurant_id: str):
    return get_dishes_by_restaurant(restaurant_id)
