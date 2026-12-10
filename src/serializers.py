from sqlalchemy import inspect


def _colunas(linha):
    """Dict com as colunas de um objeto ORM (relações ficam de fora) ou de um dict."""
    if isinstance(linha, dict):
        return dict(linha)
    return {
        atributo.key: getattr(linha, atributo.key)
        for atributo in inspect(linha).mapper.column_attrs
    }


def toDict(linha, booleanos=("ativo",), renomear=None):
    if linha is None:
        return None
    registro = _colunas(linha)
    if renomear:
        for origem, destino in renomear.items():
            if origem in registro:
                registro[destino] = registro.pop(origem)
    for campo in booleanos:
        if campo in registro:
            registro[campo] = bool(registro[campo])
    return registro


def dump(dados, many=False, booleanos=("ativo",), renomear=None):
    """Serializa dados para o formato de resposta JSON da API"""
    if many:
        return [toDict(item, booleanos=booleanos, renomear=renomear) for item in dados]
    return toDict(dados, booleanos=booleanos, renomear=renomear)
