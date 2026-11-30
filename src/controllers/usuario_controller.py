from flask import request
from flask_restful import Resource

from controllers.respostas import resposta_json, resposta_lista
from serializers import dump
from services.usuario_service import UsuarioService

service = UsuarioService()

SERIALIZACAO = {"booleanos": ("ativo",), "renomear": {"ativo_usuario": "ativo"}}


class UsuariosResource(Resource):
    def get(self):
        registros, total = service.listar(
            request.args.get("page"), request.args.get("limit")
        )
        return resposta_lista(registros, SERIALIZACAO, total=total)

    def post(self):
        criado = service.criar(request.get_json(silent=True))
        return resposta_json(dump(criado, **SERIALIZACAO), 201)


class UsuarioResource(Resource):
    def get(self, id_usuario):
        usuario = service.obter(id_usuario)
        return resposta_json(dump(usuario, **SERIALIZACAO))

    def put(self, id_usuario):
        atualizado = service.atualizar(id_usuario, request.get_json(silent=True))
        return resposta_json(dump(atualizado, **SERIALIZACAO))

    def delete(self, id_usuario):
        tipo = request.args.get("tipo", "logico")
        removido, mensagem = service.remover(id_usuario, tipo)
        return resposta_json(
            {
                "mensagem": mensagem,
                "tipo": tipo,
                "usuario": dump(removido, **SERIALIZACAO),
            }
        )
