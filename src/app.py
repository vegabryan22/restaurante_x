import os

from flask import Flask, jsonify

from src.config import Config
from src.data.repositories import RoleRepository, UserRepository
from src.extensions import bcrypt, db
from src.presentation.routes.admin_routes import admin_bp
from src.presentation.routes.auth_routes import auth_bp
from src.presentation.routes.order_routes import order_bp
from src.presentation.routes.shop_routes import shop_bp
from src.presentation.routes.web_routes import web_bp


def create_app(test_config: dict | None = None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    bcrypt.init_app(app)

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(shop_bp, url_prefix="/api/shop")
    app.register_blueprint(order_bp, url_prefix="/api/orders")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(web_bp)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    with app.app_context():
        db.create_all()
        RoleRepository.ensure_defaults()
        if not app.config.get("TESTING"):
            _ensure_default_admin()

    return app


def _ensure_default_admin():
    default_email = os.getenv("DEFAULT_ADMIN_EMAIL", "admin@restaurantex.local")
    default_password = os.getenv("DEFAULT_ADMIN_PASSWORD", "Admin123!")
    default_name = os.getenv("DEFAULT_ADMIN_NAME", "Administrador General")

    if UserRepository.get_by_email(default_email):
        return

    role = RoleRepository.get_by_name("admin")
    if not role:
        return

    password_hash = bcrypt.generate_password_hash(default_password).decode("utf-8")
    UserRepository.create(
        full_name=default_name,
        email=default_email,
        password_hash=password_hash,
        role_id=role.id,
    )
