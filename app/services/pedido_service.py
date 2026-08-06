"""
Capa de lógica de negocio para el flujo de comandas:
  mesero abre pedido -> agrega items -> envía a cocina ->
  cocina prepara -> cocina marca listo -> mesero/cajero entrega ->
  cajero cobra -> mesa vuelve a estar libre.
"""
from app.models import pedido as pedido_model
from app.models import mesa as mesa_model
from app.models import producto as producto_model


class ReglaNegocioError(Exception):
    pass


TRANSICIONES_COCINA = {
    "enviado": "en_preparacion",
    "en_preparacion": "listo",
}


def abrir_o_continuar_pedido(mesa_id, usuario_id, mesero_nombre):
    mesa = mesa_model.obtener(mesa_id)
    if not mesa:
        raise ReglaNegocioError("La mesa no existe")

    pedido = pedido_model.pedido_activo_de_mesa(mesa_id)
    if pedido:
        return pedido["id"]

    pedido_id = pedido_model.crear(mesa_id, usuario_id, mesero_nombre)
    mesa_model.cambiar_estado(mesa_id, "ocupada")
    return pedido_id


def agregar_producto(pedido_id, producto_id, cantidad, observaciones):
    pedido = pedido_model.obtener(pedido_id)
    if not pedido:
        raise ReglaNegocioError("El pedido no existe")
    if pedido["estado"] in ("pagado", "cancelado"):
        raise ReglaNegocioError("No se puede modificar un pedido cerrado")
    if cantidad < 1:
        raise ReglaNegocioError("La cantidad debe ser mayor a cero")

    producto = producto_model.obtener(producto_id)
    if not producto or not producto["activo"]:
        raise ReglaNegocioError("El producto no está disponible")

    pedido_model.agregar_item(pedido_id, producto_id, cantidad, producto["precio"], observaciones)

    if pedido["estado"] in ("listo", "entregado"):
        pedido_model.cambiar_estado(
            pedido_id, "enviado", "sistema",
            "Se agregaron productos nuevos; pedido reenviado a cocina",
        )


def quitar_item(pedido_id, item_id):
    pedido = pedido_model.obtener(pedido_id)
    if not pedido or pedido["estado"] in ("pagado", "cancelado"):
        raise ReglaNegocioError("No se puede modificar este pedido")
    pedido_model.eliminar_item(item_id, pedido_id)


def enviar_a_cocina(pedido_id, usuario_nombre):
    pedido = pedido_model.obtener(pedido_id)
    if not pedido:
        raise ReglaNegocioError("El pedido no existe")
    items = pedido_model.listar_detalle(pedido_id)
    if not items:
        raise ReglaNegocioError("Agrega al menos un producto antes de enviar la comanda")
    pedido_model.cambiar_estado(pedido_id, "enviado", usuario_nombre, "Comanda enviada a cocina")


def avanzar_estado_cocina(pedido_id, usuario_nombre):
    pedido = pedido_model.obtener(pedido_id)
    if not pedido:
        raise ReglaNegocioError("El pedido no existe")
    siguiente = TRANSICIONES_COCINA.get(pedido["estado"])
    if not siguiente:
        raise ReglaNegocioError("Este pedido no puede avanzar de estado en cocina")
    pedido_model.cambiar_estado(pedido_id, siguiente, usuario_nombre)
    return siguiente


def marcar_entregado(pedido_id, usuario_nombre):
    pedido = pedido_model.obtener(pedido_id)
    if not pedido or pedido["estado"] != "listo":
        raise ReglaNegocioError("Solo se puede entregar un pedido que está listo")
    pedido_model.cambiar_estado(pedido_id, "entregado", usuario_nombre)


def cobrar(pedido_id, forma_pago, usuario_nombre):
    pedido = pedido_model.obtener(pedido_id)
    if not pedido:
        raise ReglaNegocioError("El pedido no existe")
    if pedido["estado"] not in ("listo", "entregado"):
        raise ReglaNegocioError("El pedido debe estar listo o entregado para cobrarse")
    if float(pedido["total"]) <= 0:
        raise ReglaNegocioError("El pedido no tiene productos, no se puede cobrar")

    pedido_model.registrar_pago(pedido_id, pedido["total"], forma_pago)
    pedido_model.cambiar_estado(
        pedido_id, "pagado", usuario_nombre, f"Pago registrado ({forma_pago})"
    )
    if pedido["mesa_id"]:
        mesa_model.cambiar_estado(pedido["mesa_id"], "libre")


def cancelar_pedido(pedido_id, usuario_nombre, motivo):
    pedido = pedido_model.obtener(pedido_id)
    if not pedido or pedido["estado"] in ("pagado", "cancelado"):
        raise ReglaNegocioError("No se puede cancelar este pedido")
    pedido_model.cambiar_estado(pedido_id, "cancelado", usuario_nombre, motivo or "Cancelado")
    if pedido["mesa_id"]:
        mesa_model.cambiar_estado(pedido["mesa_id"], "libre")
