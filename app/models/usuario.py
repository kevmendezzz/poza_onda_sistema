from app.db import get_db


def obtener_por_usuario(usuario):
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            "SELECT * FROM usuarios WHERE usuario = %s AND activo = 1", (usuario,)
        )
        return cur.fetchone()


def obtener_por_id(usuario_id):
    db = get_db()
    with db.cursor() as cur:
        cur.execute("SELECT * FROM usuarios WHERE id = %s", (usuario_id,))
        return cur.fetchone()
