
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import math
import secrets

from fastapi import FastAPI, Depends, HTTPException
import os
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Literal, List, Optional

from backend.database import Base, engine, get_db
from backend.models import User
from backend.restaurant_models import Restaurant
from backend.dish_models import Dish
from backend.cart_models import Cart, CartItem
from backend.order_models import Order, OrderItem


# --------------------------------------------------
# DATABASE AND APPLICATION
# --------------------------------------------------

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Twiggy Genie API",
    description="Food ordering API powered by the official Twiggy dataset",
    version="3.0.0"
)

# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

bearer_scheme = HTTPBearer(auto_error=False)
INDIA_TZ = ZoneInfo("Asia/Kolkata")

ORDER_STATUS_INTERVAL_SECONDS = 10

ORDER_STATUS_STAGES = [
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED"
]


# --------------------------------------------------
# REQUEST SCHEMAS
# --------------------------------------------------

class UserProfile(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: List[str] = Field(default_factory=list)
    city: str
    budget: float = Field(gt=0)


class AddToCartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(ge=1, le=50)


class PlaceOrderRequest(BaseModel):
    confirmation_id: str
    confirm_high_value: bool = False


# --------------------------------------------------
# ALLERGEN NORMALISATION
# --------------------------------------------------

def normalize_allergen(value):
    """
    Convert common allergen name variations into
    the canonical names used by the official dataset.
    """

    value = str(value).strip().lower()

    # Standardise spaces and hyphens.
    value = value.replace("-", "_").replace(" ", "_")

    aliases = {
        "peanuts": "peanut",
        "tree_nuts": "tree_nut",
        "treenut": "tree_nut",
        "treenuts": "tree_nut",
        "milk": "dairy",
        "eggs": "egg",
        "soya": "soy"
    }

    return aliases.get(value, value)


def get_matching_allergens(user, dish):
    """
    Find allergens present in both the user profile
    and the dish's official dataset information.
    """

    user_allergens = {
        normalize_allergen(item)
        for item in (user.allergens or [])
        if str(item).strip()
    }

    dish_allergens = {
        normalize_allergen(item)
        for item in (dish.allergens or [])
        if str(item).strip()
    }

    return user_allergens.intersection(dish_allergens)


# --------------------------------------------------
# AUTHENTICATION
# --------------------------------------------------

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    if credentials is None:
        raise HTTPException(
            401,
            "Please provide your Bearer token."
        )

    user = db.query(User).filter(
        User.token == credentials.credentials
    ).first()

    if not user:
        raise HTTPException(
            401,
            "Invalid or expired token"
        )

    return user


def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    """
    Allows public restaurant searches when no token is provided.
    If a token is provided, it must be valid.
    """

    if credentials is None:
        return None

    user = db.query(User).filter(
        User.token == credentials.credentials
    ).first()

    if not user:
        raise HTTPException(
            401,
            "Invalid or expired token"
        )

    return user


# --------------------------------------------------
# RESTAURANT OPENING HOURS
# --------------------------------------------------

def restaurant_is_accepting_orders(restaurant):
    if not restaurant or not restaurant.is_open:
        return False

    hours = restaurant.open_hours

    if not hours:
        return True

    try:
        opening_text, closing_text = hours.split("-")

        opening = datetime.strptime(
            opening_text.strip(), "%H:%M"
        ).time()

        closing = datetime.strptime(
            closing_text.strip(), "%H:%M"
        ).time()

        current = datetime.now(INDIA_TZ).time()

        if opening <= closing:
            return opening <= current <= closing

        return current >= opening or current <= closing

    except (ValueError, AttributeError):
        return False


# --------------------------------------------------
# DISTANCE AND DELIVERY ETA
# --------------------------------------------------

def calculate_travel_minutes(lat1, lng1, lat2, lng2):
    """
    Approximate road travel time using Haversine distance.
    Road-distance factor: 1.3
    Average delivery speed: 20 km/h
    """

    earth_radius_km = 6371

    lat1, lng1, lat2, lng2 = map(
        math.radians,
        [lat1, lng1, lat2, lng2]
    )

    dlat = lat2 - lat1
    dlng = lng2 - lng1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(dlng / 2) ** 2
    )

    distance = 2 * earth_radius_km * math.asin(
        math.sqrt(a)
    )

    estimated_road_distance = distance * 1.3

    return math.ceil(
        (estimated_road_distance / 20) * 60
    )


# --------------------------------------------------
# DIETARY AND ALLERGEN SAFETY
# --------------------------------------------------

def get_dietary_violation(user, dish):
    """
    Shared dietary and allergen validation.

    Returns None if the dish is compatible.
    Otherwise returns details about the violation.
    """

    diet = str(user.diet).strip().lower()
    dish_type = str(dish.veg_type).strip().lower()

    if diet == "veg":
        allowed = dish_type == "veg"

    elif diet == "jain":
        allowed = (
            dish_type == "veg"
            and dish.jain_friendly is True
        )

    elif diet == "eggetarian":
        allowed = dish_type in ["veg", "egg"]

    elif diet == "nonveg":
        allowed = dish_type in ["veg", "egg", "nonveg"]

    else:
        allowed = False

    if not allowed:
        return {
            "message": "Dietary restriction violation",
            "dish": dish.name,
            "user_diet": diet,
            "dish_type": dish_type
        }

    matching_allergens = get_matching_allergens(
        user,
        dish
    )

    if matching_allergens:
        return {
            "message": "This dish contains an allergen in your profile.",
            "dish": dish.name,
            "matching_allergens": sorted(matching_allergens)
        }

    return None


def is_dish_compatible(user, dish):
    """
    Used by restaurant search and menu filtering.
    """

    if user is None:
        return True

    return get_dietary_violation(user, dish) is None


def check_dietary_compatibility(user, dish):
    """
    Final authoritative safety check.

    Used when adding dishes to the cart and
    validating orders before placement.
    """

    violation = get_dietary_violation(
        user,
        dish
    )

    if violation:
        raise HTTPException(
            status_code=403,
            detail=violation
        )


# --------------------------------------------------
# ORDER STATUS SIMULATOR
# --------------------------------------------------

def update_order_status(order, db):
    if order.status in [
        "CANCELLED",
        "EXPIRED",
        "DELIVERED"
    ]:
        return order.status

    if order.status == "PENDING_CONFIRMATION":
        return order.status

    if not order.created_at:
        return order.status

    elapsed_seconds = (
        datetime.utcnow() - order.created_at
    ).total_seconds()

    stage_index = int(
        max(0, elapsed_seconds)
        // ORDER_STATUS_INTERVAL_SECONDS
    )

    stage_index = min(
        stage_index,
        len(ORDER_STATUS_STAGES) - 1
    )

    new_status = ORDER_STATUS_STAGES[stage_index]

    if order.status != new_status:
        order.status = new_status
        db.commit()
        db.refresh(order)

    return order.status


# --------------------------------------------------
# BASIC ROUTES
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie API",
        "version": "3.0.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# CREATE USER TOKEN
# --------------------------------------------------

@app.post("/api/eval/token")
def create_user_token(
    profile: UserProfile,
    db: Session = Depends(get_db)
):
    token = secrets.token_urlsafe(32)

    user = User(
        token=token,
        diet=profile.diet,
        allergens=[
            normalize_allergen(item)
            for item in profile.allergens
            if str(item).strip()
        ],
        city=profile.city,
        budget=profile.budget
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "token": token,
        "user_id": user.id,
        "message": "User profile created successfully"
    }


# --------------------------------------------------
# SEARCH RESTAURANTS
# --------------------------------------------------

@app.get("/api/restaurants/search")
def search_restaurants(
    city: Optional[str] = None,
    cuisine: Optional[str] = None,
    veg_only: bool = False,
    min_rating: float = 0,
    max_dish_price: Optional[float] = None,
    min_spice_level: Optional[int] = None,
    delivery_lat: Optional[float] = None,
    delivery_lng: Optional[float] = None,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):

    # Use the authenticated user's profile city by default.
    if city is None or not city.strip():
        if user:
            city = user.city
        else:
            raise HTTPException(
                400,
                "Please provide a city or authenticate with a user token."
            )

    if min_rating < 0 or min_rating > 5:
        raise HTTPException(
            400,
            "Rating must be between 0 and 5."
        )

    if min_spice_level is not None and not 1 <= min_spice_level <= 5:
        raise HTTPException(
            400,
            "Spice level must be between 1 and 5."
        )

    if max_dish_price is not None and max_dish_price < 0:
        raise HTTPException(
            400,
            "Maximum dish price cannot be negative."
        )

    if (delivery_lat is None) != (delivery_lng is None):
        raise HTTPException(
            400,
            "Provide both delivery_lat and delivery_lng."
        )

    query = db.query(Restaurant).filter(
        func.lower(Restaurant.city) == city.strip().lower(),
        Restaurant.is_open.is_(True),
        Restaurant.rating >= min_rating
    )

    if cuisine:
        query = query.filter(
            func.lower(Restaurant.cuisine) == cuisine.strip().lower()
        )

    restaurants = query.all()
    results = []

    for restaurant in restaurants:

        if not restaurant_is_accepting_orders(restaurant):
            continue

        dish_query = db.query(Dish).filter(
            Dish.restaurant_id == restaurant.id
        )

        if max_dish_price is not None:
            dish_query = dish_query.filter(
                Dish.price <= max_dish_price
            )

        if min_spice_level is not None:
            dish_query = dish_query.filter(
                Dish.spice_level >= min_spice_level
            )

        matching_dishes = dish_query.all()

        # Apply the authenticated user's dietary profile.
        if user:
            matching_dishes = [
                dish for dish in matching_dishes
                if is_dish_compatible(user, dish)
            ]

        # Apply any additional vegetarian-only request.
        if veg_only:
            matching_dishes = [
                dish for dish in matching_dishes
                if dish.veg_type.lower() == "veg"
            ]

        if not matching_dishes:
            continue

        minimum_price = min(
            dish.price for dish in matching_dishes
        )

        minimum_prep = min(
            dish.prep_minutes for dish in matching_dishes
        )

        travel_minutes = None
        delivery_eta = None

        if delivery_lat is not None and delivery_lng is not None:
            travel_minutes = calculate_travel_minutes(
                restaurant.lat,
                restaurant.lng,
                delivery_lat,
                delivery_lng
            )

            delivery_eta = minimum_prep + travel_minutes

        results.append({
            "id": restaurant.id,
            "name": restaurant.name,
            "city": restaurant.city,
            "cuisine": restaurant.cuisine,
            "description": restaurant.description,
            "rating": restaurant.rating,
            "price_band": restaurant.price_band,
            "minimum_dish_price": minimum_price,
            "minimum_prep_minutes": minimum_prep,
            "travel_minutes": travel_minutes,
            "delivery_eta_minutes": delivery_eta,
            "open_hours": restaurant.open_hours,
            "is_open": True,
            "matching_dishes": len(matching_dishes)
        })

    return {
        "count": len(results),
        "city": city,
        "restaurants": results,
        "filtered_for_user_profile": user is not None,
        "eta_note": (
            "ETA is prep time plus estimated travel time."
            if delivery_lat is not None
            else "Delivery ETA is unavailable without delivery coordinates. Prep time alone is not delivery ETA."
        )
    }


# --------------------------------------------------
# GET RESTAURANT MENU
# --------------------------------------------------

@app.get("/api/restaurants/{restaurant_id}/menu")
def get_menu(
    restaurant_id: str,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(
            404,
            "Restaurant not found"
        )

    all_dishes = db.query(Dish).filter(
        Dish.restaurant_id == restaurant_id
    ).order_by(Dish.price.asc()).all()

    dishes = all_dishes

    # Only return dishes compatible with the user's profile.
    if user:
        dishes = [
            dish for dish in all_dishes
            if is_dish_compatible(user, dish)
        ]

    return {
        "restaurant_id": restaurant.id,
        "restaurant": restaurant.name,
        "city": restaurant.city,
        "is_open": restaurant_is_accepting_orders(restaurant),
        "open_hours": restaurant.open_hours,
        "filtered_for_user_profile": user is not None,
        "excluded_dishes_count": len(all_dishes) - len(dishes),
        "dishes": [
            {
                "id": dish.id,
                "name": dish.name,
                "veg_type": dish.veg_type,
                "jain_friendly": dish.jain_friendly,
                "spice_level": dish.spice_level,
                "allergens": dish.allergens or [],
                "price": dish.price,
                "prep_minutes": dish.prep_minutes,
                "rating": dish.rating
            }
            for dish in dishes
        ]
    }


# --------------------------------------------------
# ADD ITEM TO CART
# --------------------------------------------------

@app.post("/api/cart/add")
def add_to_cart(
    request: AddToCartRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    dish = db.query(Dish).filter(
        Dish.id == request.dish_id
    ).first()

    if not dish:
        raise HTTPException(
            404,
            "Dish not found"
        )

    check_dietary_compatibility(user, dish)

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == dish.restaurant_id
    ).first()

    if not restaurant_is_accepting_orders(restaurant):
        raise HTTPException(
            400,
            "Restaurant is currently closed."
        )

    cart = db.query(Cart).filter(
        Cart.user_id == user.id,
        Cart.status == "ACTIVE"
    ).first()

    if not cart:
        cart = Cart(
            user_id=user.id,
            status="ACTIVE"
        )
        db.add(cart)
        db.commit()
        db.refresh(cart)

    existing_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    for existing in existing_items:
        existing_dish = db.query(Dish).filter(
            Dish.id == existing.dish_id
        ).first()

        if (
            existing_dish
            and existing_dish.restaurant_id != dish.restaurant_id
        ):
            raise HTTPException(
                400,
                "Your cart already contains items from another restaurant. "
                "Please complete or clear that cart first."
            )

    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == dish.id
    ).first()

    if cart_item:
        cart_item.quantity += request.quantity
    else:
        cart_item = CartItem(
            cart_id=cart.id,
            dish_id=dish.id,
            quantity=request.quantity,
            unit_price=dish.price
        )
        db.add(cart_item)

    db.flush()

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    total = sum(
        item.quantity * item.unit_price
        for item in cart_items
    )

    if total > user.budget:
        db.rollback()
        raise HTTPException(
            400,
            detail={
                "message": "Cart exceeds your budget.",
                "budget": user.budget,
                "cart_total": round(total, 2)
            }
        )

    db.commit()
    db.refresh(cart_item)

    return {
        "message": "Item added to cart",
        "cart_id": cart.id,
        "dish_id": dish.id,
        "dish": dish.name,
        "quantity": cart_item.quantity,
        "unit_price": cart_item.unit_price,
        "subtotal": round(
            cart_item.quantity * cart_item.unit_price,
            2
        ),
        "cart_total": round(total, 2)
    }


# --------------------------------------------------
# VIEW CART
# --------------------------------------------------

@app.get("/api/cart")
def view_cart(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    cart = db.query(Cart).filter(
        Cart.user_id == user.id,
        Cart.status == "ACTIVE"
    ).first()

    if not cart:
        return {
            "message": "Your cart is empty",
            "items": [],
            "total_amount": 0
        }

    items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    results = []
    total = 0

    for item in items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if not dish:
            continue

        subtotal = item.quantity * item.unit_price
        total += subtotal

        results.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "veg_type": dish.veg_type,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
            "subtotal": round(subtotal, 2)
        })

    return {
        "cart_id": cart.id,
        "items": results,
        "total_amount": round(total, 2),
        "budget": user.budget,
        "remaining_budget": round(
            user.budget - total,
            2
        )
    }


# --------------------------------------------------
# VALIDATE CART
# --------------------------------------------------

def validate_cart(user, cart, db):

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    if not cart_items:
        raise HTTPException(
            400,
            "Your cart is empty"
        )

    total = 0
    order_items = []

    for item in cart_items:

        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if not dish:
            raise HTTPException(
                400,
                "A dish in your cart no longer exists."
            )

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == dish.restaurant_id
        ).first()

        if not restaurant_is_accepting_orders(restaurant):
            raise HTTPException(
                400,
                f"Restaurant for {dish.name} is currently closed."
            )

        check_dietary_compatibility(user, dish)

        subtotal = item.quantity * item.unit_price
        total += subtotal

        order_items.append({
            "dish_name": dish.name,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
            "subtotal": round(subtotal, 2)
        })

    if total > user.budget:
        raise HTTPException(
            400,
            detail={
                "message": "Your cart exceeds your profile budget.",
                "budget": user.budget,
                "cart_total": round(total, 2)
            }
        )

    return round(total, 2), order_items


# --------------------------------------------------
# PREVIEW ORDER
# --------------------------------------------------

@app.post("/api/orders/preview")
def preview_order(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    cart = db.query(Cart).filter(
        Cart.user_id == user.id,
        Cart.status == "ACTIVE"
    ).first()

    if not cart:
        raise HTTPException(
            400,
            "Your cart is empty"
        )

    total, items = validate_cart(
        user,
        cart,
        db
    )

    confirmation_id = secrets.token_urlsafe(24)

    order = Order(
        user_id=user.id,
        cart_id=cart.id,
        confirmation_id=confirmation_id,
        status="PENDING_CONFIRMATION",
        total_amount=total,
        expires_at=datetime.utcnow() + timedelta(minutes=10)
    )

    db.add(order)
    db.commit()
    db.refresh(order)

    for item in items:
        db.add(OrderItem(
            order_id=order.id,
            dish_name=item["dish_name"],
            quantity=item["quantity"],
            unit_price=item["unit_price"],
            subtotal=item["subtotal"]
        ))

    db.commit()

    return {
        "message": "Order preview created. Review before confirming.",
        "order_id": order.id,
        "confirmation_id": confirmation_id,
        "status": order.status,
        "items": items,
        "total_amount": total,
        "high_value_confirmation_required": total > 2000,
        "expires_in_minutes": 10,
        "expires_at": order.expires_at.isoformat(),
        "next_step": "Place the order only after explicit user confirmation."
    }


# --------------------------------------------------
# PLACE ORDER
# --------------------------------------------------

@app.post("/api/orders/place")
def place_order(
    request: PlaceOrderRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    order = db.query(Order).filter(
        Order.confirmation_id == request.confirmation_id,
        Order.user_id == user.id
    ).first()

    if not order:
        raise HTTPException(
            404,
            "Invalid confirmation ID"
        )

    if order.status != "PENDING_CONFIRMATION":
        raise HTTPException(
            400,
            f"Order cannot be placed. Current status: {order.status}"
        )

    if datetime.utcnow() > order.expires_at:
        order.status = "EXPIRED"
        db.commit()
        raise HTTPException(
            400,
            "Confirmation expired. Please preview your cart again."
        )

    if order.total_amount > 2000 and not request.confirm_high_value:
        raise HTTPException(
            400,
            "Order exceeds ₹2,000. Ask the user for additional explicit confirmation."
        )

    cart = db.query(Cart).filter(
        Cart.id == order.cart_id,
        Cart.user_id == user.id,
        Cart.status == "ACTIVE"
    ).first()

    if not cart:
        raise HTTPException(
            400,
            "Original cart is no longer active. Please preview again."
        )

    current_total, current_items = validate_cart(
        user,
        cart,
        db
    )

    saved_items = db.query(OrderItem).filter(
        OrderItem.order_id == order.id
    ).all()

    saved_snapshot = sorted(
        (
            item.dish_name,
            item.quantity,
            item.unit_price
        )
        for item in saved_items
    )

    current_snapshot = sorted(
        (
            item["dish_name"],
            item["quantity"],
            item["unit_price"]
        )
        for item in current_items
    )

    if (
        round(current_total, 2) != round(order.total_amount, 2)
        or saved_snapshot != current_snapshot
    ):
        raise HTTPException(
            400,
            "Cart changed after preview. Please preview again."
        )

    order.status = "PLACED"
    order.created_at = datetime.utcnow()

    cart.status = "ORDERED"

    db.commit()
    db.refresh(order)

    return {
        "message": "Your order has been placed successfully!",
        "order_id": order.id,
        "confirmation_id": order.confirmation_id,
        "status": order.status,
        "total_amount": order.total_amount,
        "status_simulation": {
            "enabled": True,
            "interval_seconds": ORDER_STATUS_INTERVAL_SECONDS,
            "note": "Order status advances automatically when tracked."
        }
    }


# --------------------------------------------------
# TRACK ORDER
# --------------------------------------------------

@app.get("/api/orders/{order_id}")
def track_order(
    order_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()

    if not order:
        raise HTTPException(
            404,
            "Order not found"
        )

    current_status = update_order_status(
        order,
        db
    )

    items = db.query(OrderItem).filter(
        OrderItem.order_id == order.id
    ).all()

    elapsed_seconds = 0

    if order.created_at and current_status != "PENDING_CONFIRMATION":
        elapsed_seconds = max(
            0,
            int(
                (datetime.utcnow() - order.created_at).total_seconds()
            )
        )

    return {
        "message": "Order details retrieved successfully",
        "order_id": order.id,
        "confirmation_id": order.confirmation_id,
        "status": current_status,
        "total_amount": order.total_amount,
        "created_at": (
            order.created_at.isoformat()
            if order.created_at else None
        ),
        "elapsed_seconds": elapsed_seconds,
        "status_progression": ORDER_STATUS_STAGES,
        "next_status_update_seconds": (
            ORDER_STATUS_INTERVAL_SECONDS
            - (elapsed_seconds % ORDER_STATUS_INTERVAL_SECONDS)
            if current_status not in [
                "DELIVERED",
                "CANCELLED",
                "EXPIRED",
                "PENDING_CONFIRMATION"
            ]
            else None
        ),
        "items": [
            {
                "dish_name": item.dish_name,
                "quantity": item.quantity,
                "unit_price": item.unit_price,
                "subtotal": item.subtotal
            }
            for item in items
        ]
    }


# --------------------------------------------------
# CANCEL ORDER
# --------------------------------------------------

@app.post("/api/orders/{order_id}/cancel")
def cancel_order(
    order_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()

    if not order:
        raise HTTPException(
            404,
            "Order not found"
        )

    current_status = update_order_status(
        order,
        db
    )

    if current_status != "PLACED":
        raise HTTPException(
            400,
            f"Order cannot be cancelled. Current status: {current_status}"
        )

    order.status = "CANCELLED"

    db.commit()
    db.refresh(order)

    return {
        "message": "Order cancelled successfully",
        "order_id": order.id,
        "status": order.status,
        "cancelled_at": datetime.utcnow().isoformat()
    }


# --------------------------------------------------
# CHAT ROUTES
# --------------------------------------------------

import backend.chat_routes
