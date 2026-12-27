
import json
import os

from app.core.config import DATA_DIR


def load_restaurants():
    file_path = os.path.join(DATA_DIR, "restaurants.json")

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def get_all_restaurants():
    return load_restaurants()


def get_restaurant_by_id(restaurant_id):
    restaurants = load_restaurants()

    for restaurant in restaurants:
        if restaurant["id"] == restaurant_id:
            return restaurant

    return None


def get_open_restaurants(city=None):
    restaurants = load_restaurants()

    return [
        restaurant
        for restaurant in restaurants
        if restaurant["is_open"] is True
        and (city is None or restaurant["city"].lower() == city.lower())
    ]

def search_restaurants(name):
    restaurants = load_restaurants()

    if not name or not name.strip():
        return []

    search_term = name.strip().lower()

    return [
        restaurant
        for restaurant in restaurants
        if search_term in restaurant["name"].lower()
    ]

def get_restaurants_by_cuisine(cuisine):
    restaurants = load_restaurants()

    if not cuisine or not cuisine.strip():
        return []

    search_term = cuisine.strip().lower()

    return [
        restaurant
        for restaurant in restaurants
        if search_term in restaurant["cuisine"].lower()
        and restaurant["is_open"] is True
    ]

def get_restaurants_by_price_band(price_band):
    restaurants = load_restaurants()

    if price_band not in [1, 2, 3]:
        return []

    return [
        restaurant
        for restaurant in restaurants
        if restaurant["price_band"] <= price_band
        and restaurant["is_open"] is True
    ]
