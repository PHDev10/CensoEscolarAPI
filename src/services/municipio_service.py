from helpers.logger import logger
from repositories.municipio_repository import MunicipioRepository
from services.base_service import BaseService
from services.excecoes import NaoEncontradoError


class MunicipioService(BaseService):
    def __init__(self, repositorio=None):
        super().__init__(repositorio or MunicipioRepository())

    def resumo(self, co_municipio):
        with self._erro_interno("Erro interno ao resumir o município"):
            if self.repositorio.obter(co_municipio) is None:
                raise NaoEncontradoError("Município não encontrado")
            quantidade, matriculas = self.repositorio.resumir(co_municipio)

        logger.info("Resumo do município %s calculado", co_municipio)
        return {"qt_instituicao_ensino": quantidade, "qt_matricula": matriculas}
