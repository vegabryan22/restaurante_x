from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from src.business.services import AdminService, AuthService, CartService, MenuService, OrderService, ProfileService
from src.data.repositories import CategoryRepository, ProductRepository


web_bp = Blueprint("web", __name__)


def web_login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Debes iniciar sesion para continuar.", "error")
            return redirect(url_for("web.login_page"))
        return fn(*args, **kwargs)

    return wrapper


def web_role_required(role_name: str):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if session.get("role") != role_name:
                flash("No tienes permisos para acceder a esta seccion.", "error")
                return redirect(url_for("web.home"))
            return fn(*args, **kwargs)

        return wrapper

    return decorator


@web_bp.get("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("web.login_page"))
    if session.get("role") == "admin":
        return redirect(url_for("web.admin_dashboard"))
    return redirect(url_for("web.menu_page"))


@web_bp.route("/app/register", methods=["GET", "POST"])
def register_page():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not full_name or not email or not password:
            flash("Completa todos los campos.", "error")
            return render_template("auth/register.html")

        try:
            user = AuthService.register(full_name, email, password)
            session["user_id"] = user.id
            session["role"] = user.role.name
            flash("Cuenta creada correctamente.", "success")
            return redirect(url_for("web.menu_page"))
        except ValueError as ex:
            flash(str(ex), "error")

    return render_template("auth/register.html")


@web_bp.route("/app/login", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        try:
            user = AuthService.login(email, password)
            session["user_id"] = user.id
            session["role"] = user.role.name
            flash("Bienvenido.", "success")
            if user.role.name == "admin":
                return redirect(url_for("web.admin_dashboard"))
            return redirect(url_for("web.menu_page"))
        except ValueError as ex:
            flash(str(ex), "error")

    return render_template("auth/login.html")


@web_bp.post("/app/logout")
def logout_page():
    session.clear()
    flash("Sesion cerrada.", "success")
    return redirect(url_for("web.login_page"))


@web_bp.get("/app/menu")
@web_login_required
@web_role_required("cliente")
def menu_page():
    products = MenuService.list_menu()
    categories = MenuService.list_categories()
    return render_template("client/menu.html", products=products, categories=categories)


@web_bp.get("/app/cart")
@web_login_required
@web_role_required("cliente")
def cart_page():
    cart = CartService.get_cart_summary(session["user_id"])
    return render_template("client/cart.html", cart=cart)


@web_bp.post("/app/cart/add")
@web_login_required
@web_role_required("cliente")
def cart_add():
    try:
        product_id = int(request.form.get("product_id", "0"))
        quantity = int(request.form.get("quantity", "1"))
        CartService.add_or_update_item(session["user_id"], product_id, quantity)
        flash("Producto actualizado en carrito.", "success")
    except (ValueError, TypeError) as ex:
        flash(str(ex), "error")

    return redirect(url_for("web.menu_page"))


@web_bp.post("/app/cart/update")
@web_login_required
@web_role_required("cliente")
def cart_update():
    try:
        product_id = int(request.form.get("product_id", "0"))
        quantity = int(request.form.get("quantity", "1"))
        if quantity <= 0:
            CartService.remove_item(session["user_id"], product_id)
        else:
            CartService.add_or_update_item(session["user_id"], product_id, quantity)
        flash("Carrito actualizado.", "success")
    except (ValueError, TypeError) as ex:
        flash(str(ex), "error")

    return redirect(url_for("web.cart_page"))


@web_bp.post("/app/cart/remove")
@web_login_required
@web_role_required("cliente")
def cart_remove():
    try:
        product_id = int(request.form.get("product_id", "0"))
        CartService.remove_item(session["user_id"], product_id)
        flash("Producto eliminado del carrito.", "success")
    except (ValueError, TypeError) as ex:
        flash(str(ex), "error")

    return redirect(url_for("web.cart_page"))


@web_bp.post("/app/checkout")
@web_login_required
@web_role_required("cliente")
def checkout():
    try:
        order = OrderService.create_order(session["user_id"])
        flash(f"Pedido #{order.id} creado exitosamente.", "success")
    except ValueError as ex:
        flash(str(ex), "error")
    return redirect(url_for("web.orders_page"))


@web_bp.get("/app/orders")
@web_login_required
@web_role_required("cliente")
def orders_page():
    orders = OrderService.list_user_orders(session["user_id"])
    return render_template("client/orders.html", orders=orders)


@web_bp.route("/app/profile", methods=["GET", "POST"])
@web_login_required
@web_role_required("cliente")
def profile_page():
    user_id = session["user_id"]
    if request.method == "POST":
        try:
            ProfileService.update_profile(
                user_id=user_id,
                full_name=request.form.get("full_name", ""),
                phone=request.form.get("phone", ""),
                address_line=request.form.get("address_line", ""),
                city=request.form.get("city", ""),
                reference=request.form.get("reference", ""),
            )
            flash("Perfil actualizado correctamente.", "success")
        except ValueError as ex:
            flash(str(ex), "error")
        return redirect(url_for("web.profile_page"))

    profile = ProfileService.get_profile_data(user_id)
    orders = OrderService.list_user_orders(user_id)
    return render_template("client/profile.html", profile=profile, orders=orders)


@web_bp.get("/app/admin")
@web_login_required
@web_role_required("admin")
def admin_dashboard():
    metrics = AdminService.dashboard_metrics()
    orders = OrderService.list_all_orders()[:10]
    return render_template("admin/dashboard.html", metrics=metrics, recent_orders=orders)


@web_bp.route("/app/admin/categories", methods=["GET", "POST"])
@web_login_required
@web_role_required("admin")
def admin_categories():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        if not name:
            flash("Nombre de categoria requerido.", "error")
        else:
            try:
                CategoryRepository.create(name=name, description=description)
                flash("Categoria creada.", "success")
            except Exception:
                flash("No se pudo crear la categoria (puede estar repetida).", "error")

    categories = CategoryRepository.list_all()
    return render_template("admin/categories.html", categories=categories)


@web_bp.route("/app/admin/products", methods=["GET", "POST"])
@web_login_required
@web_role_required("admin")
def admin_products():
    if request.method == "POST":
        try:
            AdminService.create_product(
                category_id=int(request.form.get("category_id", "0")),
                name=request.form.get("name", "").strip(),
                description=request.form.get("description", "").strip(),
                unit_price=float(request.form.get("unit_price", "0")),
            )
            flash("Producto creado.", "success")
        except (ValueError, TypeError) as ex:
            flash(str(ex), "error")

    products = ProductRepository.list_all()
    categories = CategoryRepository.list_all()
    return render_template("admin/products.html", products=products, categories=categories)


@web_bp.post("/app/admin/products/<int:product_id>/toggle")
@web_login_required
@web_role_required("admin")
def admin_toggle_product(product_id: int):
    product = ProductRepository.get_by_id(product_id)
    if not product:
        flash("Producto no encontrado.", "error")
        return redirect(url_for("web.admin_products"))

    try:
        AdminService.update_product(product_id, {"is_active": not product.is_active})
        flash("Estado de producto actualizado.", "success")
    except ValueError as ex:
        flash(str(ex), "error")

    return redirect(url_for("web.admin_products"))


@web_bp.get("/app/admin/orders")
@web_login_required
@web_role_required("admin")
def admin_orders():
    orders = OrderService.list_all_orders()
    return render_template(
        "admin/orders.html",
        orders=orders,
        allowed_statuses=OrderService.ALLOWED_STATUSES,
    )


@web_bp.post("/app/admin/orders/<int:order_id>/status")
@web_login_required
@web_role_required("admin")
def admin_update_order_status(order_id: int):
    new_status = request.form.get("status", "")
    try:
        OrderService.update_status(order_id, new_status)
        flash("Estado de pedido actualizado.", "success")
    except ValueError as ex:
        flash(str(ex), "error")

    return redirect(url_for("web.admin_orders"))
