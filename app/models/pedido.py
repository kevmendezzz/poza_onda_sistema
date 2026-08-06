from datetime import datetime, date
from app.db import get_db



def crear(mesa_id, usuario_id, mesero_nombre):
    db = get_db()
    hoy = date.today()
    ahora = datetime.now().time().replace(microsecond=0)
    with db.cursor() as cur:
        cur.execute(
            """INSERT INTO pedidos (fecha, hora, usuario_id, mesero, mesa_id, estado, total)
               VALUES (%s, %s, %s, %s, %s, 'en_curso', 0)""",
            (hoy, ahora, usuario_id, mesero_nombre, mesa_id),
        )
        pedido_id = cur.lastrowid
    db.commit()
    return pedido_id


def obtener(pedido_id):
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """SELECT p.*, m.numero AS mesa_numero
               FROM pedidos p LEFT JOIN mesas m ON m.id = p.mesa_id
               WHERE p.id = %s""",
            (pedido_id,),
        )
        return cur.fetchone()


def pedido_activo_de_mesa(mesa_id):
    """Pedido no cerrado (no pagado/cancelado) que ocupa actualmente la mesa."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """SELECT * FROM pedidos
               WHERE mesa_id = %s AND estado NOT IN ('pagado','cancelado')
               ORDER BY id DESC LIMIT 1""",
            (mesa_id,),
        )
        return cur.fetchone()


def listar_detalle(pedido_id):
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """SELECT d.*, pr.nombre AS producto_nombre
               FROM pedido_detalle d JOIN productos pr ON pr.id = d.producto_id
               WHERE d.pedido_id = %s ORDER BY d.id""",
            (pedido_id,),
        )
        return cur.fetchall()


def agregar_item(pedido_id, producto_id, cantidad, precio_unitario, observaciones):
    db = get_db()
    subtotal = round(cantidad * float(precio_unitario), 2)
    with db.cursor() as cur:
        cur.execute(
            """INSERT INTO pedido_detalle
               (pedido_id, producto_id, cantidad, precio_unitario, subtotal, observaciones)
               VALUES (%s,%s,%s,%s,%s,%s)""",
            (pedido_id, producto_id, cantidad, precio_unitario, subtotal, observaciones),
        )
    _recalcular_total(db, pedido_id)
    db.commit()


def eliminar_item(item_id, pedido_id):
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            "DELETE FROM pedido_detalle WHERE id = %s AND pedido_id = %s",
            (item_id, pedido_id),
        )
    _recalcular_total(db, pedido_id)
    db.commit()


def _recalcular_total(db, pedido_id):
    with db.cursor() as cur:
        cur.execute(
            "SELECT COALESCE(SUM(subtotal),0) AS total FROM pedido_detalle WHERE pedido_id = %s",
            (pedido_id,),
        )
        total = cur.fetchone()["total"]
        cur.execute("UPDATE pedidos SET total = %s WHERE id = %s", (total, pedido_id))


def cambiar_estado(pedido_id, nuevo_estado, usuario_nombre, descripcion=None):
    db = get_db()
    with db.cursor() as cur:
        cur.execute("UPDATE pedidos SET estado = %s WHERE id = %s", (nuevo_estado, pedido_id))
        cur.execute(
            """INSERT INTO pedido_historial (pedido_id, usuario, fecha, descripcion)
               VALUES (%s,%s,%s,%s)""",
            (
                pedido_id,
                usuario_nombre,
                datetime.now(),
                descripcion or f"Estado cambiado a {nuevo_estado}",
            ),
        )
    db.commit()


def listar_para_cocina():
    """Pedidos que la cocina debe ver: enviados o en preparación."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """SELECT p.id, p.mesa_id, m.numero AS mesa_numero, p.mesero,
                      p.estado, p.creado_en, p.hora
               FROM pedidos p LEFT JOIN mesas m ON m.id = p.mesa_id
               WHERE p.estado IN ('enviado','en_preparacion')
               ORDER BY p.creado_en ASC"""
        )
        pedidos = cur.fetchall()
        for pedido in pedidos:
            pedido["items"] = listar_detalle(pedido["id"])
        return pedidos


def listar_para_caja():
    """Pedidos listos para cobrar: listos, entregados (no pagados aún)."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """SELECT p.id, p.mesa_id, m.numero AS mesa_numero, p.mesero,
                      p.estado, p.total, p.creado_en
               FROM pedidos p LEFT JOIN mesas m ON m.id = p.mesa_id
               WHERE p.estado IN ('listo','entregado')
               ORDER BY p.creado_en ASC"""
        )
        return cur.fetchall()


def listar_activos_por_mesero(usuario_id):
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """SELECT p.*, m.numero AS mesa_numero
               FROM pedidos p LEFT JOIN mesas m ON m.id = p.mesa_id
               WHERE p.usuario_id = %s AND p.estado NOT IN ('pagado','cancelado')
               ORDER BY p.creado_en DESC""",
            (usuario_id,),
        )
        return cur.fetchall()


def listar_historial(pedido_id):
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            "SELECT * FROM pedido_historial WHERE pedido_id = %s ORDER BY fecha ASC",
            (pedido_id,),
        )
        return cur.fetchall()


def registrar_pago(pedido_id, monto, forma_pago):
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """INSERT INTO pedido_pagos (pedido_id, monto, forma_pago, fecha_pago)
               VALUES (%s,%s,%s,%s)""",
            (pedido_id, monto, forma_pago, datetime.now()),
        )
        cur.execute(
            "UPDATE pedidos SET estado = 'pagado', forma_pago = %s WHERE id = %s",
            (forma_pago, pedido_id),
        )
    db.commit()


def resumen_ventas_del_dia():
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """SELECT COUNT(*) AS pedidos, COALESCE(SUM(total),0) AS ingresos
               FROM pedidos WHERE estado = 'pagado' AND fecha = CURDATE()"""
        )
        totales = cur.fetchone()
        cur.execute(
            """SELECT pr.nombre, SUM(d.cantidad) AS cantidad
               FROM pedido_detalle d
               JOIN pedidos p ON p.id = d.pedido_id
               JOIN productos pr ON pr.id = d.producto_id
               WHERE p.fecha = CURDATE() AND p.estado != 'cancelado'
               GROUP BY pr.id ORDER BY cantidad DESC LIMIT 5"""
        )
        top_productos = cur.fetchall()
        return {"totales": totales, "top_productos": top_productos}
