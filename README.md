# API Gestión de Alumnos — Examen Backend

## Setup

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Crear la base de datos en MySQL
CREATE DATABASE examen_alumnos;

# 3. Editar .env con tus credenciales MySQL
#    DB_USER, DB_PASSWORD, DB_HOST, DB_NAME

# 4. Inicializar migraciones (solo la primera vez)
flask db init
flask db migrate -m "tablas iniciales"
flask db upgrade

# 5. Correr el servidor
python run.py
```

> Si omites las migraciones, `python run.py` crea las tablas directamente con `db.create_all()`.

## Endpoints

| Método | Ruta | Auth | Descripción |
|--------|------|:----:|-------------|
| POST | `/api/auth/login` | ❌ | Login → JWT |
| GET  | `/api/auth/me`    | ✅ | Usuario actual |
| GET  | `/api/alumnos/`   | ✅ | Listar alumnos |
| GET  | `/api/alumnos/<id>` | ✅ | Obtener por ID |
| POST | `/api/alumnos/`   | ✅ | Crear alumno |
| PUT  | `/api/alumnos/<id>` | ✅ | Actualizar |
| DELETE | `/api/alumnos/<id>` | ✅ | Eliminar |
| GET  | `/api/alumnos/rango-fecha?fecha_inicio=YYYY-MM-DD&fecha_fin=YYYY-MM-DD` | ✅ | Por rango |

## Swagger UI
`http://localhost:5000/apidocs`

## Credenciales por defecto
- **usuario:** `admin`  
- **contraseña:** `admin123`
