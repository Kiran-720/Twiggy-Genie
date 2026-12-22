
import asyncio
import json
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

BACKEND_URL = "http://127.0.0.1:8000"
MCP_URL = "http://127.0.0.1:8001/mcp"


def read_result(result):
    for item in result.content:
        if hasattr(item, "text"):
            try:
                return json.loads(item.text)
            except json.JSONDecodeError:
                print(item.text)

    return {}


def check_result(result, data, step):
    if result.isError or data.get("success") is False or data.get("error"):
        raise RuntimeError(f"{step} failed: {data}")


async def main():

    print("=" * 55)
    print("TWIGGY GENIE - PLACE ORDER AND TRACK ORDER TEST")
    print("=" * 55)

    # STEP 1: Create a fresh user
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

    print("Test user created successfully!")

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

            # STEP 3: Add food to cart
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
            check_result(add_result, add_data, "Add to cart")

            print(json.dumps(add_data, indent=2))

            # STEP 4: Generate order preview
            print("\nStep 4: Generating order preview...")

            preview_result = await session.call_tool(
                "preview_order",
                arguments={
                    "user_token": user_token
                }
            )

            preview_data = read_result(preview_result)
            check_result(preview_result, preview_data, "Order preview")

            print(json.dumps(preview_data, indent=2))

            confirmation_id = preview_data.get("confirmation_id")

            if not confirmation_id:
                raise RuntimeError("Confirmation ID was not generated.")

            # STEP 5: Place order using confirmation ID
            print("\nStep 5: Placing test order...")

            place_result = await session.call_tool(
                "place_order",
                arguments={
                    "user_token": user_token,
                    "confirmation_id": confirmation_id,
                    "confirm_high_value": False
                }
            )

            place_data = read_result(place_result)
            check_result(place_result, place_data, "Place order")

            print("\nPLACE ORDER RESPONSE:")
            print(json.dumps(place_data, indent=2))

            order_id = place_data.get("order_id")

            if not order_id:
                raise RuntimeError("Order ID was not returned.")

            # STEP 6: Track the placed order
            print("\nStep 6: Tracking the order...")

            track_result = await session.call_tool(
                "track_order",
                arguments={
                    "user_token": user_token,
                    "order_id": order_id
                }
            )

            track_data = read_result(track_result)
            check_result(track_result, track_data, "Track order")

            print("\nORDER TRACKING RESPONSE:")
            print(json.dumps(track_data, indent=2))

    print("\n" + "=" * 55)
    print("PLACE ORDER AND TRACKING TEST COMPLETED!")
    print("=" * 55)


if __name__ == "__main__":
    asyncio.run(main())
