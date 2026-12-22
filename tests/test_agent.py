
import asyncio
import httpx

from agent.agent import chat_with_agent

BACKEND_URL = "http://127.0.0.1:8000"


async def main():

    print("=" * 55)
    print("TWIGGY GENIE - AI AGENT TEST")
    print("=" * 55)

    # Create a fresh test user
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

    # Test the AI agent
    print("\n2. Sending request to Gemini...")

    user_message = (
        "Find vegetarian restaurants in Bengaluru "
        "and recommend some dishes under 500 rupees."
    )

    print("User:", user_message)

    answer = await chat_with_agent(
        user_token=token,
        message=user_message
    )

    print("\n3. Twiggy Genie response:")
    print("-" * 55)
    print(answer)

    print("\n" + "=" * 55)
    print("AI AGENT TEST COMPLETED")
    print("=" * 55)


if __name__ == "__main__":
    asyncio.run(main())

