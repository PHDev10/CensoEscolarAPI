from sqlalchemy import func, select

from models import CursoTecnico, InstituicaoCurso, InstituicaoEnsino
from repositories.base_repository import BaseRepository


class CursoRepository(BaseRepository):
    modelo = CursoTecnico
    pk = "id"
    ordem_padrao = "id"

    def listar_instituicoes_do_curso(self, curso_id, page, limit):
        """Instituições ativas que oferecem o curso (CursoTecnico.id)."""
        consulta = (
            select(InstituicaoEnsino)
            .join(
                InstituicaoCurso,
                InstituicaoCurso.instituicao_id == InstituicaoEnsino.id,
            )
            .where(InstituicaoCurso.curso_id == curso_id, InstituicaoEnsino.ativo == 1)
            .order_by(InstituicaoEnsino.co_entidade, InstituicaoEnsino.id)
            .limit(limit)
            .offset((page - 1) * limit)
        )
        with self._sessao() as sessao:
            return sessao.scalars(consulta).all()

    def contar_instituicoes_do_curso(self, curso_id):
        consulta = (
            select(func.count())
            .select_from(InstituicaoCurso)
            .join(
                InstituicaoEnsino,
                InstituicaoEnsino.id == InstituicaoCurso.instituicao_id,
            )
            .where(InstituicaoCurso.curso_id == curso_id, InstituicaoEnsino.ativo == 1)
        )
        with self._sessao() as sessao:
            return sessao.scalar(consulta)
