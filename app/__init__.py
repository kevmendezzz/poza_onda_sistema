from flask import Flask
from config import Config
from app import db as db_module


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db_module.init_app(app)

    from app.routes import auth, mesero, cocina, cajero, dueno
    app.register_blueprint(auth.bp)
    app.register_blueprint(mesero.bp)
    app.register_blueprint(cocina.bp)
    app.register_blueprint(cajero.bp)
    app.register_blueprint(dueno.bp)

    @app.context_processor
    def inyectar_sesion():
        from flask import session
        return {"sesion": session}

    return app
