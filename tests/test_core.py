from src.business.services import AuthService
from src.entities.models import Category, Product
from src.extensions import db


def test_register_and_login(client, app):
    response = client.post(
        "/api/auth/register",
        json={"full_name": "Ana Mora", "email": "ana@test.com", "password": "123456"},
    )
    assert response.status_code == 201

    login = client.post("/api/auth/login", json={"email": "ana@test.com", "password": "123456"})
    assert login.status_code == 200
    assert login.json["role"] == "cliente"


def test_cart_total_calculation_and_order_flow(client, app):
    client.post(
        "/api/auth/register",
        json={"full_name": "Luis Soto", "email": "luis@test.com", "password": "123456"},
    )
    client.post("/api/auth/login", json={"email": "luis@test.com", "password": "123456"})

    with app.app_context():
        category = Category(name="Pizzas")
        db.session.add(category)
        db.session.flush()
        product = Product(category_id=category.id, name="Pizza Hawaiana", unit_price=1000, is_active=True)
        db.session.add(product)
        db.session.commit()
        product_id = product.id

    cart_response = client.post("/api/shop/cart/items", json={"product_id": product_id, "quantity": 2})
    assert cart_response.status_code == 200
    assert cart_response.json["subtotal"] == 2000.0
    assert cart_response.json["taxes"] == 260.0
    assert cart_response.json["total"] == 2260.0

    order_response = client.post("/api/orders")
    assert order_response.status_code == 201
    assert order_response.json["status"] == "pendiente"

    history = client.get("/api/orders/my-history")
    assert history.status_code == 200
    assert len(history.json) == 1
    assert history.json[0]["details"][0]["quantity"] == 2


def test_invalid_login(client):
    response = client.post("/api/auth/login", json={"email": "no@test.com", "password": "bad"})
    assert response.status_code == 401
