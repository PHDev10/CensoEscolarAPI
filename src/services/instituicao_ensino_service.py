from helpers.logger import logger
from models import CAMPOS_INDICADORES
from repositories.instituicao_ensino_repository import InstituicaoEnsinoRepository
from services.base_service import BaseService
from services.excecoes import ConflitoError, NaoEncontradoError, ValidacaoError

NAO_ENCONTRADA = "Instituição de ensino não encontrada"


def _eh_inteiro(valor):
    return isinstance(valor, int) and not isinstance(valor, bool)


class InstituicaoEnsinoService(BaseService):
    limit_padrao = 100

    def __init__(self, repositorio=None):
        super().__init__(repositorio or InstituicaoEnsinoRepository())

    def obter(self, co_entidade):
        instituicao = self.repositorio.obter(co_entidade)
        if instituicao is None:
            raise NaoEncontradoError(NAO_ENCONTRADA)
        return instituicao

    def buscar_por_codigo(self, codigo):
        if not codigo.isdigit():
            raise ValidacaoError("O parâmetro 'codigo' deve ser um número inteiro")
        return self.obter(int(codigo))

    def criar(self, corpo):
        self._validar_corpo(corpo)

        co_entidade = corpo.get("co_entidade")
        if not _eh_inteiro(co_entidade):
            raise ValidacaoError(
                "O campo 'co_entidade' é obrigatório e deve ser um número inteiro"
            )
        if not corpo.get("no_entidade"):
            raise ValidacaoError("O campo 'no_entidade' é obrigatório")

        dados = self._normalizar_indicadores(corpo)
        with self._erro_interno("Erro interno ao salvar a instituição"):
            self._aplicar_municipio(dados, dados.get("co_municipio"))
            if self.repositorio.existe_ativo("co_entidade", co_entidade):
                raise ConflitoError(
                    f"Já existe uma instituição com co_entidade {co_entidade}"
                )
            return self.repositorio.inserir(dados)

    def atualizar(self, co_entidade, corpo):
        self._validar_corpo(corpo)
        if "co_entidade" in corpo and corpo["co_entidade"] != co_entidade:
            raise ValidacaoError(
                "Não é permitido alterar o 'co_entidade' da instituição"
            )

        dados = self._normalizar_indicadores(corpo)
        with self._erro_interno("Erro interno ao atualizar a instituição"):
            atual = self.obter(co_entidade)
            if "co_municipio" in dados:
                self._aplicar_municipio(dados, dados["co_municipio"])
            elif "co_uf" in dados:
                self._validar_uf(dados["co_uf"], atual.co_municipio)
            atualizada = self.repositorio.atualizar(co_entidade, dados)
        if atualizada is None:
            raise NaoEncontradoError(NAO_ENCONTRADA)
        return atualizada

    def remover(self, co_entidade, tipo):
        self._validar_tipo_delete(tipo)

        with self._erro_interno("Erro interno ao remover a instituição"):
            removida = self.repositorio.remover(co_entidade, tipo=tipo)
        if removida is None:
            raise NaoEncontradoError(NAO_ENCONTRADA)

        logger.info("Instituição %s removida (delete %s)", co_entidade, tipo)
        mensagem = (
            "Instituição excluída logicamente (ativo = 0)"
            if tipo == "logico"
            else "Instituição excluída fisicamente do banco de dados"
        )
        return removida, mensagem

    @staticmethod
    def _normalizar_indicadores(corpo):
        """Cópia do corpo com os campos is_* enviados convertidos para 0/1."""
        dados = dict(corpo)
        for campo in CAMPOS_INDICADORES:
            if campo not in dados:
                continue
            valor = dados[campo]
            if not isinstance(valor, int) or valor not in (0, 1):
                raise ValidacaoError(f"O campo '{campo}' deve ser 0, 1, true ou false")
            dados[campo] = int(valor)
        return dados

    def _aplicar_municipio(self, dados, co_municipio):
        """Valida o município e a UF e completa co_uf, no_uf e no_municipio."""
        if not _eh_inteiro(co_municipio):
            raise ValidacaoError(
                "O campo 'co_municipio' é obrigatório e deve ser um número inteiro"
            )
        municipio = self.repositorio.obter_municipio(co_municipio)
        if municipio is None:
            raise ValidacaoError(f"Não existe município com co_municipio {co_municipio}")

        if dados.get("co_uf") is not None:
            self._validar_uf(dados["co_uf"], co_municipio)
        dados["co_uf"] = municipio.co_uf
        if not dados.get("no_municipio"):
            dados["no_municipio"] = municipio.no_municipio
        if not dados.get("no_uf"):
            dados["no_uf"] = self.repositorio.obter_uf(municipio.co_uf).no_uf

    def _validar_uf(self, co_uf, co_municipio):
        """A UF deve existir e ser a do município (quando houver município)."""
        if not _eh_inteiro(co_uf) or self.repositorio.obter_uf(co_uf) is None:
            raise ValidacaoError(f"Não existe UF com co_uf {co_uf}")
        if co_municipio is None:
            return
        municipio = self.repositorio.obter_municipio(co_municipio)
        if municipio.co_uf != co_uf:
            raise ValidacaoError(
                f"O co_uf {co_uf} não corresponde ao município {co_municipio} "
                f"(co_uf {municipio.co_uf})"
            )
