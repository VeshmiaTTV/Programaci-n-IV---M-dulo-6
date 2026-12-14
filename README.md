# Biblioteca personal web — Flask + KeyDB

Aplicación web para agregar, listar, editar, eliminar y buscar libros. Flask gestiona las rutas y las plantillas Jinja2; KeyDB almacena los registros en memoria mediante `redis-py`.

## 1. Requisitos

- Python 3.10 o superior.
- Docker y Docker Compose (recomendado para ejecutar KeyDB).
- Navegador web.

## 2. Preparar el proyecto

Abre una terminal en la carpeta del proyecto y ejecuta:

```bash
python -m venv .venv
```

Activar el entorno virtual:

**Windows**
```bash
.venv\Scripts\activate
```

**Linux/macOS**
```bash
source .venv/bin/activate
```

Instalar dependencias:

```bash
pip install -r requirements.txt
```

## 3. Configurar KeyDB

Copia `.env.example` como `.env`. En Windows puedes usar:

```powershell
copy .env.example .env
```

Inicia KeyDB con Docker Compose:

```bash
docker compose up -d
```

KeyDB quedará disponible en `localhost:6379`. La URL predeterminada es `redis://localhost:6379/0`.

Si KeyDB ya está instalado en otro servidor, modifica `KEYDB_URL` en `.env`, por ejemplo:
`redis://usuario:contraseña@servidor:6379/0`.

Cambia `SECRET_KEY` por una clave privada antes de desplegar la aplicación. No compartas el archivo `.env`.

## 4. Ejecutar Flask

```bash
python app.py
```

Abre en el navegador: http://127.0.0.1:5000

## 5. Funcionalidades

1. **Agregar:** formulario para título, autor, género y estado.
2. **Editar:** formulario precargado con los datos existentes.
3. **Eliminar:** botón con confirmación antes de borrar.
4. **Listar:** tabla organizada con todos los libros.
5. **Buscar:** filtro por coincidencia parcial en título, autor o género.

## 6. Almacenamiento y validaciones

Cada libro se guarda como un Hash de KeyDB con una clave única `libro:<UUID>`. Los campos del Hash son `titulo`, `autor`, `genero` y `estado`. Se validan campos obligatorios, estados permitidos y duplicados de título + autor (sin distinguir mayúsculas y minúsculas).

## 7. Estructura

```text
biblioteca_web_flask/
├── app.py
├── config.py
├── .env.example
├── requirements.txt
├── docker-compose.yml
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── formulario.html
│   └── 404.html
└── static/
    └── styles.css
```

## Nota

La aplicación requiere que KeyDB esté iniciado para realizar operaciones de lectura y escritura. Los datos se guardan en KeyDB, no en una base de datos SQL.
