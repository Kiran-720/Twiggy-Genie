import json
import os
from pathlib import Path

from dotenv import load_dotenv

from backend.database import Base, engine, SessionLocal
from backend import models
from backend import restaurant_models
from backend import dish_models

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

DATASET_DIR = Path(
    os.getenv("DATASET_DIR", str(BASE_DIR / "data"))
).expanduser().resolve()


def load_json(filename):
    file_path = DATASET_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset file not found: {file_path}\n"
            "Set DATASET_DIR in your .env file to the folder "
            "containing restaurants.json and dishes.json."
        )

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def import_dataset():
    print("Loading Twiggy Genie dataset...")
    print(f"Dataset location: {DATASET_DIR}")

    restaurants_data = load_json("restaurants.json")
    dishes_data = load_json("dishes.json")

    if isinstance(restaurants_data, dict):
        restaurants_data = restaurants_data.get("restaurants", [])

    if isinstance(dishes_data, dict):
        dishes_data = dishes_data.get("dishes", [])

    print(f"Restaurants found: {len(restaurants_data)}")
    print(f"Dishes found: {len(dishes_data)}")

    if len(restaurants_data) != 120:
        raise ValueError("Expected 120 restaurants. Check the dataset.")

    if len(dishes_data) != 3000:
        raise ValueError("Expected 3000 dishes. Check the dataset.")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        for item in restaurants_data:
            restaurant = db.query(
                restaurant_models.Restaurant
            ).filter_by(id=str(item["id"])).first()

            if restaurant is None:
                restaurant = restaurant_models.Restaurant(
                    id=str(item["id"])
                )
                db.add(restaurant)

            restaurant.name = item["name"]
            restaurant.city = item["city"]
            restaurant.cuisine = item["cuisine"]
            restaurant.description = item.get("description", "")
            restaurant.lat = float(item["lat"])
            restaurant.lng = float(item["lng"])
            restaurant.rating = float(item.get("rating", 0))
            restaurant.open_hours = item.get("open_hours", "")
            restaurant.is_open = bool(item.get("is_open", True))
            restaurant.price_band = int(item.get("price_band", 1))

        db.commit()
        print("Restaurant import completed!")

        for item in dishes_data:
            dish = db.query(
                dish_models.Dish
            ).filter_by(id=str(item["id"])).first()

            if dish is None:
                dish = dish_models.Dish(id=str(item["id"]))
                db.add(dish)

            allergens = item.get("allergens", [])

            if isinstance(allergens, str):
                allergens = [
                    value.strip()
                    for value in allergens.split(";")
                    if value.strip()
                ]

            dish.restaurant_id = str(item["restaurant_id"])
            dish.name = item["name"]
            dish.veg_type = item["veg_type"].lower()
            dish.jain_friendly = bool(item.get("jain_friendly", False))
            dish.spice_level = int(item.get("spice_level", 1))
            dish.allergens = allergens
            dish.price = float(item["price"])
            dish.prep_minutes = int(item.get("prep_minutes", 0))
            dish.rating = float(item.get("rating", 0))

        db.commit()
        print("Dish import completed!")

        restaurant_count = db.query(
            restaurant_models.Restaurant
        ).count()

        dish_count = db.query(
            dish_models.Dish
        ).count()

        print("\n========== IMPORT SUMMARY ==========")
        print(f"Restaurants in database: {restaurant_count}")
        print(f"Dishes in database: {dish_count}")
        print("====================================")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    import_dataset()
