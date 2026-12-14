import os
import uuid

from flask import Flask, flash, redirect, render_template, request, url_for
from redis.exceptions import RedisError
from dotenv import load_dotenv

from config import Config

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)


def get_redis():
    """Crea la conexión a KeyDB (compatible con el protocolo Redis)."""
    import redis
    return redis.Redis.from_url(
        app.config["KEYDB_URL"],
        decode_responses=True,
        socket_connect_timeout=3,
        socket_timeout=3,
    )


def obtener_libros():
    """Devuelve todos los libros guardados usando claves libro:<uuid>."""
    cliente = get_redis()
    libros = []
    for clave in cliente.scan_iter(match="libro:*"):
        datos = cliente.hgetall(clave)
        if datos:
            datos["id"] = clave.split(":", 1)[1]
            libros.append(datos)
    return sorted(libros, key=lambda libro: libro.get("titulo", "").casefold())


def buscar_libro(libro_id):
    datos = get_redis().hgetall(f"libro:{libro_id}")
    if not datos:
        return None
    datos["id"] = libro_id
    return datos


def validar_datos(formulario, libro_id_excluir=None):
    titulo = formulario.get("titulo", "").strip()
    autor = formulario.get("autor", "").strip()
    genero = formulario.get("genero", "").strip()
    estado = formulario.get("estado", "").strip()

    if not all([titulo, autor, genero, estado]):
        return None, "Todos los campos son obligatorios."

    if estado not in ("Pendiente", "En progreso", "Leído"):
        return None, "Selecciona un estado de lectura válido."

    # Evita duplicados por título y autor, sin distinguir mayúsculas.
    for libro in obtener_libros():
        if libro.get("id") == libro_id_excluir:
            continue
        mismo_titulo = libro.get("titulo", "").casefold() == titulo.casefold()
        mismo_autor = libro.get("autor", "").casefold() == autor.casefold()
        if mismo_titulo and mismo_autor:
            return None, "Ya existe un libro con ese título y autor."

    return {
        "titulo": titulo,
        "autor": autor,
        "genero": genero,
        "estado": estado,
    }, None


@app.route("/")
def inicio():
    try:
        libros = obtener_libros()
        return render_template("index.html", libros=libros, busqueda="")
    except RedisError:
        flash("No se pudo conectar con KeyDB. Verifica que el servicio esté activo.", "danger")
        return render_template("index.html", libros=[], busqueda="")


@app.route("/buscar")
def buscar():
    termino = request.args.get("q", "").strip()
    try:
        libros = obtener_libros()
        if termino:
            criterio = termino.casefold()
            libros = [
                libro for libro in libros
                if criterio in libro.get("titulo", "").casefold()
                or criterio in libro.get("autor", "").casefold()
                or criterio in libro.get("genero", "").casefold()
            ]
        return render_template("index.html", libros=libros, busqueda=termino)
    except RedisError:
        flash("No se pudo realizar la búsqueda porque KeyDB no está disponible.", "danger")
        return render_template("index.html", libros=[], busqueda=termino)


@app.route("/agregar", methods=["GET", "POST"])
def agregar():
    if request.method == "POST":
        try:
            datos, error = validar_datos(request.form)
            if error:
                flash(error, "warning")
                return render_template("formulario.html", libro=request.form, accion="Agregar")
            libro_id = str(uuid.uuid4())
            get_redis().hset(f"libro:{libro_id}", mapping=datos)
            flash("El libro se agregó correctamente.", "success")
            return redirect(url_for("inicio"))
        except RedisError:
            flash("No fue posible guardar el libro. Comprueba la conexión con KeyDB.", "danger")
    return render_template("formulario.html", libro={}, accion="Agregar")


@app.route("/editar/<libro_id>", methods=["GET", "POST"])
def editar(libro_id):
    try:
        libro = buscar_libro(libro_id)
        if not libro:
            flash("El libro solicitado no existe.", "warning")
            return redirect(url_for("inicio"))

        if request.method == "POST":
            datos, error = validar_datos(request.form, libro_id_excluir=libro_id)
            if error:
                flash(error, "warning")
                return render_template("formulario.html", libro=request.form, accion="Editar", libro_id=libro_id)
            get_redis().hset(f"libro:{libro_id}", mapping=datos)
            flash("La información del libro se actualizó correctamente.", "success")
            return redirect(url_for("inicio"))

        return render_template("formulario.html", libro=libro, accion="Editar", libro_id=libro_id)
    except RedisError:
        flash("No fue posible acceder a KeyDB.", "danger")
        return redirect(url_for("inicio"))


@app.route("/eliminar/<libro_id>", methods=["POST"])
def eliminar(libro_id):
    try:
        eliminado = get_redis().delete(f"libro:{libro_id}")
        if eliminado:
            flash("El libro se eliminó correctamente.", "success")
        else:
            flash("El libro no existe o ya fue eliminado.", "warning")
    except RedisError:
        flash("No fue posible eliminar el libro. Comprueba KeyDB.", "danger")
    return redirect(url_for("inicio"))


@app.errorhandler(404)
def pagina_no_encontrada(_error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=app.config["DEBUG"])
