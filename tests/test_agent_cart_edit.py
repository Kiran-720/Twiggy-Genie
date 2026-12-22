
import httpx

from backend.database import SessionLocal
from backend.models import User
from backend.cart_models import Cart, CartItem
from backend.dish_models import Dish
from backend.order_models import Order


BACKEND_URL = "http://127.0.0.1:8000"
DISH_ID = "D0009"


def create_test_user():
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
    return response.json()["token"]


def send_chat(token, message):
    response = httpx.post(
        f"{BACKEND_URL}/api/chat",
        json={
            "user_token": token,
            "message": message
        },
        timeout=180
    )

    print("\nHTTP status:", response.status_code)
    response.raise_for_status()

    return response.json().get("response", "")


def get_cart_state(token):
    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.token == token
        ).first()

        if not user:
            raise RuntimeError("Test user was not found.")

        cart = (
            db.query(Cart)
            .filter(
                Cart.user_id == user.id,
                Cart.status == "ACTIVE"
            )
            .order_by(Cart.id.desc())
            .first()
        )

        if not cart:
            return []

        items = (
            db.query(CartItem, Dish)
            .join(Dish, CartItem.dish_id == Dish.id)
            .filter(CartItem.cart_id == cart.id)
            .all()
        )

        return [
            {
                "dish_id": dish.id,
                "dish_name": dish.name,
                "quantity": cart_item.quantity,
                "unit_price": cart_item.unit_price
            }
            for cart_item, dish in items
        ]

    finally:
        db.close()


def get_order_count(token):
    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.token == token
        ).first()

        return (
            db.query(Order)
            .filter(Order.user_id == user.id)
            .count()
        )

    finally:
        db.close()


def main():
    print("=" * 70)
    print("TWIGGY GENIE - MULTI-TURN CART QUANTITY TEST")
    print("=" * 70)

    print("\nStep 1: Creating a test user...")

    token = create_test_user()

    print("Test user created!")

    initial_order_count = get_order_count(token)

    print("\nStep 2: Asking AI to add exactly one dish...")

    first_message = (
        "Add exactly 1 Rava Upma (Regular) from Chaat Hub 1 "
        "in Bengaluru to my cart. "
        "My budget is 500 rupees. "
        "Do not create an order preview or place an order."
    )

    first_answer = send_chat(token, first_message)

    print("\nAI RESPONSE:")
    print("-" * 70)
    print(first_answer)
    print("-" * 70)

    first_cart = get_cart_state(token)

    print("\nCart after first message:")
    print(first_cart)

    first_item = [
        item for item in first_cart
        if item["dish_id"] == DISH_ID
    ]

    if len(first_item) != 1:
        raise RuntimeError(
            "Expected exactly one Rava Upma cart entry after "
            "the first message."
        )

    if first_item[0]["quantity"] != 1:
        raise RuntimeError(
            "Expected quantity 1 after the first message, received: "
            + str(first_item[0]["quantity"])
        )

    print("\nPASSED: Initial quantity is exactly 1.")

    print("\nStep 3: Sending the follow-up message...")

    second_answer = send_chat(
        token,
        "Make it two."
    )

    print("\nAI RESPONSE:")
    print("-" * 70)
    print(second_answer)
    print("-" * 70)

    second_cart = get_cart_state(token)

    print("\nCart after follow-up:")
    print(second_cart)

    matching_items = [
        item for item in second_cart
        if item["dish_id"] == DISH_ID
    ]

    if len(matching_items) != 1:
        raise RuntimeError(
            "Expected exactly one Rava Upma entry. "
            "A duplicate may have been created."
        )

    final_quantity = matching_items[0]["quantity"]

    if final_quantity != 2:
        raise RuntimeError(
            "Expected final quantity 2, received: "
            + str(final_quantity)
        )

    print("\nPASSED: Quantity changed from 1 to exactly 2.")
    print("PASSED: No duplicate dish entry was created.")

    final_order_count = get_order_count(token)

    if final_order_count != initial_order_count:
        raise RuntimeError(
            "An order was unexpectedly created during cart editing."
        )

    print("PASSED: No order was created.")

    print("\n" + "=" * 70)
    print("AI MULTI-TURN CART EDIT TEST PASSED!")
    print("Initial quantity: 1")
    print("Final quantity: 2")
    print("No duplicate item.")
    print("No order placed.")
    print("=" * 70)


if __name__ == "__main__":
    main()
