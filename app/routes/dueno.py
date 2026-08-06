from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.auth_utils import roles_requeridos
from app.models import pedido as pedido_model
from app.models import producto as producto_model
from app.models import mesa as mesa_model

bp = Blueprint("dueno", __name__, url_prefix="/admin")

ROLES = ("dueno",)


@bp.route("/")
@roles_requeridos(*ROLES)
def dashboard():
    resumen = pedido_model.resumen_ventas_del_dia()
    mesas = mesa_model.listar()
    return render_template("dueno/dashboard.html", resumen=resumen, mesas=mesas)


@bp.route("/productos")
@roles_requeridos(*ROLES)
def productos():
    lista = producto_model.listar_todos()
    tipos = producto_model.listar_tipos()
    return render_template("dueno/productos.html", productos=lista, tipos=tipos)


@bp.route("/productos/crear", methods=["POST"])
@roles_requeridos(*ROLES)
def crear_producto():
    nombre = request.form.get("nombre", "").strip()
    tipo_id = request.form.get("tipo_id", type=int)
    precio = request.form.get("precio", type=float)
    if not nombre or not tipo_id or not precio:
        flash("Completa nombre, tipo y precio.", "error")
    else:
        producto_model.crear(nombre, tipo_id, None, precio)
        flash("Producto agregado al menú.", "success")
    return redirect(url_for("dueno.productos"))


@bp.route("/productos/<int:producto_id>/toggle", methods=["POST"])
@roles_requeridos(*ROLES)
def toggle_producto(producto_id):
    activo = request.form.get("activo", type=int)
    producto_model.cambiar_disponibilidad(producto_id, 1 - activo)
    return redirect(url_for("dueno.productos"))
