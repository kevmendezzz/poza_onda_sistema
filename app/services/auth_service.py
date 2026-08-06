from werkzeug.security import check_password_hash
from app.models import usuario as usuario_model


class CredencialesInvalidas(Exception):
    pass


def autenticar(usuario, password):
    registro = usuario_model.obtener_por_usuario(usuario)
    if not registro or not check_password_hash(registro["password"], password):
        raise CredencialesInvalidas("Usuario o contraseña incorrectos")
    return registro


DESTINO_POR_ROL = {
    "dueno": "dueno.dashboard",
    "mesero": "mesero.mesas",
    "mesero_cajero": "mesero.mesas",
    "cajero": "cajero.panel",
    "cocina": "cocina.pantalla",
}
