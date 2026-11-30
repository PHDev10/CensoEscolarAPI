from flask import jsonify

from serializers import dump


def resposta_json(dados, status=200):
    """Response JSON pronto, com o status já definido.

    Os Resources devem devolver um Response puro: com uma tupla (Response, status)
    o Flask-RESTful tentaria serializar o Response como JSON.
    """
    resposta = jsonify(dados)
    resposta.status_code = status
    return resposta


def resposta_lista(registros, serializacao, total):
    """Serializa uma lista paginada e expõe o total de registros em X-Total-Count"""
    resposta = resposta_json(dump(registros, many=True, **serializacao))
    resposta.headers["X-Total-Count"] = str(total)
    return resposta
