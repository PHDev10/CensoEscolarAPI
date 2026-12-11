from repositories.curso_repository import CursoRepository
from repositories.instituicao_curso_repository import InstituicaoCursoRepository
from repositories.instituicao_ensino_repository import InstituicaoEnsinoRepository
from services.base_service import BaseService, eh_inteiro, eh_inteiro_nao_negativo
from services.excecoes import ConflitoError, NaoEncontradoError, ValidacaoError
from services.instituicao_ensino_service import NAO_ENCONTRADA

VINCULO_NAO_ENCONTRADO = "Curso não encontrado nesta instituição"
CAMPOS_VINCULO = ("ano_censo", "qt_cursos", "qt_matriculas")


def _combinar(curso, vinculo):
    item = {
        atributo.key: getattr(curso, atributo.key)
        for atributo in curso.__mapper__.column_attrs
    }
    item.update({campo: getattr(vinculo, campo) for campo in CAMPOS_VINCULO})
    return item


class InstituicaoEnsinoCursosService(BaseService):
    limit_padrao = 100

    def __init__(self, repositorio=None, vinculos=None, cursos=None):
        super().__init__(repositorio or InstituicaoEnsinoRepository())
        self.vinculos = vinculos or InstituicaoCursoRepository()
        self.cursos = cursos or CursoRepository()

    def listar_cursos(self, co_entidade, page=None, limit=None):
        instituicao = self._obter_instituicao(co_entidade)
        page, limit = self._ler_paginacao(page, limit)
        total = self.repositorio.contar_cursos(instituicao.id)
        pares = self.repositorio.listar_cursos(instituicao.id, page, limit)
        return [_combinar(curso, vinculo) for curso, vinculo in pares], total

    def obter_vinculo(self, co_entidade, id_curso):
        instituicao = self._obter_instituicao(co_entidade)
        return _combinar(*self._obter_par(instituicao.id, id_curso))

    def criar_vinculo(self, co_entidade, corpo):
        with self._erro_interno("Erro interno ao associar o curso à instituição"):
            instituicao = self._obter_instituicao(co_entidade)
            self._validar_corpo(corpo)
            campos = self._ler_campos_vinculo(corpo)
            campos.setdefault("qt_cursos", 1)
            curso = self._localizar_curso(corpo)

            if self.vinculos.obter(instituicao.id, curso.id) is not None:
                raise ConflitoError("O curso já está associado a esta instituição")
            curso_id = curso.id
            vinculo = self.vinculos.inserir(instituicao.id, curso_id, campos)
            return _combinar(self.cursos.obter(curso_id), vinculo)

    def atualizar_vinculo(self, co_entidade, id_curso, corpo):
        with self._erro_interno("Erro interno ao atualizar o curso da instituição"):
            instituicao_id = self._obter_instituicao(co_entidade).id
            self._obter_par(instituicao_id, id_curso)
            self._validar_corpo(corpo)
            campos = self._ler_campos_vinculo(corpo)
            vinculo = self.vinculos.atualizar(instituicao_id, id_curso, campos)
            if vinculo is None:
                raise NaoEncontradoError(VINCULO_NAO_ENCONTRADO)
            return _combinar(self.cursos.obter(id_curso), vinculo)

    def remover_vinculo(self, co_entidade, id_curso):
        with self._erro_interno("Erro interno ao remover o curso da instituição"):
            instituicao_id = self._obter_instituicao(co_entidade).id
            anterior = _combinar(*self._obter_par(instituicao_id, id_curso))
            if not self.vinculos.remover(instituicao_id, id_curso):
                raise NaoEncontradoError(VINCULO_NAO_ENCONTRADO)
            return anterior

    def _obter_instituicao(self, co_entidade):
        instituicao = self.repositorio.obter(co_entidade)
        if instituicao is None:
            raise NaoEncontradoError(NAO_ENCONTRADA)
        return instituicao

    def _obter_par(self, instituicao_id, id_curso):
        vinculo = self.vinculos.obter(instituicao_id, id_curso)
        curso = self.cursos.obter(id_curso) if vinculo is not None else None
        if curso is None:
            raise NaoEncontradoError(VINCULO_NAO_ENCONTRADO)
        return curso, vinculo

    def _localizar_curso(self, corpo):
        chaves = [c for c in ("co_curso", "id_curso") if c in corpo]
        if len(chaves) != 1:
            raise ValidacaoError("Informe exatamente um entre 'co_curso' e 'id_curso'")
        chave = chaves[0]
        valor = corpo[chave]
        if not eh_inteiro(valor):
            raise ValidacaoError(f"O campo '{chave}' deve ser um número inteiro")

        if chave == "co_curso":
            curso = self.cursos.obter_por_codigo(valor)
        else:
            curso = self.cursos.obter(valor)
        if curso is None or not curso.ativo:
            raise ValidacaoError(f"Não existe curso ativo com {chave} {valor}")
        return curso

    @staticmethod
    def _ler_campos_vinculo(corpo):
        campos = {c: corpo[c] for c in CAMPOS_VINCULO if c in corpo}
        for campo, valor in campos.items():
            if not eh_inteiro_nao_negativo(valor):
                raise ValidacaoError(
                    f"O campo '{campo}' deve ser um número inteiro maior ou igual a 0"
                )
        return campos
