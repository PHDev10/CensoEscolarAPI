from sqlalchemy import func, select

from helpers.database import db
from models import CAMPOS_INDICADORES, InstituicaoEnsino, Uf


class IndicadorRepository:
    def obter_uf(self, co_uf):
        return db.session.scalar(select(Uf).where(Uf.co_uf == co_uf))

    def somar_por_uf(self, co_uf):
        """Uma única consulta: total de instituições ativas e soma de cada indicador"""
        somas = [
            func.coalesce(func.sum(getattr(InstituicaoEnsino, campo)), 0)
            for campo in CAMPOS_INDICADORES
        ]
        consulta = select(func.count(InstituicaoEnsino.id), *somas).where(
            InstituicaoEnsino.co_uf == co_uf, InstituicaoEnsino.ativo == 1
        )
        total, *valores = db.session.execute(consulta).one()
        return int(total), [int(valor) for valor in valores]
