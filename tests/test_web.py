from src.entities.models import Category, Product
from src.extensions import db


def test_login_page_renders(client):
    response = client.get("/app/login")
    assert response.status_code == 200
    assert b"Iniciar sesion" in response.data


def test_client_menu_requires_auth(client):
    response = client.get("/app/menu", follow_redirects=False)
    assert response.status_code == 302


def test_client_menu_after_login(client, app):
    client.post(
        "/api/auth/register",
        json={"full_name": "Web User", "email": "web@test.com", "password": "123456"},
    )
    client.post("/api/auth/login", json={"email": "web@test.com", "password": "123456"})

    with app.app_context():
        category = Category(name="Combos")
        db.session.add(category)
        db.session.flush()
        db.session.add(Product(category_id=category.id, name="Combo 1", unit_price=3500, is_active=True))
        db.session.commit()

    response = client.get("/app/menu")
    assert response.status_code == 200
    assert b"Combo 1" in response.data


def test_profile_update_and_history_view(client):
    client.post(
        "/api/auth/register",
        json={"full_name": "Perfil User", "email": "perfil@test.com", "password": "123456"},
    )
    client.post("/api/auth/login", json={"email": "perfil@test.com", "password": "123456"})

    get_profile = client.get("/app/profile")
    assert get_profile.status_code == 200
    assert b"Mi perfil" in get_profile.data

    update_profile = client.post(
        "/app/profile",
        data={
            "full_name": "Perfil Actualizado",
            "phone": "8888-9999",
            "address_line": "Calle 1",
            "city": "San Jose",
            "reference": "Casa azul",
        },
        follow_redirects=True,
    )
    assert update_profile.status_code == 200
    assert b"Perfil actualizado correctamente." in update_profile.data
    assert b"Perfil Actualizado" in update_profile.data
