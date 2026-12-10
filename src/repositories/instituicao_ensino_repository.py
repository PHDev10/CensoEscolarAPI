from sqlalchemy import func, select

from models import CursoTecnico, InstituicaoCurso, InstituicaoEnsino, Municipio, Uf
from repositories.base_repository import BaseRepository


class InstituicaoEnsinoRepository(BaseRepository):
    modelo = InstituicaoEnsino
    pk = "co_entidade"
    ordem_padrao = "co_entidade"

    def listar_cursos(self, instituicao_id, page, limit):
        """Cursos ativos ligados a uma instituição (InstituicaoEnsino.id)."""
        consulta = (
            select(CursoTecnico)
            .join(InstituicaoCurso, InstituicaoCurso.curso_id == CursoTecnico.id)
            .where(
                InstituicaoCurso.instituicao_id == instituicao_id,
                CursoTecnico.ativo == 1,
            )
            .order_by(CursoTecnico.id)
            .limit(limit)
            .offset((page - 1) * limit)
        )
        with self._sessao() as sessao:
            return sessao.scalars(consulta).all()

    def contar_cursos(self, instituicao_id):
        consulta = (
            select(func.count())
            .select_from(InstituicaoCurso)
            .join(CursoTecnico, CursoTecnico.id == InstituicaoCurso.curso_id)
            .where(
                InstituicaoCurso.instituicao_id == instituicao_id,
                CursoTecnico.ativo == 1,
            )
        )
        with self._sessao() as sessao:
            return sessao.scalar(consulta)

    def obter_municipio(self, co_municipio):
        consulta = select(Municipio).where(Municipio.co_municipio == co_municipio)
        with self._sessao() as sessao:
            return sessao.scalar(consulta)

    def obter_uf(self, co_uf):
        consulta = select(Uf).where(Uf.co_uf == co_uf)
        with self._sessao() as sessao:
            return sessao.scalar(consulta)
