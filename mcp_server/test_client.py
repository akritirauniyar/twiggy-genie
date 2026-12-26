import asyncio
from fastmcp import Client

async def main():
    async with Client("http://127.0.0.1:8001/mcp") as client:
        print("\n--- Cancel Order Test ---")

        result = await client.call_tool(
            "cancel_order",
            {
                "user_id": "U003",
                "order_id": "ae6ccf1b-ecaf-460f-b970-d69319ede2de"
            }
        )

        print(result)

asyncio.run(main())