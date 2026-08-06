from flask import Blueprint, render_template, jsonify, session, current_app
from app.auth_utils import roles_requeridos
from app.models import pedido as pedido_model
from app.services import pedido_service

bp = Blueprint("cocina", __name__, url_prefix="/cocina")

ROLES = ("cocina", "dueno")


@bp.route("/")
@roles_requeridos(*ROLES)
def pantalla():
    return render_template(
        "cocina/pantalla.html",
        poll_segundos=current_app.config["COCINA_POLL_SEGUNDOS"],
    )


@bp.route("/api/pedidos")
@roles_requeridos(*ROLES)
def api_pedidos():
    pedidos = pedido_model.listar_para_cocina()
    for p in pedidos:
        p["creado_en"] = p["creado_en"].strftime("%H:%M:%S")
        p.pop("hora", None)
    return jsonify(pedidos)


@bp.route("/api/pedido/<int:pedido_id>/avanzar", methods=["POST"])
@roles_requeridos(*ROLES)
def avanzar(pedido_id):
    try:
        nuevo_estado = pedido_service.avanzar_estado_cocina(pedido_id, session["nombre_completo"])
        return jsonify({"ok": True, "estado": nuevo_estado})
    except pedido_service.ReglaNegocioError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
