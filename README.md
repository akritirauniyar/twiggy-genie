# Twiggy Genie

AI-Powered Food Ordering System using MCP.

Twiggy Genie is a food ordering application built with a FastAPI backend and a web frontend. It is designed to support restaurant discovery, menu browsing, user-specific carts, and conversational food ordering.

## Current Features

- Restaurant and dish data management.
- Restaurant menu APIs.
- User registration and retrieval APIs.
- Cart management with user-specific carts.
- Restaurant consistency validation in carts.
- Frontend for browsing restaurants and menus.
- Initial MCP server implementation.

## Technology Stack

- Python
- FastAPI
- JavaScript
- HTML and CSS
- REST APIs
- MCP (Model Context Protocol)

## Project Structure

- `backend/` - FastAPI application, APIs, models and services.
- `frontend/` - Web application.
- `mcp_server/` - MCP server implementation.
- `data/` - Restaurant, dish and intent datasets.
- `evaluations/` - Evaluation intent data.
- `tests/` - Project tests.
- `original_data/` - Original project datasets.

## Run Locally

1. Create and activate a Python virtual environment.
2. Install dependencies from `backend/requirements.txt`.
3. Start the FastAPI application using the project's configured entry point.
4. Open the API documentation at `/docs` on the local server.

## Development Status

This project is under active development. MCP authentication, complete ordering workflows, conversational agent capabilities, guardrails, deployment and end-to-end evaluation are being developed and verified.

## Author

Akriti Rauniyar
