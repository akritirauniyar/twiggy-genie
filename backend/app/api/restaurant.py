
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

@router.get("/search")
def search_restaurants_by_name(name: str):
    from app.services.restaurant_service import search_restaurants

    return search_restaurants(name)

@router.get("/cuisine")
def filter_restaurants_by_cuisine(cuisine: str):
    from app.services.restaurant_service import get_restaurants_by_cuisine

    return get_restaurants_by_cuisine(cuisine)

@router.get("/budget")
def filter_restaurants_by_budget(price_band: int):
    from app.services.restaurant_service import get_restaurants_by_price_band

    return get_restaurants_by_price_band(price_band)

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
