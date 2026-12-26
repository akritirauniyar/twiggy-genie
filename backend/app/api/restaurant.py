
from fastapi import APIRouter, HTTPException

from app.services.restaurant_service import (
    get_all_restaurants,
    get_restaurant_by_id,
    get_open_restaurants
)

router = APIRouter()


@router.get("/")
def list_restaurants(city: str = None):
    if city:
        return get_open_restaurants(city)

    return get_all_restaurants()


@router.get("/{restaurant_id}")
def restaurant_details(restaurant_id: str):
    restaurant = get_restaurant_by_id(restaurant_id)

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    return restaurant


@router.get("/{restaurant_id}/menu")
def restaurant_menu(restaurant_id: str):
    restaurant = get_restaurant_by_id(restaurant_id)

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    from app.services.dish_service import get_dishes_by_restaurant

    return get_dishes_by_restaurant(restaurant_id)
