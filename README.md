# Sistema de Gestión de Inventario y Ventas

Trabajo Integrador del curso **Python Intermedio (Tecno3F)**. Aplicación de escritorio desarrollada con arquitectura cliente-servidor: backend RESTful en **FastAPI + SQLite** bajo patrón **MVC** y frontend modular en **CustomTkinter**.

## Estructura del Proyecto

```text
proyecto_tp/
├── app/
│   ├── controllers/
│   │   └── product_controller.py
│   ├── models/
│   │   ├── customer.py
│   │   ├── product.py
│   │   └── sale.py
│   ├── routes/
│   │   ├── customer_routes.py
│   │   ├── product_routes.py
│   │   └── sale_routes.py
│   ├── views/
│   │   ├── __init__.py
│   │   ├── customer_schema.py
│   │   ├── product_schema.py
│   │   └── sale_schema.py
│   └── database.py
├── frontend/
│   ├── components/
│   │   ├── cards.py
│   │   ├── forms.py
│   │   └── sidebar.py
│   ├── services/
│   │   ├── customer_service.py
│   │   ├── product_service.py
│   │   └── sale_service.py
│   ├── views/
│   │   ├── customer_view.py
│   │   ├── product_view.py
│   │   └── sale_view.py
│   ├── api_service.py
│   ├── app.py
│   └── config.py
├── launcher.py
├── main.py
├── requirements.txt
├── run_gui.py
└── README.md
```

## Requisitos Previos

- Python 3.10 o superior instalado.

## Instalación y Configuración del Entorno

1. Clonar el repositorio e ingresar a la carpeta raíz del proyecto:
   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd proyecto_tp
   ```

2. Crear y activar el entorno virtual:
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD):**
     ```cmd
     python -m venv .venv
     .\.venv\Scripts\activate.bat
     ```
   - **Linux / macOS:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. Instalar las dependencias fijadas:
   ```bash
   pip install -r requirements.txt
   ```

## Ejecución de la Aplicación

### Opción 1: Ejecución separada (Desarrollo)

1. **Levantar el servidor Backend (FastAPI + Uvicorn):**
   ```bash
   python main.py
   ```
   La API quedará disponible en `http://127.0.0.1:8000` (documentación interactiva en `http://127.0.0.1:8000/docs`).

2. **En otra terminal (con el entorno virtual activado), iniciar la interfaz gráfica (Frontend):**
   ```bash
   python run_gui.py
   ```

### Opción 2: Lanzador unificado

Inicia la API en segundo plano y abre automáticamente la ventana principal:
```bash
python launcher.py
```

## Funcionalidades Principales

- **Gestión de Productos y Clientes:** Alta, consulta, edición y baja con integridad referencial (`PRAGMA foreign_keys = ON`).
- **Búsqueda Dinámica (Pauta Desafío):**
  - Búsqueda de cliente por email exacto (`GET /customers/search?email=...`) con fijado visual en pantalla.
  - Búsqueda parcial de productos (`GET /products/search?name=...` mediante `LIKE %nombre%`) con selección automática o listado de coincidencias y validación de stock en tiempo real.
- **Ventas Transaccionales (ACID):** Registro atómico de cabecera (`sales`), detalle (`sale_details`) y descuento de stock con `rollback` automático ante errores.