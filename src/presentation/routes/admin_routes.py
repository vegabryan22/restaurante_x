from flask import Blueprint, jsonify, request

from src.business.services import AdminService, OrderService
from src.common.auth import require_login, require_role
from src.data.repositories import CategoryRepository, ProductRepository, UserRepository


admin_bp = Blueprint("admin", __name__)


@admin_bp.get("/products")
@require_login
@require_role("admin")
def list_products():
    products = ProductRepository.list_all()
    return jsonify(
        [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "unit_price": float(p.unit_price),
                "is_active": p.is_active,
                "category_id": p.category_id,
                "category": p.category.name,
            }
            for p in products
        ]
    )


@admin_bp.post("/products")
@require_login
@require_role("admin")
def create_product():
    payload = request.get_json() or {}
    try:
        product = AdminService.create_product(
            category_id=int(payload.get("category_id", 0)),
            name=payload.get("name", "").strip(),
            description=payload.get("description", ""),
            unit_price=float(payload.get("unit_price", 0)),
        )
        return jsonify({"id": product.id, "name": product.name}), 201
    except (ValueError, TypeError) as ex:
        return jsonify({"error": str(ex)}), 400


@admin_bp.put("/products/<int:product_id>")
@require_login
@require_role("admin")
def update_product(product_id: int):
    payload = request.get_json() or {}
    try:
        product = AdminService.update_product(product_id, payload)
        return jsonify({"id": product.id, "name": product.name})
    except ValueError as ex:
        return jsonify({"error": str(ex)}), 400


@admin_bp.get("/categories")
@require_login
@require_role("admin")
def list_categories():
    categories = CategoryRepository.list_all()
    return jsonify(
        [{"id": c.id, "name": c.name, "description": c.description} for c in categories]
    )


@admin_bp.post("/categories")
@require_login
@require_role("admin")
def create_category():
    payload = request.get_json() or {}
    name = payload.get("name", "").strip()
    if not name:
        return jsonify({"error": "Nombre requerido"}), 400
    category = CategoryRepository.create(name=name, description=payload.get("description"))
    return jsonify({"id": category.id, "name": category.name}), 201


@admin_bp.get("/users")
@require_login
@require_role("admin")
def list_users():
    from src.entities.models import User

    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify(
        [
            {
                "id": u.id,
                "full_name": u.full_name,
                "email": u.email,
                "role": u.role.name,
                "created_at": u.created_at.isoformat(),
            }
            for u in users
        ]
    )


@admin_bp.get("/orders")
@require_login
@require_role("admin")
def list_orders():
    orders = OrderService.list_all_orders()
    return jsonify(
        [
            {
                "id": o.id,
                "user_id": o.user_id,
                "status": o.status,
                "total": float(o.total),
                "created_at": o.created_at.isoformat(),
            }
            for o in orders
        ]
    )


@admin_bp.get("/metrics")
@require_login
@require_role("admin")
def metrics():
    return jsonify(AdminService.dashboard_metrics())
