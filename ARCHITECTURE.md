# Twiggy Genie – System Architecture

## 1. Overview

Twiggy Genie is an AI-powered food ordering system consisting of a web frontend, FastAPI backend, recommendation and agent services, and an MCP server.

## 2. Frontend

- HTML, CSS and JavaScript.
- Restaurant and menu browsing.
- Sends HTTP requests to backend APIs.
- Displays application responses.

## 3. Backend

Built with Python and FastAPI.

Responsibilities:
- User authentication and profile APIs.
- Restaurant and dish discovery.
- Menu and cart operations.
- Order preview and placement.
- Order tracking and cancellation.
- Recommendation filtering.
- Natural-language agent endpoint.
- Evaluation endpoints.

## 4. MCP Server

The MCP server uses Streamable HTTP transport and bearer authentication.

It exposes eight tools:

1. search_restaurants
2. get_menu
3. add_to_cart
4. view_cart
5. preview_order
6. place_order
7. track_order
8. cancel_order

Order placement requires a valid preview confirmation ID.

## 5. Recommendation and Guardrails

Recommendation logic supports:
- City filtering.
- Dietary preferences.
- Jain food filtering.
- Allergen exclusion.
- Budget limits.
- Spice preferences.
- Closed restaurant exclusion.

Additional allergen warnings are handled by the agent.

## 6. Order Lifecycle

The order simulator supports:

PLACED → ACCEPTED → PREPARING → OUT_FOR_DELIVERY → DELIVERED

Order cancellation is also supported.

## 7. Request Flow

1. User interacts with the frontend or agent endpoint.
2. Frontend sends an HTTP request to FastAPI.
3. API routes validate the request and authentication.
4. Backend services perform restaurant, cart or order operations.
5. The agent can communicate with the MCP server.
6. MCP tools execute supported operations.
7. Results are returned to the requesting client.

## 8. Evaluation

The project includes a 40-intent evaluation dataset and an evaluation runner.

The latest committed report records 16 fully passed intents, 24 partial intents and 89 successful executable checks. Some end-to-end and guardrail checks remain untested.

## 9. Security and Configuration

- Bearer-token authentication.
- Shared secret configured through environment variables.
- `.env.example` documents required configuration.
- Actual credentials must remain outside version control.

## 10. Current Development Status

The core APIs, MCP tools, order lifecycle operations, recommendation filtering and initial agent integration have been implemented and tested.

Conversational order automation, remaining guardrail scenarios, complete evaluation coverage and public deployment verification remain outstanding.
