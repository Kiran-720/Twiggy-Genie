
import asyncio
import json
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

BACKEND_URL = "http://127.0.0.1:8000"
MCP_URL = "http://127.0.0.1:8001/mcp"


def read_result(result):
    """Convert MCP response into readable Python data."""

    for item in result.content:
        if hasattr(item, "text"):
            try:
                return json.loads(item.text)
            except json.JSONDecodeError:
                print(item.text)

    return {}


async def main():

    print("=" * 50)
    print("TWIGGY GENIE - ORDER PREVIEW TEST")
    print("=" * 50)

    # Step 1: Create a fresh user
    print("\nStep 1: Creating test user...")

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
    user_token = response.json()["token"]

    print("User created successfully!")

    # Step 2: Connect to MCP
    print("\nStep 2: Connecting to MCP...")

    async with streamablehttp_client(MCP_URL) as (
        read_stream,
        write_stream,
        get_session_id
    ):

        async with ClientSession(read_stream, write_stream) as session:

            await session.initialize()
            print("MCP connected successfully!")

            # Step 3: Add dish
            print("\nStep 3: Adding Rava Upma to cart...")

            add_result = await session.call_tool(
                "add_to_cart",
                arguments={
                    "user_token": user_token,
                    "dish_id": "D0009",
                    "quantity": 1
                }
            )

            add_data = read_result(add_result)
            print(json.dumps(add_data, indent=2))

            if add_result.isError or add_data.get("error"):
                raise RuntimeError("Could not add dish to cart.")

            # Step 4: Preview order
            print("\nStep 4: Generating order preview...")

            preview_result = await session.call_tool(
                "preview_order",
                arguments={
                    "user_token": user_token
                }
            )

            preview_data = read_result(preview_result)

            print("\nORDER PREVIEW:")
            print(json.dumps(preview_data, indent=2))

            if preview_result.isError or preview_data.get("error"):
                raise RuntimeError("Order preview failed.")

            confirmation_id = preview_data.get("confirmation_id")

            if confirmation_id:
                print("\nConfirmation ID generated successfully!")
                print("Confirmation ID:", confirmation_id)
                print("\nOrder is NOT placed yet.")
                print("Customer confirmation is still required.")
            else:
                print("\nWARNING: Confirmation ID not found.")
                print("Check the preview response.")

    print("\n" + "=" * 50)
    print("ORDER PREVIEW TEST COMPLETED!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
