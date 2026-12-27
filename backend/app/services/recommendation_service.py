
from app.services.dish_service import get_all_dishes
from app.services.restaurant_service import get_all_restaurants


def recommend_dishes(
    city=None,
    diet=None,
    allergens=None,
    jain_only=False,
    max_price=None,
    min_spice=None
):
    dishes = get_all_dishes()
    restaurants = get_all_restaurants()

    restaurant_map = {
        restaurant["id"]: restaurant
        for restaurant in restaurants
    }

    recommendations = []
    allergens = {
        allergen.lower() for allergen in (allergens or [])
    }

    for dish in dishes:
        restaurant = restaurant_map.get(dish["restaurant_id"])

        if not restaurant or not restaurant["is_open"]:
            continue

        if city and restaurant["city"].lower() != city.lower():
            continue

        if diet == "veg" and dish["veg_type"] != "veg":
            continue

        if diet == "nonveg" and dish["veg_type"] != "nonveg":
            continue
        
        if diet == "eggetarian" and dish["veg_type"] == "nonveg":
            continue

        if jain_only and not dish["jain_friendly"]:
            continue

        dish_allergens = {
            item.lower() for item in dish["allergens"]
        }

        if allergens.intersection(dish_allergens):
            continue

        if max_price is not None and dish["price"] > max_price:
            continue

        if min_spice is not None and dish["spice_level"] < min_spice:
            continue

        recommendations.append({
            "dish": dish,
            "restaurant": restaurant
        })

    return recommendations

