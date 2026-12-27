# Twiggy Genie – AI-Powered Food Ordering System

Twiggy Genie is an AI-powered food ordering application integrating a FastAPI backend, a web frontend and an MCP server.

## Features

- Restaurant and dish discovery.
- Restaurant and menu APIs.
- User authentication and profile support.
- Cart management and order preview.
- Order placement, tracking and cancellation.
- Order lifecycle simulation.
- MCP Streamable HTTP server with bearer authentication.
- Eight MCP tools for restaurant search, menus, cart and order operations.
- Preview confirmation ID required before MCP order placement.
- AI agent with natural-language food recommendations.
- Multi-turn preference handling.
- Dietary, budget and allergen filtering.
- Evaluation dataset containing 40 sample intents.

## Technology Stack

- Python, FastAPI
- MCP Streamable HTTP
- HTML, CSS and JavaScript
- JSON datasets
- Git and GitHub

## Project Structure

- `backend/` – FastAPI application, APIs, services and agent.
- `mcp_server/` – MCP server and tool implementations.
- `data/` – Restaurant, dish and evaluation datasets.
- `frontend/` – Web application.
- `README.md` – Project documentation.
- `ARCHITECTURE.md` – System architecture.
- `.env.example` – Environment variable template.

## Local Configuration

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install backend dependencies using `backend/requirements.txt`.
4. Configure environment variables using `.env.example`.
5. Start the FastAPI backend and MCP server using their respective application entry points.

Environment variables:

- `TWIGGY_SECRET_KEY` – Shared authentication secret.
- `TWIGGY_API_URL` – Backend API URL.
- `PORT` – MCP server port.

Use a strong private secret in deployment. Never commit real credentials.

## Evaluation

The latest committed evaluation report records:

- 40 sample intents.
- 16 fully passed intents.
- 24 partial intents.
- 89 executable checks passed.
- 0 failed executable checks.
- 24 checks remain untested.

These results represent the current evaluation snapshot, not complete end-to-end success for every intent.

## Current Limitations

- Conversational confirmation-to-order automation requires further verification.
- Some guardrail scenarios remain untested.
- Evaluation coverage needs improvement.
- Public backend and MCP deployment must be verified separately.

## Author

Akriti Rauniyar

## Test Access

No fixed demo username or password is provided in the repository. Use the application's registration flow to create a test account. Configure the required environment variables before running the backend.

## AI Usage Log

AI assistance was used during development for:
- Debugging and code review support.
- MCP integration and API troubleshooting.
- Recommendation and guardrail implementation support.
- Test-case development and documentation drafting.

The developer reviewed the changes, ran local commands and verified the reported test results.

## Deployment Status

The frontend deployment URL should be tested independently. Backend and MCP public endpoints must be configured and verified before claiming full production deployment.
