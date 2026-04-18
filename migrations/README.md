# Migraciones — Flask-Migrate

Esta carpeta será gestionada automáticamente por Flask-Migrate.

## Inicializar (solo la primera vez)

```bash
flask db init
flask db migrate -m "tablas iniciales"
flask db upgrade
```

## Generar nueva migración tras cambiar modelos

```bash
flask db migrate -m "descripcion del cambio"
flask db upgrade
```
