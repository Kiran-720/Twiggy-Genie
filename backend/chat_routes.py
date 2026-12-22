
import logging
import traceback
import json
import os
import time

from fastapi import HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from agent.agent import chat_with_agent, get_chat_metrics
from backend.main import (
    app,
    get_current_user,
    check_dietary_compatibility,
    restaurant_is_accepting_orders
)
from backend.database import SessionLocal, get_db
from backend.models import User
from backend.order_models import Order
from backend.cart_models import Cart, CartItem
from backend.dish_models import Dish
from backend.restaurant_models import Restaurant


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("twiggy_chat")


# --------------------------------------------------
# REQUEST SCHEMAS
# --------------------------------------------------

class ChatRequest(BaseModel):
    user_token: str = Field(min_length=1)
    message: str = Field(min_length=1, max_length=5000)


class RejectOrderRequest(BaseModel):
    confirmation_id: str = Field(min_length=1)


class UpdateCartItemRequest(BaseModel):
    quantity: int = Field(ge=1, le=50)


# --------------------------------------------------
# CHAT API
# --------------------------------------------------

@app.post("/api/chat")
async def chat(request: ChatRequest):

    started_at = time.perf_counter()
    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.token == request.user_token
        ).first()

        if not user:
            raise HTTPException(
                401,
                detail="Invalid user token. Please create a profile again."
            )

        profile = {
            "diet": user.diet,
            "allergens": user.allergens or [],
            "city": user.city,
            "budget": user.budget,
        }

        enriched_message = (
            "IMPORTANT USER PROFILE (retrieved from the application database):\n"
            + json.dumps(profile, ensure_ascii=False)
            + "\n\n"
            + "Follow this profile for every recommendation and order. "
            + "Never recommend dishes that violate the user's diet or contain "
            + "their listed allergens. Use the profile city unless the user "
            + "explicitly requests another city. Never exceed the profile budget.\n\n"
            + "USER MESSAGE:\n"
            + request.message
        )

        answer = await chat_with_agent(
            user_token=request.user_token,
            message=enriched_message,
        )

        metrics = get_chat_metrics(request.user_token)
        metrics["latency_ms"] = round(
            (time.perf_counter() - started_at) * 1000,
            2
        )
        if metrics.get("usage_available"):
            prompt_tokens = int(
                metrics.get("gemini_prompt_tokens", 0) or 0
            )
            output_tokens = int(
                metrics.get("gemini_output_tokens", 0) or 0
            )

            input_rate = float(
                os.getenv("GEMINI_INPUT_PRICE_PER_MILLION_USD", "0.30")
            )
            output_rate = float(
                os.getenv("GEMINI_OUTPUT_PRICE_PER_MILLION_USD", "2.50")
            )

            estimated_cost = (
                prompt_tokens * input_rate
                + output_tokens * output_rate
            ) / 1_000_000

            metrics["cost_usd"] = round(estimated_cost, 10)
            metrics["cost_status"] = (
                "Estimated using standard paid-tier Gemini 3.5 Flash-Lite "
                "rates; actual billing may differ."
            )
        else:
            metrics["cost_usd"] = None
            metrics["cost_status"] = (
                "Unavailable: Gemini token usage metadata was not returned."
            )

        return {
            "success": True,
            "response": answer,
            "metrics": metrics
        }

    except HTTPException:
        raise

    except Exception:
        logger.error(
            "Twiggy chat processing failed:\n%s",
            traceback.format_exc()
        )

        raise HTTPException(
            500,
            detail="Chat processing failed. Check the backend terminal for details."
        )

    finally:
        db.close()


# --------------------------------------------------
# UPDATE EXISTING CART ITEM QUANTITY
# --------------------------------------------------

@app.put("/api/cart/items/{dish_id}")
def update_cart_item(
    dish_id: str,
    request: UpdateCartItemRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    # Find the authenticated user's active cart.
    cart = db.query(Cart).filter(
        Cart.user_id == user.id,
        Cart.status == "ACTIVE"
    ).first()

    if not cart:
        raise HTTPException(
            404,
            "No active cart found."
        )

    # Find the requested dish in that cart only.
    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == dish_id
    ).first()

    if not cart_item:
        raise HTTPException(
            404,
            "This dish is not present in your active cart."
        )

    dish = db.query(Dish).filter(
        Dish.id == dish_id
    ).first()

    if not dish:
        raise HTTPException(
            404,
            "Dish not found."
        )

    # Recheck dietary and allergen compatibility.
    check_dietary_compatibility(user, dish)

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == dish.restaurant_id
    ).first()

    if not restaurant_is_accepting_orders(restaurant):
        raise HTTPException(
            400,
            "Restaurant is currently closed."
        )

    old_quantity = cart_item.quantity
    new_quantity = request.quantity

    # Calculate the complete cart total with the new quantity.
    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    new_total = sum(
        (
            new_quantity * item.unit_price
            if item.id == cart_item.id
            else item.quantity * item.unit_price
        )
        for item in cart_items
    )

    # Enforce the user's saved budget.
    if new_total > user.budget:
        raise HTTPException(
            400,
            detail={
                "message": "Updated cart would exceed your budget.",
                "budget": user.budget,
                "cart_total": round(new_total, 2)
            }
        )

    # Set the exact quantity, rather than adding to it.
    cart_item.quantity = new_quantity

    db.commit()
    db.refresh(cart_item)

    return {
        "success": True,
        "message": "Cart item quantity updated successfully.",
        "dish_id": dish.id,
        "dish_name": dish.name,
        "old_quantity": old_quantity,
        "quantity": cart_item.quantity,
        "unit_price": cart_item.unit_price,
        "subtotal": round(
            cart_item.quantity * cart_item.unit_price,
            2
        ),
        "cart_total": round(new_total, 2)
    }


# --------------------------------------------------
# REJECT PENDING ORDER PREVIEW
# --------------------------------------------------

@app.post("/api/orders/reject")
def reject_order_preview(
    request: RejectOrderRequest,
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
            "Order preview not found."
        )

    if order.status != "PENDING_CONFIRMATION":
        raise HTTPException(
            400,
            f"Order preview cannot be rejected. Current status: {order.status}"
        )

    order.status = "CANCELLED"

    db.commit()
    db.refresh(order)

    return {
        "success": True,
        "message": "Order preview rejected successfully.",
        "order_id": order.id,
        "status": order.status
    }
