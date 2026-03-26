from decimal import Decimal

from src.data.repositories import (
    CartRepository,
    CategoryRepository,
    OrderRepository,
    ProductRepository,
    RoleRepository,
    UserRepository,
    UserProfileRepository,
)
from src.entities.models import Order, OrderDetail
from src.extensions import bcrypt, db


class AuthService:
    @staticmethod
    def register(full_name: str, email: str, password: str, role_name: str = "cliente"):
        if UserRepository.get_by_email(email):
            raise ValueError("El correo ya esta registrado")

        role = RoleRepository.get_by_name(role_name)
        if not role:
            raise ValueError("Rol invalido")

        password_hash = bcrypt.generate_password_hash(password).decode("utf-8")
        return UserRepository.create(full_name, email, password_hash, role.id)

    @staticmethod
    def login(email: str, password: str):
        user = UserRepository.get_by_email(email)
        if not user or not bcrypt.check_password_hash(user.password_hash, password):
            raise ValueError("Credenciales invalidas")
        return user


class MenuService:
    @staticmethod
    def list_menu():
        return ProductRepository.list_active()

    @staticmethod
    def list_categories():
        return CategoryRepository.list_all()


class CartService:
    TAX_RATE = Decimal("0.13")

    @staticmethod
    def add_or_update_item(user_id: int, product_id: int, quantity: int):
        if quantity <= 0:
            raise ValueError("La cantidad debe ser mayor a cero")

        product = ProductRepository.get_by_id(product_id)
        if not product or not product.is_active:
            raise ValueError("Producto no disponible")

        return CartRepository.upsert(user_id, product_id, quantity)

    @staticmethod
    def remove_item(user_id: int, product_id: int):
        item = CartRepository.get_item(user_id, product_id)
        if not item:
            raise ValueError("Producto no existe en carrito")
        CartRepository.delete(item)

    @staticmethod
    def get_cart_summary(user_id: int):
        items = CartRepository.list_by_user(user_id)
        subtotal = Decimal("0.00")
        rows = []
        for item in items:
            line_total = Decimal(item.product.unit_price) * item.quantity
            subtotal += line_total
            rows.append(
                {
                    "product_id": item.product_id,
                    "name": item.product.name,
                    "unit_price": float(item.product.unit_price),
                    "quantity": item.quantity,
                    "line_total": float(line_total),
                }
            )

        taxes = (subtotal * CartService.TAX_RATE).quantize(Decimal("0.01"))
        total = (subtotal + taxes).quantize(Decimal("0.01"))
        return {
            "items": rows,
            "subtotal": float(subtotal.quantize(Decimal("0.01"))),
            "taxes": float(taxes),
            "total": float(total),
        }


class OrderService:
    ALLOWED_STATUSES = ["pendiente", "en_preparacion", "en_camino", "entregado"]

    @staticmethod
    def create_order(user_id: int):
        cart = CartService.get_cart_summary(user_id)
        if not cart["items"]:
            raise ValueError("El carrito esta vacio")

        order = Order(
            user_id=user_id,
            status="pendiente",
            subtotal=cart["subtotal"],
            taxes=cart["taxes"],
            total=cart["total"],
        )
        db.session.add(order)
        db.session.flush()

        for item in cart["items"]:
            detail = OrderDetail(
                order_id=order.id,
                product_id=item["product_id"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                line_total=item["line_total"],
            )
            db.session.add(detail)

        CartRepository.clear(user_id)
        db.session.commit()
        return order

    @staticmethod
    def list_user_orders(user_id: int):
        return OrderRepository.list_by_user(user_id)

    @staticmethod
    def list_all_orders():
        return OrderRepository.list_all()

    @staticmethod
    def update_status(order_id: int, new_status: str):
        if new_status not in OrderService.ALLOWED_STATUSES:
            raise ValueError("Estado invalido")

        order = OrderRepository.get_by_id(order_id)
        if not order:
            raise ValueError("Pedido no encontrado")

        order.status = new_status
        OrderRepository.commit()
        return order


class AdminService:
    @staticmethod
    def create_product(category_id: int, name: str, description: str, unit_price: float):
        category = CategoryRepository.get_by_id(category_id)
        if not category:
            raise ValueError("Categoria no encontrada")
        if unit_price <= 0:
            raise ValueError("Precio invalido")
        return ProductRepository.create(category_id, name, description, unit_price)

    @staticmethod
    def update_product(product_id: int, payload: dict):
        product = ProductRepository.get_by_id(product_id)
        if not product:
            raise ValueError("Producto no encontrado")

        for attr in ["name", "description", "is_active"]:
            if attr in payload:
                setattr(product, attr, payload[attr])

        if "unit_price" in payload:
            if float(payload["unit_price"]) <= 0:
                raise ValueError("Precio invalido")
            product.unit_price = payload["unit_price"]

        if "category_id" in payload:
            category = CategoryRepository.get_by_id(payload["category_id"])
            if not category:
                raise ValueError("Categoria no encontrada")
            product.category_id = payload["category_id"]

        return ProductRepository.update(product)

    @staticmethod
    def dashboard_metrics():
        orders = OrderRepository.list_all()
        total_sales = sum(float(o.total) for o in orders if o.status == "entregado")
        daily_orders = {}
        for order in orders:
            key = order.created_at.strftime("%Y-%m-%d")
            daily_orders[key] = daily_orders.get(key, 0) + 1
        return {"total_sales": round(total_sales, 2), "daily_orders": daily_orders}


class ProfileService:
    @staticmethod
    def get_profile_data(user_id: int):
        user = UserRepository.get_by_id(user_id)
        if not user:
            raise ValueError("Usuario no encontrado")
        profile = UserProfileRepository.get_by_user_id(user_id)
        return {
            "full_name": user.full_name,
            "email": user.email,
            "phone": profile.phone if profile else "",
            "address_line": profile.address_line if profile else "",
            "city": profile.city if profile else "",
            "reference": profile.reference if profile else "",
        }

    @staticmethod
    def update_profile(user_id: int, full_name: str, phone: str, address_line: str, city: str, reference: str):
        user = UserRepository.get_by_id(user_id)
        if not user:
            raise ValueError("Usuario no encontrado")
        if not full_name.strip():
            raise ValueError("Nombre completo requerido")

        user.full_name = full_name.strip()
        UserRepository.update(user)

        UserProfileRepository.upsert(
            user_id=user_id,
            phone=phone.strip() or None,
            address_line=address_line.strip() or None,
            city=city.strip() or None,
            reference=reference.strip() or None,
        )
