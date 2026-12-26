
import json
import os

from app.core.config import DATA_DIR


def load_dishes():
    file_path = os.path.join(DATA_DIR, "dishes.json")

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def get_all_dishes():
    return load_dishes()


def get_dish_by_id(dish_id):
    dishes = load_dishes()

    for dish in dishes:
        if dish["id"] == dish_id:
            return dish

    return None


def get_dishes_by_restaurant(restaurant_id):
    dishes = load_dishes()

    return [
        dish
        for dish in dishes
        if dish["restaurant_id"] == restaurant_id
    ]
