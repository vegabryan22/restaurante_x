from typing import Optional

from src.entities.models import CartItem, Category, Order, Product, Role, User, UserProfile
from src.extensions import db


class UserRepository:
    @staticmethod
    def get_by_email(email: str) -> Optional[User]:
        return User.query.filter_by(email=email).first()

    @staticmethod
    def get_by_id(user_id: int) -> Optional[User]:
        return db.session.get(User, user_id)

    @staticmethod
    def create(full_name: str, email: str, password_hash: str, role_id: int) -> User:
        user = User(full_name=full_name, email=email, password_hash=password_hash, role_id=role_id)
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def update(user: User) -> User:
        db.session.commit()
        return user


class UserProfileRepository:
    @staticmethod
    def get_by_user_id(user_id: int) -> Optional[UserProfile]:
        return db.session.get(UserProfile, user_id)

    @staticmethod
    def upsert(user_id: int, phone: str | None, address_line: str | None, city: str | None, reference: str | None):
        profile = UserProfileRepository.get_by_user_id(user_id)
        if not profile:
            profile = UserProfile(user_id=user_id)
            db.session.add(profile)
        profile.phone = phone
        profile.address_line = address_line
        profile.city = city
        profile.reference = reference
        db.session.commit()
        return profile


class RoleRepository:
    @staticmethod
    def get_by_name(name: str) -> Optional[Role]:
        return Role.query.filter_by(name=name).first()

    @staticmethod
    def ensure_defaults() -> None:
        for role_name in ["cliente", "admin"]:
            if not Role.query.filter_by(name=role_name).first():
                db.session.add(Role(name=role_name))
        db.session.commit()


class CategoryRepository:
    @staticmethod
    def list_all():
        return Category.query.order_by(Category.name.asc()).all()

    @staticmethod
    def create(name: str, description: str | None = None) -> Category:
        category = Category(name=name, description=description)
        db.session.add(category)
        db.session.commit()
        return category

    @staticmethod
    def get_by_id(category_id: int) -> Optional[Category]:
        return db.session.get(Category, category_id)


class ProductRepository:
    @staticmethod
    def list_active():
        return Product.query.filter_by(is_active=True).order_by(Product.name.asc()).all()

    @staticmethod
    def list_all():
        return Product.query.order_by(Product.name.asc()).all()

    @staticmethod
    def get_by_id(product_id: int) -> Optional[Product]:
        return db.session.get(Product, product_id)

    @staticmethod
    def create(category_id: int, name: str, description: str | None, unit_price: float) -> Product:
        product = Product(
            category_id=category_id,
            name=name,
            description=description,
            unit_price=unit_price,
            is_active=True,
        )
        db.session.add(product)
        db.session.commit()
        return product

    @staticmethod
    def update(product: Product) -> Product:
        db.session.commit()
        return product


class CartRepository:
    @staticmethod
    def list_by_user(user_id: int):
        return CartItem.query.filter_by(user_id=user_id).all()

    @staticmethod
    def get_item(user_id: int, product_id: int) -> Optional[CartItem]:
        return CartItem.query.filter_by(user_id=user_id, product_id=product_id).first()

    @staticmethod
    def upsert(user_id: int, product_id: int, quantity: int) -> CartItem:
        item = CartRepository.get_item(user_id, product_id)
        if item:
            item.quantity = quantity
        else:
            item = CartItem(user_id=user_id, product_id=product_id, quantity=quantity)
            db.session.add(item)
        db.session.commit()
        return item

    @staticmethod
    def delete(item: CartItem) -> None:
        db.session.delete(item)
        db.session.commit()

    @staticmethod
    def clear(user_id: int) -> None:
        CartItem.query.filter_by(user_id=user_id).delete()
        db.session.commit()


class OrderRepository:
    @staticmethod
    def create(order: Order) -> Order:
        db.session.add(order)
        db.session.commit()
        return order

    @staticmethod
    def list_by_user(user_id: int):
        return Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()

    @staticmethod
    def list_all():
        return Order.query.order_by(Order.created_at.desc()).all()

    @staticmethod
    def get_by_id(order_id: int) -> Optional[Order]:
        return db.session.get(Order, order_id)

    @staticmethod
    def commit():
        db.session.commit()
