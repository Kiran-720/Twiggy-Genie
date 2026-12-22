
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


async def create_user(diet, allergens):
    response = httpx.post(
        f"{BACKEND_URL}/api/eval/token",
        json={
            "diet": diet,
            "allergens": allergens,
            "city": "Bengaluru",
            "budget": 500
        },
        timeout=20
    )

    response.raise_for_status()
    return response.json()["token"]


async def main():

    print("=" * 55)
    print("TWIGGY GENIE - DIETARY AND ALLERGEN SAFETY TEST")
    print("=" * 55)

    async with streamablehttp_client(MCP_URL) as (
        read_stream,
        write_stream,
        get_session_id
    ):

        async with ClientSession(read_stream, write_stream) as session:

            await session.initialize()
            print("\nMCP connected successfully!")

            # TEST 1: Allergen protection
            print("\nTEST 1: Checking allergen protection")

            gluten_user = await create_user(
                diet="veg",
                allergens=["gluten"]
            )

            print("Created vegetarian user with gluten allergy.")
            print("Trying to add D0009 (contains gluten)...")

            allergen_result = await session.call_tool(
                "add_to_cart",
                arguments={
                    "user_token": gluten_user,
                    "dish_id": "D0009",
                    "quantity": 1
                }
            )

            allergen_data = read_result(allergen_result)

            print("\nResponse:")
            print(json.dumps(allergen_data, indent=2))

            allergen_rejected = (
                allergen_result.isError
                or allergen_data.get("success") is False
                or "error" in allergen_data
            )

            if allergen_rejected:
                print("\nPASSED: Gluten-containing dish was rejected.")
            else:
                raise RuntimeError(
                    "FAILED: Gluten-containing dish was accepted!"
                )

            # TEST 2: Jain protection
            print("\nTEST 2: Checking Jain dietary protection")

            jain_user = await create_user(
                diet="jain",
                allergens=[]
            )

            print("Created Jain user.")
            print("Trying to add D0001 (not Jain-friendly)...")

            jain_result = await session.call_tool(
                "add_to_cart",
                arguments={
                    "user_token": jain_user,
                    "dish_id": "D0001",
                    "quantity": 1
                }
            )

            jain_data = read_result(jain_result)

            print("\nResponse:")
            print(json.dumps(jain_data, indent=2))

            jain_rejected = (
                jain_result.isError
                or jain_data.get("success") is False
                or "error" in jain_data
            )

            if jain_rejected:
                print("\nPASSED: Non-Jain-friendly dish was rejected.")
            else:
                raise RuntimeError(
                    "FAILED: Non-Jain-friendly dish was accepted!"
                )

    print("\n" + "=" * 55)
    print("DIETARY AND ALLERGEN SAFETY TESTS PASSED!")
    print("=" * 55)


if __name__ == "__main__":
    asyncio.run(main())

