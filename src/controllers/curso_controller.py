from flask import request
from flask_restful import Resource

from controllers.instituicao_ensino_controller import (
    SERIALIZACAO as SERIALIZACAO_INSTITUICAO,
)
from controllers.respostas import resposta_json, resposta_lista
from serializers import dump
from services.curso_service import CursoService

service = CursoService()

SERIALIZACAO = {"booleanos": ("ativo",), "renomear": None}


def _paginacao():
    return request.args.get("page"), request.args.get("limit")


class CursosResource(Resource):
    def get(self):
        registros, total = service.listar(*_paginacao())
        return resposta_lista(registros, SERIALIZACAO, total=total)


class CursoResource(Resource):
    def get(self, id_curso):
        return resposta_json(dump(service.obter(id_curso), **SERIALIZACAO))


class InstituicaoCursosResource(Resource):
    def get(self, co_entidade):
        registros, total = service.listar_por_instituicao(co_entidade, *_paginacao())
        return resposta_lista(registros, SERIALIZACAO, total=total)


class CursoInstituicoesResource(Resource):
    def get(self, id_curso):
        registros, total = service.listar_instituicoes_do_curso(
            id_curso, *_paginacao()
        )
        return resposta_lista(registros, SERIALIZACAO_INSTITUICAO, total=total)
