from flask_restful import Resource

from controllers.respostas import resposta_json
from services.municipio_service import MunicipioService

service = MunicipioService()


class MunicipioResumoResource(Resource):
    """Quantidade de instituições e de matrículas de um município"""

    def get(self, co_municipio):
        return resposta_json(service.resumo(co_municipio))
