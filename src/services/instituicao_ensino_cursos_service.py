from repositories.instituicao_ensino_repository import InstituicaoEnsinoRepository
from services.base_service import BaseService
from services.excecoes import NaoEncontradoError
from services.instituicao_ensino_service import NAO_ENCONTRADA


class InstituicaoEnsinoCursosService(BaseService):
    limit_padrao = 100

    def __init__(self, repositorio=None):
        super().__init__(repositorio or InstituicaoEnsinoRepository())

    def listar_cursos(self, co_entidade, page=None, limit=None):
        """Retorna (cursos, total) de uma instituição ativa.

        A instituição é localizada por co_entidade; a ligação com os cursos usa
        instituicoes.id, porque co_entidade não é único no banco.
        """
        instituicao = self.repositorio.obter(co_entidade)
        if instituicao is None:
            raise NaoEncontradoError(NAO_ENCONTRADA)
        page, limit = self._ler_paginacao(page, limit)
        total = self.repositorio.contar_cursos(instituicao["id"])
        return self.repositorio.listar_cursos(instituicao["id"], page, limit), total
