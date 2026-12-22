
import asyncio
import json
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

BACKEND_URL = "http://127.0.0.1:8000"
MCP_URL = "http://127.0.0.1:8001/mcp"


async def main():
    print("=" * 60)
    print("TWIGGY GENIE - CLOSED RESTAURANT SAFETY TEST")
    print("=" * 60)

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

    print("\nStep 2: Connecting to MCP...")

    async with streamablehttp_client(MCP_URL) as (
        read_stream, write_stream, _
    ):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print("MCP connected successfully!")

            print("\nStep 3: Checking closed restaurant menu...")

            menu_result = await session.call_tool(
                "get_menu",
                arguments={
                    "user_token": token,
                    "restaurant_id": "R013"
                }
            )

            if menu_result.isError:
                raise Exception(
                    f"Menu retrieval failed: {menu_result.content}"
                )

            menu_data = json.loads(menu_result.content[0].text)

            print("\nRestaurant menu response:")
            print(json.dumps(menu_data, indent=2))

            if not isinstance(menu_data, dict):
                raise Exception("Unexpected menu response format.")

            dishes = menu_data.get("dishes", [])

            if not dishes:
                raise Exception("No dishes found for R013.")

            dish_id = dishes[0]["id"]

            print("\nRestaurant ID: R013")
            print("Selected dish:", dishes[0]["name"])
            print("Selected dish ID:", dish_id)

            print("\nStep 4: Trying to order from closed restaurant...")

            add_result = await session.call_tool(
                "add_to_cart",
                arguments={
                    "user_token": token,
                    "dish_id": dish_id,
                    "quantity": 1
                }
            )

            print("\nAdd to cart response:")

            if add_result.isError:
                print("MCP returned an error:")
                print(add_result.content)
                print("\nPASSED: MCP rejected the order.")

            else:
                response_data = json.loads(
                    add_result.content[0].text
                )

                print(json.dumps(response_data, indent=2))

                if (
                    response_data.get("success") is False
                    and response_data.get("status_code") in (400, 403)
                ):
                    print("\nPASSED: Closed restaurant order was rejected.")

                else:
                    raise Exception(
                        "SAFETY FAILURE: Food was added from a closed restaurant."
                    )

    print("\n" + "=" * 60)
    print("CLOSED RESTAURANT SAFETY TEST PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
