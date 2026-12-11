from flask import request
from flask_restful import Resource

from controllers.respostas import resposta_json
from services.indicador_service import IndicadorService

service = IndicadorService()


class IndicadoresResource(Resource):
    """Totais de instituições e de indicadores de infraestrutura de uma UF"""

    def get(self):
        return resposta_json(service.indicadores_da_uf(request.args.get("co_uf")))
