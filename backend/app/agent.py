
from app.services.recommendation_service import recommend_dishes


def process_request(
    message,
    profile=None
):
    profile = profile or {}
    message = message.lower()

    city = profile.get("city")
    diet = profile.get("diet")
    allergens = profile.get("allergens", [])
    budget = profile.get("budget")

    # Detect basic food preferences
    if any(word in message for word in ["non-vegetarian", "non vegetarian", "nonveg", "non veg"]):
        diet = "nonveg"

    elif "jain" in message:
        diet = "jain"

    elif "vegetarian" in message or "veg" in message:
        diet = "veg"

    # Detect budget
    import re

    budget_match = re.search(r"(?:under|below|within)\s*₹?\s*(\d+)", message)

    if budget_match:
        budget = int(budget_match.group(1))

    # Detect spice preference
    min_spice = None

    if "spicy" in message:
        min_spice = 3

    # Detect allergens
    known_allergens = [
        "peanut",
        "milk",
        "soy",
        "gluten",
        "shellfish",
        "egg"
    ]

    for allergen in known_allergens:
        if allergen in message and allergen not in allergens:
            allergens.append(allergen)

    # Recommend dishes
    recommendations = recommend_dishes(
        city=city,
        diet="veg" if diet == "jain" else diet,
        allergens=allergens,
        jain_only=(diet == "jain"),
        max_price=budget,
        min_spice=min_spice
    )

    if not recommendations:
        return {
            "success": False,
            "message": "No matching dishes found. Please change your preferences."
        }

    return {
        "success": True,
        "message": "Here are your food recommendations.",
        "recommendations": recommendations[:10]
    }
