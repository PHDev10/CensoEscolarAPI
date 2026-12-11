from flask import request
from flask_restful import Resource

from controllers.curso_controller import SERIALIZACAO
from controllers.respostas import resposta_json, resposta_lista
from serializers import dump
from services.instituicao_ensino_cursos_service import InstituicaoEnsinoCursosService

service = InstituicaoEnsinoCursosService()


class InstituicaoEnsinoCursosController(Resource):
    """Coleção de cursos de uma instituição"""

    def get(self, co_entidade):
        registros, total = service.listar_cursos(
            co_entidade, request.args.get("page"), request.args.get("limit")
        )
        return resposta_lista(registros, SERIALIZACAO, total=total)

    def post(self, co_entidade):
        criado = service.criar_vinculo(co_entidade, request.get_json(silent=True))
        return resposta_json(dump(criado, **SERIALIZACAO), 201)


class InstituicaoEnsinoCursoController(Resource):
    """Um curso específico de uma instituição (o vínculo)"""

    def get(self, co_entidade, id_curso):
        vinculo = service.obter_vinculo(co_entidade, id_curso)
        return resposta_json(dump(vinculo, **SERIALIZACAO))

    def put(self, co_entidade, id_curso):
        atualizado = service.atualizar_vinculo(
            co_entidade, id_curso, request.get_json(silent=True)
        )
        return resposta_json(dump(atualizado, **SERIALIZACAO))

    def delete(self, co_entidade, id_curso):
        removido = service.remover_vinculo(co_entidade, id_curso)
        return resposta_json(
            {"mensagem": "Vínculo removido", "curso": dump(removido, **SERIALIZACAO)}
        )
