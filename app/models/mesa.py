from app.db import get_db


def listar():
    db = get_db()
    with db.cursor() as cur:
        cur.execute("SELECT * FROM mesas ORDER BY numero + 0")
        return cur.fetchall()


def obtener(mesa_id):
    db = get_db()
    with db.cursor() as cur:
        cur.execute("SELECT * FROM mesas WHERE id = %s", (mesa_id,))
        return cur.fetchone()


def cambiar_estado(mesa_id, estado):
    db = get_db()
    with db.cursor() as cur:
        cur.execute("UPDATE mesas SET estado = %s WHERE id = %s", (estado, mesa_id))
