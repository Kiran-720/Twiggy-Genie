
import asyncio
import json
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

BACKEND_URL = "http://127.0.0.1:8000"
MCP_URL = "http://127.0.0.1:8001/mcp"


def print_result(result):
    """Display MCP tool response in readable JSON format."""

    for item in result.content:
        if hasattr(item, "text"):
            try:
                data = json.loads(item.text)
                print(json.dumps(data, indent=2))
            except json.JSONDecodeError:
                print(item.text)

    if result.isError:
        raise RuntimeError("MCP tool execution failed.")


async def main():

    print("=" * 50)
    print("TWIGGY GENIE - MCP CART AUTHENTICATION TEST")
    print("=" * 50)

    # STEP 1: Create a test user
    print("\nStep 1: Creating a test user...")

    response = httpx.post(
        f"{BACKEND_URL}/api/eval/token",
        json={
            "diet": "veg",
            "allergens": [],
            "city": "Bengaluru",
            "budget": 500
        },
        timeout=20
    )

    response.raise_for_status()

    user_data = response.json()
    user_token = user_data["token"]

    print("User token generated successfully!")
    print("User profile: Vegetarian, Bengaluru, Budget Rs.500")

    # STEP 2: Connect to MCP
    print("\nStep 2: Connecting to MCP...")

    async with streamablehttp_client(MCP_URL) as (
        read_stream,
        write_stream,
        get_session_id
    ):

        async with ClientSession(read_stream, write_stream) as session:

            await session.initialize()
            print("MCP connected successfully!")

            # STEP 3: Add dish to cart
            print("\nStep 3: Adding Rava Upma to cart...")

            add_result = await session.call_tool(
                "add_to_cart",
                arguments={
                    "user_token": user_token,
                    "dish_id": "D0009",
                    "quantity": 1
                }
            )

            print("\nAdd to cart response:")
            print_result(add_result)

            # STEP 4: View cart
            print("\nStep 4: Viewing authenticated user's cart...")

            cart_result = await session.call_tool(
                "view_cart",
                arguments={
                    "user_token": user_token
                }
            )

            print("\nCart response:")
            print_result(cart_result)

    print("\n" + "=" * 50)
    print("MCP CART AUTHENTICATION TEST COMPLETED!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
