from flask import Blueprint, jsonify, request, session

from src.business.services import OrderService
from src.common.auth import require_login, require_role


order_bp = Blueprint("orders", __name__)


@order_bp.post("")
@require_login
def create_order():
    try:
        order = OrderService.create_order(session["user_id"])
        return jsonify({"order_id": order.id, "status": order.status, "total": float(order.total)}), 201
    except ValueError as ex:
        return jsonify({"error": str(ex)}), 400


@order_bp.get("/my-history")
@require_login
def my_history():
    orders = OrderService.list_user_orders(session["user_id"])
    return jsonify(
        [
            {
                "id": o.id,
                "status": o.status,
                "subtotal": float(o.subtotal),
                "taxes": float(o.taxes),
                "total": float(o.total),
                "created_at": o.created_at.isoformat(),
                "details": [
                    {
                        "product": d.product.name,
                        "quantity": d.quantity,
                        "unit_price": float(d.unit_price),
                        "line_total": float(d.line_total),
                    }
                    for d in o.details
                ],
            }
            for o in orders
        ]
    )


@order_bp.patch("/<int:order_id>/status")
@require_login
@require_role("admin")
def update_status(order_id: int):
    payload = request.get_json() or {}
    try:
        order = OrderService.update_status(order_id, payload.get("status", ""))
        return jsonify({"order_id": order.id, "new_status": order.status})
    except ValueError as ex:
        return jsonify({"error": str(ex)}), 400
