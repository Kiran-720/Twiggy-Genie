
import asyncio
import httpx

from agent.agent import chat_with_agent

BACKEND_URL = "http://127.0.0.1:8000"


async def main():
    print("=" * 55)
    print("TWIGGY GENIE - MENU TEST")
    print("=" * 55)

    print("\n1. Creating test user...")

    response = httpx.post(
        f"{BACKEND_URL}/api/eval/token",
        json={
            "diet": "veg",
            "allergens": [],
            "city": "Bengaluru",
            "budget": 500
        },
        timeout=30
    )

    response.raise_for_status()
    token = response.json()["token"]

    print("Test user created successfully!")

    print("\n2. Asking Twiggy Genie for a restaurant menu...")

    message = (
        "Show me the menu of restaurant R001, Chaat Hub 1. "
        "Recommend vegetarian dishes under 500 rupees. "
        "Include dish names and prices."
    )

    print("User:", message)

    answer = await chat_with_agent(
        user_token=token,
        message=message
    )

    print("\n3. Twiggy Genie response:")
    print("-" * 55)
    print(answer)

    print("\n" + "=" * 55)
    print("MENU TEST COMPLETED")
    print("=" * 55)


if __name__ == "__main__":
    asyncio.run(main())
