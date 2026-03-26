from flask import Blueprint, jsonify, request, session

from src.business.services import AuthService


auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    payload = request.get_json() or {}
    required = ["full_name", "email", "password"]
    if not all(payload.get(k) for k in required):
        return jsonify({"error": "Campos obligatorios incompletos"}), 400

    try:
        user = AuthService.register(
            full_name=payload["full_name"],
            email=payload["email"].strip().lower(),
            password=payload["password"],
            role_name=payload.get("role", "cliente"),
        )
        return (
            jsonify(
                {
                    "id": user.id,
                    "full_name": user.full_name,
                    "email": user.email,
                    "role": user.role.name,
                }
            ),
            201,
        )
    except ValueError as ex:
        return jsonify({"error": str(ex)}), 400


@auth_bp.post("/login")
def login():
    payload = request.get_json() or {}
    try:
        user = AuthService.login(payload.get("email", "").strip().lower(), payload.get("password", ""))
        session["user_id"] = user.id
        session["role"] = user.role.name
        return jsonify({"message": "Login exitoso", "user_id": user.id, "role": user.role.name})
    except ValueError as ex:
        return jsonify({"error": str(ex)}), 401


@auth_bp.post("/logout")
def logout():
    session.clear()
    return jsonify({"message": "Sesion cerrada"})
