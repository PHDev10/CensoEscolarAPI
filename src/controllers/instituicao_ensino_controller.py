from flask import request
from flask_restful import Resource

from controllers.respostas import resposta_json, resposta_lista
from models import CAMPOS_INDICADORES
from serializers import dump
from services.instituicao_ensino_service import InstituicaoEnsinoService

service = InstituicaoEnsinoService()

SERIALIZACAO = {"booleanos": ("ativo",) + CAMPOS_INDICADORES, "renomear": None}


class InstituicoesResource(Resource):
    def get(self):
        codigo = request.args.get("codigo")
        if codigo:
            instituicao = service.buscar_por_codigo(codigo)
            return resposta_json(dump(instituicao, **SERIALIZACAO))

        registros, total = service.listar(
            request.args.get("page"), request.args.get("limit")
        )
        return resposta_lista(registros, SERIALIZACAO, total=total)

    def post(self):
        criada = service.criar(request.get_json(silent=True))
        return resposta_json(dump(criada, **SERIALIZACAO), 201)


class InstituicaoResource(Resource):
    def get(self, co_entidade):
        instituicao = service.obter(co_entidade)
        return resposta_json(dump(instituicao, **SERIALIZACAO))

    def put(self, co_entidade):
        atualizada = service.atualizar(co_entidade, request.get_json(silent=True))
        return resposta_json(dump(atualizada, **SERIALIZACAO))

    def delete(self, co_entidade):
        tipo = request.args.get("tipo", "logico")
        removida, mensagem = service.remover(co_entidade, tipo)
        return resposta_json(
            {
                "mensagem": mensagem,
                "tipo": tipo,
                "instituicao": dump(removida, **SERIALIZACAO),
            }
        )
