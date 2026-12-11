from flask import jsonify

from serializers import dump


def resposta_json(dados, status=200):
    resposta = jsonify(dados)
    resposta.status_code = status
    return resposta


def resposta_lista(registros, serializacao, total):
    resposta = resposta_json(dump(registros, many=True, **serializacao))
    resposta.headers["X-Total-Count"] = str(total)
    return resposta
