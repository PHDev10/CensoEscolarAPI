import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
from sqlalchemy import create_engine, text

from helpers.database import montar_url

BASE_URL = "http://127.0.0.1:5000"
TABELAS = (
    "tb_curso_tecnico",
    "tb_instituicao_curso",
    "tb_instituicao_ensino",
    "tb_usuario",
)

engine = create_engine(montar_url())
total = 0
falhas = []


def requisitar(metodo, caminho, corpo=None):
    dados = None if corpo is None else json.dumps(corpo).encode()
    cabecalhos = {"Content-Type": "application/json"} if dados else {}
    pedido = urllib.request.Request(
        BASE_URL + caminho, data=dados, headers=cabecalhos, method=metodo
    )
    try:
        resposta = urllib.request.urlopen(pedido)
    except urllib.error.HTTPError as erro:
        resposta = erro
    with resposta:
        total_registros = resposta.headers.get("X-Total-Count")
        return resposta.status, json.loads(resposta.read()), total_registros


def conferir(descricao, condicao):
    global total
    total += 1
    print(f"{'OK   ' if condicao else 'FALHA'} {descricao}")
    if not condicao:
        falhas.append(descricao)


def resumo():
    print(f"\nResultado: {total - len(falhas)}/{total} verificações passaram")
    for falha in falhas:
        print(f"  falhou: {falha}")
    sys.exit(1 if falhas else 0)


def contar_linhas():
    with engine.connect() as conexao:
        return {
            tabela: conexao.scalar(text(f"SELECT count(*) FROM {tabela}"))
            for tabela in TABELAS
        }
