# Directorio de Contactos

Aplicación web para registrar, consultar, editar, buscar y eliminar contactos.
Proyecto final de Programación III (ITLA), desarrollado con Scrum.

## Tecnologías

| Capa | Herramientas |
|---|---|
| Backend | Node.js, Express 5, Mongoose, MongoDB Atlas |
| Frontend | HTML5, CSS3, JavaScript (fetch) |
| Pruebas | Python, pytest, Selenium WebDriver, requests, pytest-html |
| Gestión | Jira / Azure DevOps, Git + GitHub (Git Flow) |

## Estructura

```
backend/     API REST (app.js, config, controllers, models, routes)
frontend/    Interfaz web (index.html, style.css, script.js)
pruebas/     Pruebas automatizadas de la API y de la interfaz
```

## Cómo ejecutar

### 1. Backend

```bash
cd backend
npm install
copy .env.example .env      # en Windows; luego coloca tu MONGO_URI
npm start                   # http://localhost:3000
```

### 2. Frontend

Abre `frontend/index.html` en el navegador (o con Live Server en VS Code).

## API

| Método | Ruta | Descripción | Respuestas |
|---|---|---|---|
| GET | `/api/contactos` | Lista todos (más recientes primero) | 200 |
| GET | `/api/contactos/:id` | Obtiene un contacto | 200, 400, 404 |
| POST | `/api/contactos` | Crea un contacto | 201, 400 |
| PUT | `/api/contactos/:id` | Actualiza un contacto | 200, 400, 404 |
| DELETE | `/api/contactos/:id` | Elimina un contacto | 200, 400, 404 |

Campos: `nombre` (obligatorio), `telefono` (obligatorio), `correo` (formato válido), `empresa`, `notas`.

## Pruebas automatizadas

Requisitos: Python 3.10+ y Google Chrome. El backend debe estar corriendo.

```bash
cd pruebas
pip install -r requirements.txt
pytest                 # todas (API + interfaz)
pytest -m api          # solo API
pytest -m ui           # solo interfaz con Selenium
```

- El reporte queda en `pruebas/reports/reporte.html` y las capturas en `pruebas/reports/capturas/`.
- Para correr Chrome sin ventana: `set HEADLESS=1` (Windows) antes de `pytest`.
- Los contactos que crean las pruebas empiezan con `QA-AUTO` y se borran solos al terminar.

| Archivo | Qué cubre |
|---|---|
| `test_api.py` | 16 casos: listar, crear, validaciones, detalle, editar, eliminar, IDs inválidos y tiempo de respuesta |
| `test_ui.py` | 10 casos: carga, crear, campos obligatorios, correo inválido, buscar, editar, cancelar edición, eliminar y cancelar eliminación |
