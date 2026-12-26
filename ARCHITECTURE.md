# Twiggy Genie - Architecture

## Overview
Twiggy Genie is an AI-powered food ordering project built with FastAPI and a web frontend.

## Frontend
- HTML, CSS and JavaScript.
- Restaurant and menu browsing.
- HTTP communication with backend APIs.

## Backend
- Python and FastAPI.
- Restaurant and dish APIs.
- User registration and retrieval.
- Cart management and validation.
- Order, recommendation and agent modules.

## Data
- Restaurant and dish JSON datasets.
- Evaluation intent datasets.
- Original source datasets.

## MCP Server
- MCP server code is maintained in mcp_server/.
- Authentication and complete tool workflows are under development and verification.

## Request Flow
1. User interacts with the frontend.
2. Frontend sends requests to FastAPI.
3. API routes call backend services.
4. Services process the requested operations.
5. Backend returns JSON responses.

## Development Status
Restaurant, menu, user and basic cart operations have been implemented and tested. Full MCP authentication, order lifecycle, agent integration, guardrails and end-to-end evaluation remain under development.
