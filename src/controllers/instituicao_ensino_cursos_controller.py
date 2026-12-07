from flask import request
from flask_restful import Resource

from controllers.curso_controller import SERIALIZACAO
from controllers.respostas import resposta_lista
from services.instituicao_ensino_cursos_service import InstituicaoEnsinoCursosService

service = InstituicaoEnsinoCursosService()


class InstituicaoEnsinoCursosController(Resource):
    def get(self, co_entidade):
        registros, total = service.listar_cursos(
            co_entidade, request.args.get("page"), request.args.get("limit")
        )
        return resposta_lista(registros, SERIALIZACAO, total=total)
