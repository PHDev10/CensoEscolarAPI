"""Testes de indicadores por UF e resumo por município (somente leitura)."""
from sqlalchemy import text

from teste_util import conferir, engine, requisitar, resumo

# Valores da Paraíba e de João Pessoa conferidos por consulta direta ao banco
PARAIBA = {
    "qt_instituicao_ensino": 4624,
    "qt_internet": 4379,
    "qt_biblioteca": 1502,
    "qt_lab_informatica": 866,
    "qt_quadra_esportes": 1164,
    "qt_acessibilidade": 3785,
    "qt_agua_potavel": 4595,
    "qt_esgoto": 4584,
}
JOAO_PESSOA = {"qt_instituicao_ensino": 495, "qt_matricula": 179035}


def testar_indicadores():
    status, corpo, _ = requisitar("GET", "/instituicoesensino/indicadores?co_uf=25")
    conferir("indicadores da Paraíba", status == 200 and corpo == PARAIBA)
    singular = requisitar("GET", "/instituicaoensino/indicadores?co_uf=25")
    conferir(
        "alias singular dos indicadores", singular[0] == 200 and singular[1] == corpo
    )


def testar_indicadores_invalidos():
    casos = (
        ("co_uf ausente", "/instituicoesensino/indicadores", 400),
        ("co_uf=abc", "/instituicoesensino/indicadores?co_uf=abc", 400),
        ("co_uf negativo", "/instituicoesensino/indicadores?co_uf=-1", 400),
        ("co_uf inexistente", "/instituicoesensino/indicadores?co_uf=99", 404),
    )
    for descricao, caminho, esperado in casos:
        status = requisitar("GET", caminho)[0]
        conferir(f"{descricao} retorna {esperado}", status == esperado)


def testar_resumo_do_municipio():
    status, corpo, _ = requisitar("GET", "/municipios/2507507/resumo")
    conferir("resumo de João Pessoa", status == 200 and corpo == JOAO_PESSOA)
    singular = requisitar("GET", "/municipio/2507507/resumo")
    conferir("alias singular do resumo", singular[0] == 200 and singular[1] == corpo)
    status = requisitar("GET", "/municipios/9999999/resumo")[0]
    conferir("município inexistente retorna 404", status == 404)


def testar_soma_dos_municipios_da_paraiba():
    consulta = text(
        "SELECT coalesce(sum(n), 0) FROM ("
        " SELECT count(i.id) AS n FROM tb_municipio m"
        " LEFT JOIN tb_instituicao_ensino i"
        "  ON i.co_municipio = m.co_municipio AND i.ativo = 1"
        " WHERE m.co_uf = 25 GROUP BY m.co_municipio) por_municipio"
    )
    with engine.connect() as conexao:
        soma = conexao.scalar(consulta)
    total = requisitar("GET", "/instituicoesensino/indicadores?co_uf=25")[1]
    conferir(
        "soma dos municípios da PB bate com o total da UF",
        soma == total["qt_instituicao_ensino"],
    )


testar_indicadores()
testar_indicadores_invalidos()
testar_resumo_do_municipio()
testar_soma_dos_municipios_da_paraiba()
resumo()
