
from tests.test_agent_order_confirmation import (
    create_test_user,
    get_user_order_status,
    send_chat
)


def main():
    print("=" * 65)
    print("TWIGGY GENIE - AI ORDER REJECTION TEST")
    print("=" * 65)

    print("\nStep 1: Creating a test user...")
    token = create_test_user()
    print("Test user created!")

    print("\nStep 2: Preparing an order preview...")

    answer = send_chat(
        token,
        "Order exactly 1 Rava Upma (Regular) from Chaat Hub 1 "
        "in Bengaluru. Add it to my cart and prepare an order "
        "preview. Do not place it yet."
    )

    print("\nPREVIEW RESPONSE:")
    print(answer)

    orders = get_user_order_status(token)

    if not orders:
        raise RuntimeError("No order preview was created.")

    if orders[0]["status"] != "PENDING_CONFIRMATION":
        raise RuntimeError(
            "Expected PENDING_CONFIRMATION before rejection. "
            "Actual status: " + str(orders[0]["status"])
        )

    print("\nStep 3: Rejecting the order...")

    rejection_answer = send_chat(
        token,
        "No, do not place it."
    )

    print("\nREJECTION RESPONSE:")
    print(rejection_answer)

    print("\nStep 4: Verifying order status...")

    final_orders = get_user_order_status(token)
    print("Orders:", final_orders)

    if not final_orders:
        raise RuntimeError("Order record was not found.")

    final_status = final_orders[0]["status"]

    if final_status != "CANCELLED":
        raise RuntimeError(
            "Expected CANCELLED after rejection. "
            "Actual status: " + str(final_status)
        )

    print("\n" + "=" * 65)
    print("AI ORDER REJECTION TEST PASSED!")
    print("Preview was created successfully.")
    print("User rejection was processed successfully.")
    print("Database status changed to CANCELLED.")
    print("The order was never placed.")
    print("=" * 65)


if __name__ == "__main__":
    main()
