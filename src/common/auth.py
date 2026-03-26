from functools import wraps

from flask import jsonify, session


class AuthError(Exception):
    pass


def require_login(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Debes iniciar sesion"}), 401
        return fn(*args, **kwargs)

    return wrapper


def require_role(role_name):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if session.get("role") != role_name:
                return jsonify({"error": "Acceso denegado"}), 403
            return fn(*args, **kwargs)

        return wrapper

    return decorator
