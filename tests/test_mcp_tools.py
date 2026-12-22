
import asyncio
import json
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


BACKEND_URL = "http://127.0.0.1:8000"
MCP_URL = "http://127.0.0.1:8001/mcp"


async def main():

    print("=" * 55)
    print("TWIGGY GENIE - MCP TOOL EXECUTION TEST")
    print("=" * 55)

    # STEP 1: Create authenticated test user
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

    if response.status_code != 200:
        print("User creation failed!")
        print("Response:", response.text)
        response.raise_for_status()

    user_data = response.json()
    user_token = user_data["token"]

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

            # STEP 3: Search restaurants
            print("\nStep 3: Testing search_restaurants...")

            result = await session.call_tool(
                "search_restaurants",
                arguments={
                    "user_token": user_token,
                    "city": "Bengaluru",
                    "veg_only": True,
                    "min_rating": 0
                }
            )

            print("\nTool response:")

            if result.isError:
                for item in result.content:
                    if hasattr(item, "text"):
                        print(item.text)

                raise RuntimeError(
                    "Restaurant search MCP tool failed."
                )

            parsed_response = None

            for item in result.content:

                if hasattr(item, "text"):

                    try:
                        parsed_response = json.loads(item.text)

                        print(
                            json.dumps(
                                parsed_response,
                                indent=2
                            )
                        )

                    except json.JSONDecodeError:
                        print(item.text)

            if parsed_response is None:
                raise RuntimeError(
                    "No readable response received."
                )

    print("\n" + "=" * 55)
    print("MCP TOOL EXECUTION TEST PASSED!")
    print("=" * 55)


if __name__ == "__main__":
    asyncio.run(main())
