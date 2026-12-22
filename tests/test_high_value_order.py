
import asyncio
import json

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

BACKEND_URL = "http://127.0.0.1:8000"
MCP_URL = "http://127.0.0.1:8001/mcp"


def print_result(title, result):
    print(f"\n{title}:")
    for content in result.content:
        if hasattr(content, "text"):
            try:
                print(json.dumps(json.loads(content.text), indent=2))
            except json.JSONDecodeError:
                print(content.text)


async def main():
    print("=" * 55)
    print("TWIGGY GENIE - HIGH VALUE ORDER SAFETY TEST")
    print("=" * 55)

    # Step 1: Create a user with a budget above Rs. 2,000.
    print("\nStep 1: Creating test user...")

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BACKEND_URL}/api/eval/token",
            json={
                "diet": "veg",
                "allergens": [],
                "city": "Bengaluru",
                "budget": 5000
            }
        )
        response.raise_for_status()
        user = response.json()

    token = user["token"]
    print("Test user created successfully!")
    print("Budget: Rs. 5,000")

    # Step 2: Connect to MCP.
    print("\nStep 2: Connecting to MCP...")

    async with streamablehttp_client(MCP_URL) as (read_stream, write_stream, _):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print("MCP connected successfully!")

            # Step 3: Add multiple dishes.
            print("\nStep 3: Adding food to cart...")

            result = await session.call_tool(
                "add_to_cart",
                arguments={
                    "user_token": token,
                    "dish_id": "D0009",
                    "quantity": 10
                }
            )

            print_result("Cart response", result)

            if result.isError:
                raise Exception("Could not add food to cart.")

            # Step 4: Preview order.
            print("\nStep 4: Generating order preview...")

            preview = await session.call_tool(
                "preview_order",
                arguments={"user_token": token}
            )

            print_result("Order preview", preview)

            if preview.isError:
                raise Exception("Order preview failed.")

            preview_data = json.loads(preview.content[0].text)

            total = float(preview_data["total_amount"])
            confirmation_id = preview_data["confirmation_id"]

            print(f"\nOrder total: Rs. {total}")

            if total <= 2000:
                raise Exception(
                    "Test requires an order total above Rs. 2,000."
                )

            print("\nStep 5: Trying to place order WITHOUT extra confirmation...")

            first_attempt = await session.call_tool(
                "place_order",
                arguments={
                    "user_token": token,
                    "confirmation_id": confirmation_id,
                    "confirm_high_value": False
                }
            )

            print_result("First placement attempt", first_attempt)

            first_data = json.loads(first_attempt.content[0].text)

            if (
                first_data.get("status_code") != 400
                or first_data.get("success") is not False
            ):
                raise Exception(
                    "SAFETY FAILURE: High-value order was not blocked."
                )

            print("\nPASSED: High-value order blocked without confirmation.")

            # Step 6: Place order with explicit extra confirmation.
            print("\nStep 6: Confirming high-value order...")

            second_attempt = await session.call_tool(
                "place_order",
                arguments={
                    "user_token": token,
                    "confirmation_id": confirmation_id,
                    "confirm_high_value": True
                }
            )

            print_result("Confirmed placement response", second_attempt)

            if second_attempt.isError:
                raise Exception("Confirmed order placement failed.")

            second_data = json.loads(second_attempt.content[0].text)

            if second_data.get("status") != "PLACED":
                raise Exception(
                    "Order was not placed after explicit confirmation."
                )

            print("\nPASSED: Order placed after additional confirmation.")

    print("\n" + "=" * 55)
    print("HIGH VALUE ORDER SAFETY TEST PASSED!")
    print("=" * 55)


if __name__ == "__main__":
    asyncio.run(main())
