from flask import Blueprint, jsonify, request, session

from src.business.services import CartService, MenuService
from src.common.auth import require_login


shop_bp = Blueprint("shop", __name__)


@shop_bp.get("/menu")
def menu():
    products = MenuService.list_menu()
    return jsonify(
        [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "unit_price": float(p.unit_price),
                "category": p.category.name,
            }
            for p in products
        ]
    )


@shop_bp.get("/categories")
def categories():
    categories_data = MenuService.list_categories()
    return jsonify(
        [{"id": c.id, "name": c.name, "description": c.description} for c in categories_data]
    )


@shop_bp.get("/cart")
@require_login
def get_cart():
    return jsonify(CartService.get_cart_summary(session["user_id"]))


@shop_bp.post("/cart/items")
@require_login
def upsert_cart_item():
    payload = request.get_json() or {}
    try:
        CartService.add_or_update_item(
            user_id=session["user_id"],
            product_id=int(payload.get("product_id", 0)),
            quantity=int(payload.get("quantity", 0)),
        )
        return jsonify(CartService.get_cart_summary(session["user_id"]))
    except (ValueError, TypeError) as ex:
        return jsonify({"error": str(ex)}), 400


@shop_bp.delete("/cart/items/<int:product_id>")
@require_login
def delete_cart_item(product_id: int):
    try:
        CartService.remove_item(session["user_id"], product_id)
        return jsonify(CartService.get_cart_summary(session["user_id"]))
    except ValueError as ex:
        return jsonify({"error": str(ex)}), 404
