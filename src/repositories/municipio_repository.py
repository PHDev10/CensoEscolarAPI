from sqlalchemy import func, select

from helpers.database import db
from models import InstituicaoEnsino, Municipio


class MunicipioRepository:
    def obter(self, co_municipio):
        consulta = select(Municipio).where(Municipio.co_municipio == co_municipio)
        return db.session.scalar(consulta)

    def resumir(self, co_municipio):
        """Instituições ativas do município e soma das matrículas da educação básica"""
        consulta = select(
            func.count(InstituicaoEnsino.id),
            func.coalesce(func.sum(InstituicaoEnsino.qt_mat_bas), 0),
        ).where(
            InstituicaoEnsino.co_municipio == co_municipio,
            InstituicaoEnsino.ativo == 1,
        )
        quantidade, matriculas = db.session.execute(consulta).one()
        return int(quantidade), int(matriculas)
