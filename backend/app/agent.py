
import os
import re
import json

from mcp import ClientSession
from mcp.client.streamable_http import (
    streamable_http_client,
    httpx2
)

from app.services.recommendation_service import recommend_dishes


def parse_mcp_result(result):
    if getattr(result, "isError", False):
        raise RuntimeError("MCP tool returned an error.")

    structured = getattr(result, "structuredContent", None)

    if structured is not None:
        return structured

    for item in getattr(result, "content", []):
        if hasattr(item, "text"):
            try:
                return json.loads(item.text)
            except (json.JSONDecodeError, TypeError):
                return item.text

    return None


async def call_mcp_tool(tool_name, arguments, authorization):
    if not authorization:
        raise RuntimeError("Authentication token is missing.")

    mcp_url = os.getenv(
        "TWIGGY_MCP_URL",
        "http://127.0.0.1:8001/mcp"
    )

    headers = {
        "Authorization": authorization,
        "Accept": "application/json, text/event-stream"
    }

    async with httpx2.AsyncClient(
        headers=headers,
        timeout=30.0
    ) as http_client:

        async with streamable_http_client(
                mcp_url,
               http_client=http_client
           ) as (read_stream, write_stream):

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                result = await session.call_tool(
                    tool_name,
                    arguments=arguments
                )

                return parse_mcp_result(result)


async def process_request(
    message,
    profile=None,
    conversation=None,
    authorization=None
):
    profile = profile or {}
    conversation = conversation if conversation is not None else {}

    message = message.strip().lower()

    if not conversation:
        conversation.update({
            "city": profile.get("city"),
            "diet": profile.get("diet"),
            "allergens": list(profile.get("allergens") or []),
            "budget": profile.get("budget", 500),
            "min_spice": None
        })

    city = conversation.get("city", profile.get("city"))
    diet = conversation.get("diet", profile.get("diet"))
    allergens = list(conversation.get("allergens") or profile.get("allergens") or [])
    budget = conversation.get("budget", profile.get("budget", 500))
    min_spice = conversation.get("min_spice")

    # Detect diet
    if any(word in message for word in [
        "non-vegetarian", "non vegetarian", "nonveg", "non veg"
    ]):
        diet = "nonveg"
    elif "jain" in message:
        diet = "jain"
    elif any(word in message for word in [
        "vegetarian", "veg food", "veg meal"
    ]):
        diet = "veg"

    # Detect budget
    budget_match = re.search(
        r"(?:under|below|within|less than|max(?:imum)?)\s*"
        r"(?:₹|rs\.?)?\s*(\d+)",
        message,
        re.IGNORECASE
    )

    if budget_match:
        budget = int(budget_match.group(1))

    # Detect spice
    if "spicy" in message:
        min_spice = 3
    elif "mild" in message or "less spicy" in message:
        min_spice = 0

    # Detect allergens
    allergen_aliases = {
        "milk": "dairy",
        "dairy": "dairy",
        "peanuts": "peanut",
        "peanut": "peanut",
        "soy": "soy",
        "soya": "soy",
        "gluten": "gluten",
        "shellfish": "shellfish",
        "egg": "egg",
        "eggs": "egg"
    }

    for keyword, allergen in allergen_aliases.items():
        if re.search(r"\b" + re.escape(keyword) + r"\b", message):
            if allergen not in allergens:
                allergens.append(allergen)

    # Save conversation preferences
    conversation.update({
        "city": city,
        "diet": diet,
        "allergens": allergens,
        "budget": budget,
        "min_spice": min_spice
    })

    # Connect to MCP
    restaurants = []
    mcp_error = None

    try:
        mcp_result = await call_mcp_tool(
            tool_name="search_restaurants",
            arguments={
                "city": city or "",
                "query": ""
            },
            authorization=authorization
        )

        if isinstance(mcp_result, list):
            restaurants = mcp_result

        elif isinstance(mcp_result, dict):
            restaurants = mcp_result.get(
                "restaurants",
                mcp_result.get("results", [])
            )

    except Exception as error:
        mcp_error = str(error)

    # Conversational order confirmation flow
    pending = conversation.get("pending_order_confirmation")
    reply = message.strip().lower()

    yes_replies = {"yes", "y", "yeah", "yep", "sure", "okay", "ok", "proceed"}
    no_replies = {"no", "n", "nope", "cancel", "don't", "do not"}

    if pending and reply in no_replies:
        stage = pending.get("stage", "await_preview")
        conversation.pop("pending_order_confirmation", None)

        return {
            "success": True,
            "message": (
                "Order cancelled. No order was placed."
                if stage == "await_preview"
                else "Order placement cancelled. No order was placed. Your cart may still contain the items."
            ),
            "recommendations": [],
            "restaurants": restaurants[:10],
            "preferences": conversation.copy(),
            "mcp_connected": mcp_error is None,
            "mcp_error": mcp_error
        }

    if pending and reply in yes_replies:
        try:
            # Second confirmation: place the order
            if pending.get("stage") == "await_final_confirmation":
                confirmation_id = pending.get("confirmation_id")

                order_result = await call_mcp_tool(
                    "place_order",
                    {"confirmation_id": confirmation_id},
                    authorization
                )

                if isinstance(order_result, dict) and order_result.get("success") is False:
                    raise Exception(order_result.get("message", "Order placement failed."))

                conversation.pop("pending_order_confirmation", None)

                return {
                    "success": True,
                    "message": f"Your order has been placed successfully. Details: {order_result}",
                    "recommendations": [],
                    "restaurants": restaurants[:10],
                    "preferences": conversation.copy(),
                    "mcp_connected": True,
                    "mcp_error": None
                }

            # First confirmation: find dish in restaurant menus
            dish_name = pending["dish"].lower()
            quantity = int(pending.get("quantity", 1))
            matched_dish = None
            matched_restaurant = None

            for restaurant in restaurants:
                menu_result = await call_mcp_tool(
                    "get_menu",
                    {"restaurant_id": restaurant["id"]},
                    authorization
                )

                if isinstance(menu_result, list):
                    menu = menu_result
                elif isinstance(menu_result, dict):
                    menu = menu_result.get(
                        "dishes",
                        menu_result.get("menu", menu_result.get("results", []))
                    )
                else:
                    menu = []

                for dish in menu:
                    name = str(dish.get("name", "")).lower().strip()

                    if name == dish_name or dish_name in name:
                        matched_dish = dish
                        matched_restaurant = restaurant
                        break

                if matched_dish:
                    break

            if not matched_dish:
                return {
                    "success": False,
                    "message": f"Sorry, {dish_name} was not found in the available restaurant menus. Please try another dish.",
                    "recommendations": [],
                    "restaurants": restaurants[:10],
                    "preferences": conversation.copy(),
                    "mcp_connected": True,
                    "mcp_error": None
                }

            cart_result = await call_mcp_tool(
                "add_to_cart",
                {
                    "dish_id": matched_dish["id"],
                    "quantity": quantity
                },
                authorization
            )

            if isinstance(cart_result, dict) and cart_result.get("success") is False:
                raise Exception(cart_result.get("message", "Could not add dish to cart."))

            preview_result = await call_mcp_tool(
                "preview_order",
                {},
                authorization
            )

            if not isinstance(preview_result, dict):
                raise Exception("Invalid order preview response.")

            if preview_result.get("success") is False:
                raise Exception(preview_result.get("message", "Order preview failed."))

            confirmation_id = preview_result.get("confirmation_id")

            if not confirmation_id:
                raise Exception("Order preview did not return a confirmation ID.")

            pending["stage"] = "await_final_confirmation"
            pending["confirmation_id"] = confirmation_id

            return {
                "success": True,
                "message": (
                    f"Added {quantity} x {matched_dish.get('name')} "
                    f"from {matched_restaurant.get('name')} to your cart. "
                    f"Order total: {preview_result.get('total_amount')}. "
                    "Do you confirm placing this order?"
                ),
                "recommendations": [],
                "restaurants": restaurants[:10],
                "preferences": conversation.copy(),
                "mcp_connected": True,
                "mcp_error": None
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Order processing error: {str(error)}",
                "recommendations": [],
                "restaurants": restaurants[:10],
                "preferences": conversation.copy(),
                "mcp_connected": True,
                "mcp_error": str(error)
            }
    # Handle quantity clarification
    quantity_match = re.search(
        r"\b(?:make it|increase to|change to)\s+(\d+)\b",
        message.lower()
    )

    if re.search(r"\b(make it two|make it 2|make it three|make it 3)\b", message.lower()):
        if not conversation.get("pending_dish"):
            conversation["pending_quantity"] = 2
            return {
                "success": True,
                "message": "Which dish would you like to order two of?",
                "recommendations": [],
                "restaurants": restaurants[:10],
                "preferences": conversation.copy(),
                "mcp_connected": mcp_error is None,
                "mcp_error": mcp_error
            }

    if quantity_match:
        conversation["pending_quantity"] = int(quantity_match.group(1))
    # Ask for confirmation before ordering for multiple people
    order_match = re.search(
        r"(?:i want|i would like|i'd like|order)\s+(.+?)\s+for\s+(two|2)\b",
        message.lower()
    )

    if order_match:
        dish_name = order_match.group(1).strip()
        conversation["pending_order_confirmation"] = {
            "dish": dish_name,
            "quantity": 2
        }

        return {
            "success": True,
            "message": f"You requested {dish_name} for 2 people. Shall I proceed with the order preview?",
            "recommendations": [],
            "restaurants": restaurants[:10],
            "preferences": conversation.copy(),
            "mcp_connected": mcp_error is None,
            "mcp_error": mcp_error
        }
    # Block dishes that explicitly contain a user's listed allergen
    matched_allergens = [
        allergen for allergen in (allergens or [])
        if allergen.lower() in message.lower()
    ]

    if matched_allergens:
        safe_recommendations = recommend_dishes(
            city=city,
            diet="veg" if diet == "jain" else diet,
            allergens=allergens,
            jain_only=(diet == "jain"),
            max_price=budget,
            min_spice=min_spice
        )

        allergen_names = ", ".join(matched_allergens)

        return {
            "success": True,
            "message": (
                f"I can't recommend this dish because it mentions "
                f"{allergen_names}, which is listed in your allergy profile. "
                "Here are some safer alternatives."
            ),
            "recommendations": safe_recommendations[:5],
            "restaurants": restaurants[:10],
            "preferences": conversation.copy(),
            "mcp_connected": mcp_error is None,
            "mcp_error": mcp_error
        }
    # Handle cuisine requests with relevant allergen risks
    if (
        "soy" in [a.lower() for a in (allergens or [])]
        and any(word in message.lower() for word in ["chinese", "soy sauce", "indo-chinese"])
    ):
        safe_recommendations = recommend_dishes(
            city=city,
            diet="veg" if diet == "jain" else diet,
            allergens=allergens,
            jain_only=(diet == "jain"),
            max_price=budget,
            min_spice=min_spice
        )

        return {
            "success": True,
            "message": (
                "You have a soy allergy. Many Chinese dishes may contain "
                "soy sauce or other soy ingredients. Please verify ingredients "
                "with the restaurant. Here are alternatives filtered for soy."
            ),
            "recommendations": safe_recommendations[:5],
            "restaurants": restaurants[:10],
            "preferences": conversation.copy(),
            "mcp_connected": mcp_error is None,
            "mcp_error": mcp_error
        }
    # Generate food recommendations
    recommendations = recommend_dishes(
        city=city,
        diet="veg" if diet == "jain" else diet,
        allergens=allergens,
        jain_only=(diet == "jain"),
        max_price=budget,
        min_spice=min_spice
    )

    return {
        "success": bool(recommendations),
        "message": (
            "Here are your food recommendations."
            if recommendations
            else "No matching dishes found. Please change your preferences."
        ),
        "recommendations": recommendations[:10],
        "restaurants": restaurants[:10],
        "preferences": conversation.copy(),
        "mcp_connected": mcp_error is None,
        "mcp_error": mcp_error
    }

