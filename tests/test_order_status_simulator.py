
import time
import httpx

BASE_URL = "http://127.0.0.1:8000"

print("=" * 55)
print("TWIGGY GENIE - ORDER STATUS SIMULATOR TEST")
print("=" * 55)

# Step 1: Create a test user
print("\n1. Creating test user...")

profile = {
    "diet": "veg",
    "allergens": [],
    "city": "Bengaluru",
    "budget": 500
}

response = httpx.post(
    f"{BASE_URL}/api/eval/token",
    json=profile
)
response.raise_for_status()

token = response.json()["token"]
headers = {"Authorization": f"Bearer {token}"}

print("Test user created!")

# Step 2: Add a dish to cart
print("\n2. Adding Rava Upma to cart...")

response = httpx.post(
    f"{BASE_URL}/api/cart/add",
    headers=headers,
    json={"dish_id": "D0009", "quantity": 1}
)
response.raise_for_status()
print("Dish added!")

# Step 3: Preview order
print("\n3. Previewing order...")

response = httpx.post(
    f"{BASE_URL}/api/orders/preview",
    headers=headers
)
response.raise_for_status()

preview = response.json()
confirmation_id = preview["confirmation_id"]

print("Confirmation ID:", confirmation_id)

# Step 4: Place order
print("\n4. Placing order...")

response = httpx.post(
    f"{BASE_URL}/api/orders/place",
    headers=headers,
    json={
        "confirmation_id": confirmation_id,
        "confirm_high_value": False
    }
)
response.raise_for_status()

order = response.json()
order_id = order["order_id"]

print("Order placed!")
print("Order ID:", order_id)
print("Initial status:", order["status"])

# Step 5: Track each status
print("\n5. Testing status progression...")

expected_stages = [
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED"
]

for expected_status in expected_stages:
    while True:
        response = httpx.get(
            f"{BASE_URL}/api/orders/{order_id}",
            headers=headers
        )
        response.raise_for_status()

        current_status = response.json()["status"]

        print("Current status:", current_status)

        if current_status == expected_status:
            print("Verified:", expected_status)
            break

        if expected_stages.index(current_status) > expected_stages.index(expected_status):
            raise Exception(
                f"Skipped expected status: {expected_status}"
            )

        time.sleep(2)

print("\n" + "=" * 55)
print("ALL ORDER STATUS TESTS PASSED!")
print("=" * 55)
