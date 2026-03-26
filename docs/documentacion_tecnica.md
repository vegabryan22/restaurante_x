# Plataforma Delivery - Restaurante X

## 1. Descripcion general
Aplicacion web en Python/Flask para gestionar pedidos delivery: autenticacion, menu, carrito, pedidos, historial y panel administrativo.

Incluye:
- API REST para integraciones.
- App web server-side (Jinja2) para clientes y administradores.

## 2. Arquitectura por capas
```mermaid
flowchart TD
    UI[Capa Presentacion<br/>Flask Blueprints API + Web]
    BL[Capa Negocio<br/>Services]
    DAO[Capa Acceso a Datos<br/>Repositories]
    ENT[Capa Entidades<br/>SQLAlchemy Models]
    DB[(MySQL)]

    UI --> BL
    BL --> DAO
    DAO --> ENT
    ENT --> DB
```

## 3. Modelo ER (3FN)
```mermaid
erDiagram
    ROLES ||--o{ USERS : has
    USERS ||--o{ CART_ITEMS : owns
    CATEGORIES ||--o{ PRODUCTS : groups
    USERS ||--o{ ORDERS : creates
    ORDERS ||--o{ ORDER_DETAILS : contains
    PRODUCTS ||--o{ ORDER_DETAILS : appears_in
    PRODUCTS ||--o{ CART_ITEMS : appears_in
```

## 4. Casos de uso
- Cliente realiza pedido desde interfaz web.
- Administrador gestiona productos/categorias/pedidos desde panel.
- Usuario consulta historial de compras.

## 5. Flujos detallados
### Flujo de compra
1. Cliente inicia sesion.
2. Consulta menu web.
3. Agrega productos al carrito.
4. Sistema calcula subtotal, impuestos y total.
5. Cliente confirma pedido.
6. Sistema crea orden y detalle, limpia carrito.

### Flujo de autenticacion
1. Registro con nombre, correo y contrasena.
2. Password se almacena con bcrypt.
3. Login valida credenciales.
4. Se crea sesion con rol.

### Flujo de gestion de pedidos (admin)
1. Admin consulta pedidos.
2. Admin actualiza estado: pendiente -> en_preparacion -> en_camino -> entregado.

## 6. Manual tecnico
- Framework: Flask
- Vistas: Jinja2 + CSS
- ORM: SQLAlchemy
- DB: MySQL
- Testing: pytest
- Entry point: `run.py`
- Configuracion: variable `DATABASE_URL`

## 7. Manual de usuario
### Cliente (Web)
- `/app/register`
- `/app/login`
- `/app/menu`
- `/app/cart`
- `/app/orders`

### Administrador (Web)
- `/app/admin`
- `/app/admin/categories`
- `/app/admin/products`
- `/app/admin/orders`

### API (opcional)
- `/api/auth/*`
- `/api/shop/*`
- `/api/orders/*`
- `/api/admin/*`
