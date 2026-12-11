from helpers.logger import logger
from repositories.indicador_repository import IndicadorRepository
from services.base_service import BaseService
from services.excecoes import NaoEncontradoError, ValidacaoError

NOMES_DAS_SOMAS = (
    "qt_internet",
    "qt_biblioteca",
    "qt_lab_informatica",
    "qt_quadra_esportes",
    "qt_acessibilidade",
    "qt_agua_potavel",
    "qt_esgoto",
)


class IndicadorService(BaseService):
    def __init__(self, repositorio=None):
        super().__init__(repositorio or IndicadorRepository())

    def indicadores_da_uf(self, co_uf):
        co_uf = self._ler_co_uf(co_uf)

        with self._erro_interno("Erro interno ao calcular os indicadores"):
            if self.repositorio.obter_uf(co_uf) is None:
                raise NaoEncontradoError("UF não encontrada")
            total, somas = self.repositorio.somar_por_uf(co_uf)
        if total == 0:
            raise NaoEncontradoError(
                "Não há instituições carregadas para a UF informada"
            )

        logger.info("Indicadores da UF %s calculados (%s instituições)", co_uf, total)
        return {"qt_instituicao_ensino": total, **dict(zip(NOMES_DAS_SOMAS, somas))}

    @staticmethod
    def _ler_co_uf(valor):
        if valor is None or not (valor.isascii() and valor.isdigit()):
            raise ValidacaoError(
                "O parâmetro 'co_uf' é obrigatório e deve ser um número inteiro"
            )
        return int(valor)
