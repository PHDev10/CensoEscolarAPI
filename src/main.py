import sys

from flask import Flask
from sqlalchemy.exc import SQLAlchemyError

from helpers.api import api
from helpers.database import configurar_banco, db, tabelas_ausentes, testar_conexao
from helpers.environment import DB_HOST, DB_NAME, DB_PORT, FLASK_DEBUG, FLASK_PORT
from helpers.erros import registrar_handlers
from helpers.logger import logger
from models import (
    CursoTecnico,
    InstituicaoCurso,
    InstituicaoEnsino,
    Municipio,
    Uf,
    Usuario,
)

# criadas e carregadas pelo CensoEscolarData; a API nunca as cria nem altera
MODELOS_OBRIGATORIOS = (InstituicaoEnsino, CursoTecnico, InstituicaoCurso, Uf, Municipio)

ESQUEMA_AUSENTE = (
    "Esquema ausente. Rode o CensoEscolarData (extractor.py, atualizar_esquema.py, "
    "carga_referencias.py, carga_indicadores.py, carga_cursos.py)"
)


def preparar_banco():
    """Encerra com mensagem clara se o banco não servir; cria só a tb_usuario."""
    try:
        testar_conexao()
        ausentes = tabelas_ausentes(m.__tablename__ for m in MODELOS_OBRIGATORIOS)
        if ausentes:
            logger.error("%s. Tabelas que faltam: %s", ESQUEMA_AUSENTE, ", ".join(ausentes))
            sys.exit(1)
        Usuario.__table__.create(db.engine, checkfirst=True)
    except SQLAlchemyError as erro:
        logger.error(
            "Banco de dados indisponível em %s:%s/%s, verifique o container e o .env (%s)",
            DB_HOST,
            DB_PORT,
            DB_NAME,
            type(erro).__name__,
        )
        sys.exit(1)


def create_app():
    app = Flask(__name__)
    configurar_banco(app)
    api.init_app(app)
    registrar_handlers(app)
    with app.app_context():
        preparar_banco()
    return app


if __name__ == "__main__":
    create_app().run(port=FLASK_PORT, debug=FLASK_DEBUG)
