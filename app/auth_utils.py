from functools import wraps
from flask import session, redirect, url_for, flash, request


def login_requerido(vista):
    @wraps(vista)
    def envoltorio(*args, **kwargs):
        if not session.get("usuario_id"):
            return redirect(url_for("auth.login", next=request.path))
        return vista(*args, **kwargs)
    return envoltorio


def roles_requeridos(*roles_permitidos):
    def decorador(vista):
        @wraps(vista)
        def envoltorio(*args, **kwargs):
            if not session.get("usuario_id"):
                return redirect(url_for("auth.login", next=request.path))
            if session.get("rol") not in roles_permitidos:
                flash("No tienes permiso para acceder a esa sección.", "error")
                return redirect(url_for("auth.inicio"))
            return vista(*args, **kwargs)
        return envoltorio
    return decorador
