from contextlib import contextmanager

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from helpers.database import db
from helpers.logger import logger
from models import InstituicaoCurso


class InstituicaoCursoRepository:
    tabela = InstituicaoCurso.__tablename__

    @contextmanager
    def _sessao(self):
        try:
            yield db.session
        except SQLAlchemyError:
            db.session.rollback()
            logger.error("Falha em uma operação na tabela '%s'", self.tabela)
            raise

    def obter(self, instituicao_id, curso_id):
        consulta = select(InstituicaoCurso).where(
            InstituicaoCurso.instituicao_id == instituicao_id,
            InstituicaoCurso.curso_id == curso_id,
        )
        with self._sessao() as sessao:
            return sessao.scalar(consulta)

    def inserir(self, instituicao_id, curso_id, campos):
        with self._sessao() as sessao:
            sessao.add(
                InstituicaoCurso(
                    instituicao_id=instituicao_id, curso_id=curso_id, **campos
                )
            )
            sessao.commit()
        self._registrar("inserido", instituicao_id, curso_id)
        return self.obter(instituicao_id, curso_id)

    def atualizar(self, instituicao_id, curso_id, campos):
        vinculo = self.obter(instituicao_id, curso_id)
        if vinculo is None:
            return None
        if campos:
            with self._sessao() as sessao:
                for coluna, valor in campos.items():
                    setattr(vinculo, coluna, valor)
                sessao.commit()
            self._registrar("atualizado", instituicao_id, curso_id)
        return self.obter(instituicao_id, curso_id)

    def remover(self, instituicao_id, curso_id):
        vinculo = self.obter(instituicao_id, curso_id)
        if vinculo is None:
            return False
        with self._sessao() as sessao:
            sessao.delete(vinculo)
            sessao.commit()
        self._registrar("removido", instituicao_id, curso_id)
        return True

    def _registrar(self, acao, instituicao_id, curso_id):
        logger.info(
            "Vínculo %s em '%s' (instituição: %s, curso: %s)",
            acao,
            self.tabela,
            instituicao_id,
            curso_id,
        )
