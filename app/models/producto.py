from app.db import get_db


def listar_menu():
    """Devuelve productos activos agrupados por tipo, para el mesero."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """
            SELECT p.id, p.nombre, p.precio, p.tipo_id, t.nombre AS tipo_nombre,
                   p.categoria_id, c.nombre AS categoria_nombre
            FROM productos p
            JOIN tipos_producto t ON t.id = p.tipo_id
            LEFT JOIN categorias_producto c ON c.id = p.categoria_id
            WHERE p.activo = 1
            ORDER BY p.tipo_id, p.nombre
            """
        )
        return cur.fetchall()


def obtener(producto_id):
    db = get_db()
    with db.cursor() as cur:
        cur.execute("SELECT * FROM productos WHERE id = %s", (producto_id,))
        return cur.fetchone()


def listar_todos():
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """
            SELECT p.*, t.nombre AS tipo_nombre
            FROM productos p JOIN tipos_producto t ON t.id = p.tipo_id
            ORDER BY p.activo DESC, p.nombre
            """
        )
        return cur.fetchall()


def crear(nombre, tipo_id, categoria_id, precio):
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            "INSERT INTO productos (nombre, tipo_id, categoria_id, precio) VALUES (%s,%s,%s,%s)",
            (nombre, tipo_id, categoria_id, precio),
        )
    db.commit()


def cambiar_disponibilidad(producto_id, activo):
    db = get_db()
    with db.cursor() as cur:
        cur.execute("UPDATE productos SET activo = %s WHERE id = %s", (activo, producto_id))
    db.commit()


def listar_tipos():
    db = get_db()
    with db.cursor() as cur:
        cur.execute("SELECT * FROM tipos_producto ORDER BY id")
        return cur.fetchall()
