from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from app.auth_utils import roles_requeridos
from app.models import mesa as mesa_model
from app.models import producto as producto_model
from app.models import pedido as pedido_model
from app.services import pedido_service

bp = Blueprint("mesero", __name__, url_prefix="/mesero")

ROLES = ("mesero", "mesero_cajero", "dueno")


@bp.route("/mesas")
@roles_requeridos(*ROLES)
def mesas():
    lista_mesas = mesa_model.listar()
    return render_template("mesero/mesas.html", mesas=lista_mesas)


@bp.route("/mesas/<int:mesa_id>/abrir", methods=["POST"])
@roles_requeridos(*ROLES)
def abrir_mesa(mesa_id):
    try:
        pedido_id = pedido_service.abrir_o_continuar_pedido(
            mesa_id, session["usuario_id"], session["nombre_completo"]
        )
    except pedido_service.ReglaNegocioError as e:
        flash(str(e), "error")
        return redirect(url_for("mesero.mesas"))
    return redirect(url_for("mesero.comanda", pedido_id=pedido_id))


@bp.route("/pedido/<int:pedido_id>")
@roles_requeridos(*ROLES)
def comanda(pedido_id):
    pedido = pedido_model.obtener(pedido_id)
    if not pedido:
        flash("El pedido no existe.", "error")
        return redirect(url_for("mesero.mesas"))
    items = pedido_model.listar_detalle(pedido_id)
    menu = producto_model.listar_menu()

    menu_agrupado = {}
    for p in menu:
        menu_agrupado.setdefault(p["tipo_nombre"], []).append(p)

    return render_template(
        "mesero/pedido.html", pedido=pedido, items=items, menu_agrupado=menu_agrupado
    )


@bp.route("/pedido/<int:pedido_id>/agregar", methods=["POST"])
@roles_requeridos(*ROLES)
def agregar_producto(pedido_id):
    producto_id = request.form.get("producto_id", type=int)
    cantidad = request.form.get("cantidad", type=int, default=1)
    observaciones = request.form.get("observaciones", "").strip() or None
    try:
        pedido_service.agregar_producto(pedido_id, producto_id, cantidad, observaciones)
    except pedido_service.ReglaNegocioError as e:
        flash(str(e), "error")
    return redirect(url_for("mesero.comanda", pedido_id=pedido_id))


@bp.route("/pedido/<int:pedido_id>/quitar/<int:item_id>", methods=["POST"])
@roles_requeridos(*ROLES)
def quitar_item(pedido_id, item_id):
    try:
        pedido_service.quitar_item(pedido_id, item_id)
    except pedido_service.ReglaNegocioError as e:
        flash(str(e), "error")
    return redirect(url_for("mesero.comanda", pedido_id=pedido_id))


@bp.route("/pedido/<int:pedido_id>/enviar", methods=["POST"])
@roles_requeridos(*ROLES)
def enviar(pedido_id):
    try:
        pedido_service.enviar_a_cocina(pedido_id, session["nombre_completo"])
        flash("Comanda enviada a cocina.", "success")
    except pedido_service.ReglaNegocioError as e:
        flash(str(e), "error")
    return redirect(url_for("mesero.comanda", pedido_id=pedido_id))


@bp.route("/pedido/<int:pedido_id>/cancelar", methods=["POST"])
@roles_requeridos(*ROLES)
def cancelar(pedido_id):
    try:
        pedido_service.cancelar_pedido(pedido_id, session["nombre_completo"], "Cancelado por mesero")
        flash("Pedido cancelado.", "info")
    except pedido_service.ReglaNegocioError as e:
        flash(str(e), "error")
    return redirect(url_for("mesero.mesas"))


@bp.route("/mis-pedidos")
@roles_requeridos(*ROLES)
def mis_pedidos():
    pedidos = pedido_model.listar_activos_por_mesero(session["usuario_id"])
    return render_template("mesero/mis_pedidos.html", pedidos=pedidos)
