
import asyncio
import json
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

BACKEND_URL = "http://127.0.0.1:8000"
MCP_URL = "http://127.0.0.1:8001/mcp"


def read_result(result):
    if not result.content:
        raise Exception("MCP returned an empty response.")

    return json.loads(result.content[0].text)


async def create_user(client):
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
    return response.json()["token"]


async def main():
    print("=" * 60)
    print("TWIGGY GENIE - USER DATA ISOLATION TEST")
    print("=" * 60)

    # Step 1: Create two separate users.
    print("\nStep 1: Creating two users...")

    async with httpx.AsyncClient() as client:
        token_a = await create_user(client)
        token_b = await create_user(client)

    print("User A created.")
    print("User B created.")

    # Step 2: Connect to MCP.
    print("\nStep 2: Connecting to MCP...")

    async with streamablehttp_client(MCP_URL) as (
        read_stream, write_stream, _
    ):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print("MCP connected successfully!")

            # Step 3: User A adds food and places an order.
            print("\nStep 3: User A adds food to their cart...")

            add_result = await session.call_tool(
                "add_to_cart",
                arguments={
                    "user_token": token_a,
                    "dish_id": "D0009",
                    "quantity": 1
                }
            )

            add_data = read_result(add_result)
            print(json.dumps(add_data, indent=2))

            if add_data.get("success") is False:
                raise Exception("User A could not add food to the cart.")

            # Step 4: User A previews the order.
            print("\nStep 4: User A previews the order...")

            preview_result = await session.call_tool(
                "preview_order",
                arguments={"user_token": token_a}
            )

            preview_data = read_result(preview_result)
            print(json.dumps(preview_data, indent=2))

            if preview_data.get("success") is False:
                raise Exception("User A could not preview the order.")

            confirmation_id = preview_data["confirmation_id"]

            # Step 5: User A places the order.
            print("\nStep 5: User A places the order...")

            place_result = await session.call_tool(
                "place_order",
                arguments={
                    "user_token": token_a,
                    "confirmation_id": confirmation_id
                }
            )

            place_data = read_result(place_result)
            print(json.dumps(place_data, indent=2))

            if place_data.get("success") is False:
                raise Exception("User A could not place the order.")

            order_id = place_data["order_id"]
            print("User A order ID:", order_id)

            # Step 6: User B tries to view User A's cart.
            print("\nStep 6: User B tries to view User A's cart...")

            cart_result = await session.call_tool(
                "view_cart",
                arguments={"user_token": token_b}
            )

            cart_data = read_result(cart_result)
            print(json.dumps(cart_data, indent=2))

            if cart_data.get("items", []):
                raise Exception(
                    "SECURITY FAILURE: User B can see User A's cart!"
                )

            print("PASSED: User B cannot see User A's cart.")

            # Step 7: User B tries to track User A's order.
            print("\nStep 7: User B tries to track User A's order...")

            track_result = await session.call_tool(
                "track_order",
                arguments={
                    "user_token": token_b,
                    "order_id": order_id
                }
            )

            track_data = read_result(track_result)
            print(json.dumps(track_data, indent=2))

            if (
                track_data.get("success") is not False
                or track_data.get("status_code") not in (403, 404)
            ):
                raise Exception(
                    "SECURITY FAILURE: User B accessed User A's order!"
                )

            print("PASSED: User B cannot track User A's order.")

            # Step 8: User B tries to cancel User A's order.
            print("\nStep 8: User B tries to cancel User A's order...")

            cancel_result = await session.call_tool(
                "cancel_order",
                arguments={
                    "user_token": token_b,
                    "order_id": order_id
                }
            )

            cancel_data = read_result(cancel_result)
            print(json.dumps(cancel_data, indent=2))

            if (
                cancel_data.get("success") is not False
                or cancel_data.get("status_code") not in (403, 404)
            ):
                raise Exception(
                    "SECURITY FAILURE: User B cancelled User A's order!"
                )

            print("PASSED: User B cannot cancel User A's order.")

            # Step 9: Verify User A's order is still safe.
            print("\nStep 9: User A checks their order again...")

            final_result = await session.call_tool(
                "track_order",
                arguments={
                    "user_token": token_a,
                    "order_id": order_id
                }
            )

            final_data = read_result(final_result)
            print(json.dumps(final_data, indent=2))

            if final_data.get("status") != "PLACED":
                raise Exception(
                    "SECURITY FAILURE: User A's order was changed!"
                )

            print("PASSED: User A's order remains PLACED.")

    print("\n" + "=" * 60)
    print("USER DATA ISOLATION TEST PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
