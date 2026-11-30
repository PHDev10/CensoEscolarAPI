import sys

import psycopg2
from flask import Flask

from helpers.api import api
from helpers.database import inicializar_banco
from helpers.environment import FLASK_DEBUG, FLASK_PORT
from helpers.erros import registrar_handlers


def create_app():
    inicializar_banco()

    app = Flask(__name__)
    api.init_app(app)
    registrar_handlers(app)
    return app


if __name__ == "__main__":
    try:
        app = create_app()
    except psycopg2.OperationalError:
        # a mensagem clara já foi registrada em inicializar_banco()
        sys.exit(1)
    app.run(port=FLASK_PORT, debug=FLASK_DEBUG)
