from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.services import auth_service

bp = Blueprint("auth", __name__)


@bp.route("/", methods=["GET"])
def inicio():
    if session.get("usuario_id"):
        destino = auth_service.DESTINO_POR_ROL.get(session.get("rol"), "auth.login")
        return redirect(url_for(destino))
    return redirect(url_for("auth.login"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        password = request.form.get("password", "")
        try:
            registro = auth_service.autenticar(usuario, password)
        except auth_service.CredencialesInvalidas as e:
            flash(str(e), "error")
            return render_template("auth/login.html")

        session.clear()
        session["usuario_id"] = registro["id"]
        session["usuario"] = registro["usuario"]
        session["nombre_completo"] = registro["nombre_completo"] or registro["usuario"]
        session["rol"] = registro["rol"]

        destino = auth_service.DESTINO_POR_ROL.get(registro["rol"], "auth.login")
        return redirect(url_for(destino))

    return render_template("auth/login.html")


@bp.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for("auth.login"))
