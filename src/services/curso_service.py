from repositories.curso_repository import CursoRepository
from services.base_service import BaseService
from services.excecoes import NaoEncontradoError

NAO_ENCONTRADO = "Curso não encontrado"


class CursoService(BaseService):
    limit_padrao = 100

    def __init__(self, repositorio=None):
        super().__init__(repositorio or CursoRepository())

    def obter(self, id_curso):
        curso = self.repositorio.obter(id_curso)
        if curso is None:
            raise NaoEncontradoError(NAO_ENCONTRADO)
        return curso

    def listar_instituicoes_do_curso(self, id_curso, page=None, limit=None):
        curso = self.obter(id_curso)
        page, limit = self._ler_paginacao(page, limit)
        total = self.repositorio.contar_instituicoes_do_curso(curso["id"])
        registros = self.repositorio.listar_instituicoes_do_curso(
            curso["id"], page, limit
        )
        return registros, total
