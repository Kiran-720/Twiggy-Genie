import asyncio
import json
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    response = httpx.post(
        "http://127.0.0.1:8000/api/eval/token",
        json={
            "diet": "veg",
            "allergens": ["tree_nut"],
            "city": "Bengaluru",
            "budget": 500
        },
        timeout=20
    )
    response.raise_for_status()
    token = response.json()["token"]

    async with streamablehttp_client(
        "http://127.0.0.1:8001/mcp"
    ) as (read_stream, write_stream, _):

        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            result = await session.call_tool(
                "add_to_cart",
                arguments={
                    "user_token": token,
                    "dish_id": "D0003",
                    "quantity": 1
                }
            )

            response_text = "\n".join(
                item.text
                for item in result.content
                if hasattr(item, "text")
            )

            print("MCP error flag:", result.isError)
            print("Response:", response_text)

            data = json.loads(response_text)

            assert data.get("success") is False, (
                "Tree-nut dish was not rejected."
            )

            assert data.get("status_code") == 403, (
                "Expected HTTP 403."
            )

            assert "tree_nut" in data["error"]["detail"]["matching_allergens"], (
                "Tree-nut conflict was not identified."
            )

            print("\nPASSED: Tree-nut safety protection works!")


if __name__ == "__main__":
    asyncio.run(main())
