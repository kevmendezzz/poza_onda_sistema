from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.auth_utils import roles_requeridos
from app.models import pedido as pedido_model
from app.services import pedido_service

bp = Blueprint("cajero", __name__, url_prefix="/caja")

ROLES = ("cajero", "mesero_cajero", "dueno")


@bp.route("/")
@roles_requeridos(*ROLES)
def panel():
    pedidos = pedido_model.listar_para_caja()
    return render_template("cajero/panel.html", pedidos=pedidos)


@bp.route("/pedido/<int:pedido_id>")
@roles_requeridos(*ROLES)
def detalle(pedido_id):
    pedido = pedido_model.obtener(pedido_id)
    items = pedido_model.listar_detalle(pedido_id)
    return render_template("cajero/detalle.html", pedido=pedido, items=items)


@bp.route("/pedido/<int:pedido_id>/entregar", methods=["POST"])
@roles_requeridos(*ROLES)
def entregar(pedido_id):
    try:
        pedido_service.marcar_entregado(pedido_id, session["nombre_completo"])
    except pedido_service.ReglaNegocioError as e:
        flash(str(e), "error")
    return redirect(url_for("cajero.detalle", pedido_id=pedido_id))


@bp.route("/pedido/<int:pedido_id>/cobrar", methods=["POST"])
@roles_requeridos(*ROLES)
def cobrar(pedido_id):
    forma_pago = request.form.get("forma_pago", "efectivo")
    try:
        pedido_service.cobrar(pedido_id, forma_pago, session["nombre_completo"])
        flash("Pago registrado. Mesa liberada.", "success")
        return redirect(url_for("cajero.panel"))
    except pedido_service.ReglaNegocioError as e:
        flash(str(e), "error")
        return redirect(url_for("cajero.detalle", pedido_id=pedido_id))
