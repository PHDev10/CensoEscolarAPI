from helpers.logger import logger
from repositories.curso_repository import CursoRepository
from services.base_service import BaseService, eh_inteiro_nao_negativo
from services.excecoes import ConflitoError, NaoEncontradoError, ValidacaoError

NAO_ENCONTRADO = "Curso não encontrado"
CAMPOS_EDITAVEIS = ("no_curso", "co_area", "no_area")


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
        total = self.repositorio.contar_instituicoes_do_curso(curso.id)
        registros = self.repositorio.listar_instituicoes_do_curso(curso.id, page, limit)
        return registros, total

    def criar(self, corpo):
        self._validar_corpo(corpo)
        co_curso = corpo.get("co_curso")
        if not eh_inteiro_nao_negativo(co_curso):
            raise ValidacaoError(
                "O campo 'co_curso' é obrigatório e deve ser um número inteiro"
            )
        self._validar_nome(corpo.get("no_curso"))
        self._validar_area(corpo)

        dados = {c: corpo[c] for c in CAMPOS_EDITAVEIS if c in corpo}
        dados["co_curso"] = co_curso
        with self._erro_interno("Erro interno ao salvar o curso"):
            # a coluna é UNIQUE: um curso inativo também ocupa o código
            if self.repositorio.obter_por_codigo(co_curso) is not None:
                raise ConflitoError(f"Já existe um curso com co_curso {co_curso}")
            curso = self.repositorio.inserir(dados)
        logger.info("Curso %s criado (co_curso %s)", curso.id, co_curso)
        return curso

    def atualizar(self, id_curso, corpo):
        self._validar_corpo(corpo)
        with self._erro_interno("Erro interno ao atualizar o curso"):
            atual = self.obter(id_curso)
            if "co_curso" in corpo and corpo["co_curso"] != atual.co_curso:
                raise ValidacaoError("Não é permitido alterar o 'co_curso' do curso")
            if "no_curso" in corpo:
                self._validar_nome(corpo["no_curso"])
            self._validar_area(corpo)

            dados = {c: corpo[c] for c in CAMPOS_EDITAVEIS if c in corpo}
            atualizado = self.repositorio.atualizar(id_curso, dados)
        if atualizado is None:
            raise NaoEncontradoError(NAO_ENCONTRADO)
        logger.info("Curso %s atualizado", id_curso)
        return atualizado

    def remover(self, id_curso, tipo):
        self._validar_tipo_delete(tipo)

        with self._erro_interno("Erro interno ao remover o curso"):
            removido = self.repositorio.remover(id_curso, tipo=tipo)
        if removido is None:
            raise NaoEncontradoError(NAO_ENCONTRADO)

        logger.info("Curso %s removido (delete %s)", id_curso, tipo)
        mensagem = (
            "Curso excluído logicamente (ativo = 0)"
            if tipo == "logico"
            else "Curso excluído fisicamente do banco de dados"
        )
        return removido, mensagem

    @staticmethod
    def _validar_nome(no_curso):
        if not isinstance(no_curso, str) or not no_curso.strip():
            raise ValidacaoError(
                "O campo 'no_curso' é obrigatório e deve ser um texto não vazio"
            )

    @staticmethod
    def _validar_area(corpo):
        co_area = corpo.get("co_area")
        if co_area is not None and not eh_inteiro_nao_negativo(co_area):
            raise ValidacaoError("O campo 'co_area' deve ser um número inteiro")
        no_area = corpo.get("no_area")
        if no_area is not None and not isinstance(no_area, str):
            raise ValidacaoError("O campo 'no_area' deve ser um texto")
