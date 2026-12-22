
import httpx

BACKEND_URL = "http://127.0.0.1:8000"
DISH_ID = "D0009"


def main():
    print("=" * 60)
    print("TWIGGY GENIE - CART QUANTITY UPDATE TEST")
    print("=" * 60)

    # Step 1: Create a fresh test user.
    print("\nStep 1: Creating test user...")

    response = httpx.post(
        f"{BACKEND_URL}/api/eval/token",
        json={
            "diet": "veg",
            "allergens": [],
            "city": "Bengaluru",
            "budget": 10000
        },
        timeout=30
    )
    response.raise_for_status()

    token = response.json()["token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    print("Test user created.")

    # Step 2: Add one dish to the cart.
    print("\nStep 2: Adding one Rava Upma to the cart...")

    response = httpx.post(
        f"{BACKEND_URL}/api/cart/add",
        headers=headers,
        json={
            "dish_id": DISH_ID,
            "quantity": 1
        },
        timeout=30
    )
    response.raise_for_status()

    added = response.json()
    print("Add response:", added)

    if added["quantity"] != 1:
        raise RuntimeError("Expected initial quantity to be 1.")

    # Step 3: Update the quantity to exactly two.
    print("\nStep 3: Updating quantity from 1 to 2...")

    response = httpx.put(
        f"{BACKEND_URL}/api/cart/items/{DISH_ID}",
        headers=headers,
        json={
            "quantity": 2
        },
        timeout=30
    )
    response.raise_for_status()

    updated = response.json()
    print("Update response:", updated)

    if updated["old_quantity"] != 1:
        raise RuntimeError("Incorrect old quantity.")

    if updated["quantity"] != 2:
        raise RuntimeError("Quantity was not updated to exactly 2.")

    # Step 4: Verify the actual cart.
    print("\nStep 4: Checking the cart...")

    response = httpx.get(
        f"{BACKEND_URL}/api/cart",
        headers=headers,
        timeout=30
    )
    response.raise_for_status()

    cart = response.json()
    print("Cart response:", cart)

    matching_items = [
        item for item in cart["items"]
        if item["dish_id"] == DISH_ID
    ]

    if len(matching_items) != 1:
        raise RuntimeError("Expected exactly one matching cart item.")

    if matching_items[0]["quantity"] != 2:
        raise RuntimeError(
            "Cart quantity is not exactly 2. "
            f"Received: {matching_items[0]['quantity']}"
        )

    print("\n" + "=" * 60)
    print("CART QUANTITY UPDATE TEST PASSED!")
    print("Initial quantity: 1")
    print("Updated quantity: 2")
    print("Final cart quantity: 2")
    print("No duplicate item was created.")
    print("=" * 60)


if __name__ == "__main__":
    main()
