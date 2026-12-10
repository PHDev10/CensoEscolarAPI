from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import inspect, literal, select
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase

from helpers.environment import DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)


def montar_url():
    """URL de conexão a partir do .env (o driver é sempre o psycopg2)."""
    return URL.create(
        "postgresql+psycopg2",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
    )


def configurar_banco(app):
    app.config["SQLALCHEMY_DATABASE_URI"] = montar_url()
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_pre_ping": True,
        "connect_args": {"connect_timeout": 5},
    }
    db.init_app(app)


def testar_conexao():
    """Executa um SELECT 1; levanta OperationalError se o banco estiver inacessível."""
    with db.engine.connect() as conexao:
        conexao.execute(select(literal(1)))


def tabelas_ausentes(nomes):
    inspetor = inspect(db.engine)
    return [nome for nome in nomes if not inspetor.has_table(nome)]
