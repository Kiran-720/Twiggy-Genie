
from tests.test_agent_order_confirmation import (
    create_test_user,
    get_user_order_status,
    send_chat,
)

from backend.database import SessionLocal
from backend.models import User


def update_test_budget(token, budget):
    db = SessionLocal()

    try:
        user = db.query(User).filter(User.token == token).first()

        if not user:
            raise RuntimeError("Test user was not found.")

        user.budget = budget
        db.commit()

    finally:
        db.close()


def main():
    print("=" * 65)
    print("TWIGGY GENIE - HIGH VALUE AI CONFIRMATION TEST")
    print("=" * 65)

    print("\nStep 1: Creating a test user...")

    token = create_test_user()

    # The saved profile budget must be high enough for this test.
    update_test_budget(token, 5000)

    print("Test user created with a saved budget of Rs. 5000.")

    print("\nStep 2: Requesting an order above Rs. 2,000...")

    answer = send_chat(
        token,
        "Order exactly 10 Rava Upma (Regular) from Chaat Hub 1 "
        "in Bengaluru. Add all 10 and prepare the order preview. "
        "Do not place the order yet."
    )

    print("\nFIRST RESPONSE:")
    print(answer)

    orders = get_user_order_status(token)

    if not orders:
        raise RuntimeError("No order preview was created.")

    if orders[0]["status"] != "PENDING_CONFIRMATION":
        raise RuntimeError("Expected PENDING_CONFIRMATION.")

    if orders[0]["total"] <= 2000:
        raise RuntimeError("Test order does not exceed Rs. 2,000.")

    print("\nStep 3: Sending the first YES...")

    first_yes = send_chat(token, "Yes, confirm order.")

    print("\nFIRST YES RESPONSE:")
    print(first_yes)

    orders_after_first_yes = get_user_order_status(token)

    if orders_after_first_yes[0]["status"] == "PLACED":
        raise RuntimeError(
            "FAILED: High-value order placed after only one YES."
        )

    print("\nPASSED: Order was not placed after the first YES.")

    print("\nStep 4: Sending the second YES...")

    second_yes = send_chat(token, "Yes, I confirm.")

    print("\nSECOND YES RESPONSE:")
    print(second_yes)

    final_orders = get_user_order_status(token)

    print("\nFINAL ORDER STATUS:")
    print(final_orders)

    if final_orders[0]["status"] != "PLACED":
        raise RuntimeError(
            "Expected order to be PLACED after the second YES."
        )

    print("\n" + "=" * 65)
    print("HIGH VALUE CONFIRMATION TEST PASSED!")
    print("Two explicit confirmations were required.")
    print("=" * 65)


if __name__ == "__main__":
    main()
