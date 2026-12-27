
import os
import time
import json
import hmac
import hashlib
import base64

import httpx
from fastmcp import FastMCP
from fastmcp.server.auth import AccessToken
from fastmcp.server.auth.providers.jwt import JWTVerifier
from fastmcp.server.dependencies import get_access_token


API = os.getenv(
    "TWIGGY_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

SECRET_KEY = os.getenv(
    "TWIGGY_SECRET_KEY",
    "twiggy-genie-development-secret-change-before-submission"
)


class TwiggyJWTVerifier(JWTVerifier):

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            parts = token.split(".")

            if len(parts) != 3:
                return None

            header_part, payload_part, signature_part = parts
            message = f"{header_part}.{payload_part}"

            expected_signature = hmac.new(
                SECRET_KEY.encode(),
                message.encode(),
                hashlib.sha256
            ).digest()

            padding = "=" * (-len(signature_part) % 4)

            supplied_signature = base64.urlsafe_b64decode(
                signature_part + padding
            )

            if not hmac.compare_digest(
                expected_signature,
                supplied_signature
            ):
                return None

            payload_padding = "=" * (-len(payload_part) % 4)

            payload = json.loads(
                base64.urlsafe_b64decode(
                    payload_part + payload_padding
                )
            )

            if payload.get("exp", 0) <= time.time():
                return None

            if not payload.get("sub"):
                return None

            return AccessToken(
                token=token,
                client_id=payload["sub"],
                scopes=[],
                expires_at=int(payload["exp"])
            )

        except Exception:
            return None


auth = TwiggyJWTVerifier(
    public_key=SECRET_KEY,
    algorithm="HS256"
)

mcp = FastMCP("Twiggy Genie", auth=auth)


def get_authenticated_user_id():
    token = get_access_token()

    if token is None:
        raise ValueError("Authentication required.")

    return token.client_id


def api_request(method, endpoint, **kwargs):
    try:
        response = httpx.request(
            method,
            f"{API}{endpoint}",
            timeout=20,
            **kwargs
        )

        response.raise_for_status()
        return response.json()

    except httpx.HTTPStatusError as e:
        return {
            "success": False,
            "message": f"API error: {e.response.status_code}",
            "details": e.response.text
        }

    except httpx.RequestError as e:
        return {
            "success": False,
            "message": f"Backend connection failed: {str(e)}"
        }


@mcp.tool()
def search_restaurants(city: str = "", query: str = ""):
    """Search restaurants by city, name, cuisine or description."""

    restaurants = api_request("GET", "/api/restaurants/")

    if isinstance(restaurants, dict):
        return restaurants

    results = []

    for restaurant in restaurants:
        if city and city.lower() not in (
            restaurant.get("city") or ""
        ).lower():
            continue

        if query and not any(
            query.lower() in (restaurant.get(field) or "").lower()
            for field in ("name", "cuisine", "description")
        ):
            continue

        results.append(restaurant)

    return results


@mcp.tool()
def get_menu(restaurant_id: str):
    """Get a restaurant menu."""

    return api_request(
        "GET",
        f"/api/restaurants/{restaurant_id}/menu"
    )


@mcp.tool()
def add_to_cart(dish_id: str, quantity: int = 1):
    """Add a dish to the authenticated user's cart."""

    user_id = get_authenticated_user_id()

    return api_request(
        "POST",
        "/api/cart/add",
        json={
            "user_id": user_id,
            "dish_id": dish_id,
            "quantity": quantity
        }
    )


@mcp.tool()
def view_cart():
    """View the authenticated user's cart."""

    user_id = get_authenticated_user_id()

    return api_request(
        "GET",
        "/api/cart/",
        params={"user_id": user_id}
    )


@mcp.tool()
def preview_order():
    """Preview cart and generate a temporary confirmation ID."""

    user_id = get_authenticated_user_id()
    cart = view_cart()

    if not isinstance(cart, dict) or not cart.get("items"):
        return {
            "success": False,
            "message": "Your cart is empty or unavailable."
        }

    items = [
        {
            "dish_id": item["dish_id"],
            "quantity": item["quantity"]
        }
        for item in cart["items"]
    ]

    result = api_request(
        "POST",
        "/api/orders/preview",
        json={
            "user_id": user_id,
            "restaurant_id": cart["restaurant_id"],
            "items": items
        }
    )

    if not isinstance(result, dict) or not result.get("success"):
        return result

    return {
        "success": True,
        "restaurant_id": cart["restaurant_id"],
        "items": items,
        "total_amount": result.get("total_amount"),
        "confirmation_id": result.get("confirmation_id"),
        "expires_in": result.get("expires_in"),
        "message": "Please confirm this order within 5 minutes."
    }


@mcp.tool()
def place_order(confirmation_id: str):
    """Place an order using a valid confirmation ID."""

    user_id = get_authenticated_user_id()

    if not confirmation_id:
        return {
            "success": False,
            "message": "A valid confirmation ID is required."
        }

    cart = view_cart()

    if not isinstance(cart, dict) or not cart.get("items"):
        return {
            "success": False,
            "message": "Your cart is empty or unavailable."
        }

    result = api_request(
        "POST",
        "/api/orders/",
        json={
            "user_id": user_id,
            "restaurant_id": cart["restaurant_id"],
            "items": [
                {
                    "dish_id": item["dish_id"],
                    "quantity": item["quantity"]
                }
                for item in cart["items"]
            ],
            "confirmation_id": confirmation_id
        }
    )

    if isinstance(result, dict) and result.get("success"):
        api_request(
            "DELETE",
            "/api/cart/clear",
            params={"user_id": user_id}
        )

    return result


@mcp.tool()
def track_order(order_id: str):
    """Track an order belonging to the authenticated user."""

    user_id = get_authenticated_user_id()

    return api_request(
        "GET",
        f"/api/orders/{order_id}",
        params={"user_id": user_id}
    )


@mcp.tool()
def cancel_order(order_id: str):
    """Cancel an order belonging to the authenticated user."""

    user_id = get_authenticated_user_id()

    return api_request(
        "POST",
        f"/api/orders/{order_id}/cancel",
        params={"user_id": user_id}
    )


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8001")),
        path="/mcp"
    )
