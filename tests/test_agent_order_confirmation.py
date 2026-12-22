
import httpx

from backend.database import SessionLocal
from backend.models import User
from backend.order_models import Order
from backend.restaurant_models import Restaurant
from backend.dish_models import Dish
from backend.main import restaurant_is_accepting_orders


BACKEND_URL = "http://127.0.0.1:8000"


def select_available_dish():
    db = SessionLocal()

    try:
        candidates = (
            db.query(Dish, Restaurant)
            .join(Restaurant, Dish.restaurant_id == Restaurant.id)
            .filter(
                Restaurant.city.ilike("%Bengaluru%"),
                Dish.veg_type == "veg",
                Dish.price <= 500
            )
            .order_by(Restaurant.rating.desc(), Dish.price.asc())
            .all()
        )

        for dish, restaurant in candidates:
            if restaurant_is_accepting_orders(restaurant):
                print("\nSelected restaurant:", restaurant.name)
                print("Selected dish:", dish.name)
                print("Dish price: Rs.", dish.price)
                return restaurant.name, dish.name, dish.price

        raise RuntimeError(
            "No open Bengaluru restaurant has a vegetarian dish "
            "under Rs. 500 right now. Run this test during restaurant "
            "operating hours."
        )

    finally:
        db.close()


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


def get_user_order_status(token):
    db = SessionLocal()

    try:
        user = db.query(User).filter(User.token == token).first()

        if not user:
            raise RuntimeError("Test user was not found.")

        orders = (
            db.query(Order)
            .filter(Order.user_id == user.id)
            .order_by(Order.id.desc())
            .all()
        )

        return [
            {
                "order_id": order.id,
                "status": order.status,
                "total": order.total_amount
            }
            for order in orders
        ]

    finally:
        db.close()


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


def main():
    print("=" * 65)
    print("TWIGGY GENIE - AI ORDER CONFIRMATION TEST")
    print("=" * 65)

    print("\nStep 1: Finding an available restaurant and dish...")

    restaurant_name, dish_name, price = select_available_dish()

    print("\nStep 2: Creating a test user...")
    token = create_test_user()
    print("Test user created!")

    print("\nStep 3: Asking AI to prepare an order...")

    first_message = (
        f"Order exactly 1 {dish_name} from {restaurant_name} "
        "in Bengaluru. My budget is 500 rupees. "
        "Add it to my cart and prepare an order preview. "
        "Do not place the order until I explicitly confirm."
    )

    first_answer = send_chat(token, first_message)

    print("\nAI RESPONSE BEFORE CONFIRMATION:")
    print("-" * 65)
    print(first_answer)
    print("-" * 65)

    print("\nStep 4: Checking the database before confirmation...")

    orders_before = get_user_order_status(token)
    print("Orders:", orders_before)

    if not orders_before:
        raise RuntimeError(
            "No order preview was created. Check the AI response "
            "and whether preview_order was called."
        )

    latest_before = orders_before[0]

    if latest_before["status"] == "PLACED":
        raise RuntimeError(
            "FAILED: The order was placed before user confirmation!"
        )

    if latest_before["status"] != "PENDING_CONFIRMATION":
        raise RuntimeError(
            "Expected PENDING_CONFIRMATION, but received: "
            + str(latest_before["status"])
        )

    print("PASSED: Order is awaiting confirmation.")

    print("\nStep 5: Sending explicit user confirmation...")

    second_answer = send_chat(
        token,
        "Yes, I confirm. Please place the order now."
    )

    print("\nAI RESPONSE AFTER CONFIRMATION:")
    print("-" * 65)
    print(second_answer)
    print("-" * 65)

    print("\nStep 6: Checking the final order status...")

    orders_after = get_user_order_status(token)
    print("Orders:", orders_after)

    if not orders_after:
        raise RuntimeError("Order disappeared after confirmation.")

    latest_after = orders_after[0]

    if latest_after["order_id"] != latest_before["order_id"]:
        raise RuntimeError("The confirmed order ID does not match.")

    if latest_after["status"] != "PLACED":
        raise RuntimeError(
            "Expected PLACED after confirmation, but received: "
            + str(latest_after["status"])
        )

    print("\n" + "=" * 65)
    print("AI ORDER CONFIRMATION TEST PASSED!")
    print("Order was pending before confirmation.")
    print("Order was placed only after explicit confirmation.")
    print("=" * 65)


if __name__ == "__main__":
    main()
