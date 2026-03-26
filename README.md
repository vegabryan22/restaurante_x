# ProyectoP2 2026 - Restaurante X Delivery

## Requisitos
- Python 3.11+
- MySQL 8+
- Credenciales actuales: `root / 1234`

## Instalacion
```bash
python -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
```

## Base de datos
1. Ejecutar `sql/schema.sql` en MySQL.
2. Opcionalmente cargar datos demo con `sql/seed.sql`.
3. Configurar conexion (opcional):
```bash
set DATABASE_URL=mysql+pymysql://root:1234@localhost:3306/restaurante_x
```

## Ejecucion
```bash
py run.py
```

## App web
- Login: `http://127.0.0.1:5000/app/login`
- Registro cliente: `http://127.0.0.1:5000/app/register`
- Menu cliente: `http://127.0.0.1:5000/app/menu`
- Perfil cliente: `http://127.0.0.1:5000/app/profile`
- Panel admin: `http://127.0.0.1:5000/app/admin`

### Admin por defecto
Al iniciar por primera vez se crea un admin automatico:
- Email: `admin@restaurantex.local`
- Password: `Admin123!`

Puedes cambiarlo con variables:
- `DEFAULT_ADMIN_EMAIL`
- `DEFAULT_ADMIN_PASSWORD`
- `DEFAULT_ADMIN_NAME`

## API REST
Se mantiene disponible:
- `/api/auth/*`
- `/api/shop/*`
- `/api/orders/*`
- `/api/admin/*`

## Pruebas
```bash
py -m pytest -q
```

## Arquitectura
- `src/presentation`: rutas Flask (API + Web UI)
- `src/business`: logica de negocio
- `src/data`: DAO/Repositories
- `src/entities`: modelos/entidades

## Git recomendado
- `main`: estable
- `develop`: integracion
- `feature/*`: funcionalidades
