from teste_util import conferir, contar_linhas, requisitar, resumo

ROTA = "/instituicoesensino"
CODIGO = 25999997
ITEM = f"{ROTA}/{CODIGO}"
JOAO_PESSOA = 2507507
NOVA = {
    "co_entidade": CODIGO,
    "no_entidade": "ESCOLA DE TESTES",
    "sg_uf": "PB",
    "co_municipio": JOAO_PESSOA,
}


def testar_listagem():
    status, pagina1, total = requisitar("GET", f"{ROTA}?limit=2")
    conferir("lista instituições", status == 200 and len(pagina1) == 2)
    status, pagina2, total2 = requisitar("GET", f"{ROTA}?limit=2&page=2")
    conferir(
        "segunda página traz outros registros", status == 200 and pagina2 != pagina1
    )
    conferir(
        "X-Total-Count é o total, não o da página", total == total2 and int(total) > 2
    )


def testar_busca():
    for caminho, esperado in (
        (f"{ROTA}?codigo=25096850", 200),
        (f"{ROTA}?codigo=99999999", 404),
        (f"{ROTA}?codigo=abc", 400),
        (f"{ROTA}/25139401", 200),
        (f"{ROTA}/0", 404),
    ):
        conferir(
            f"GET {caminho} retorna {esperado}",
            requisitar("GET", caminho)[0] == esperado,
        )


def testar_criacao_invalida():
    sem_codigo = {
        chave: valor for chave, valor in NOVA.items() if chave != "co_entidade"
    }
    sem_municipio = {
        chave: valor for chave, valor in NOVA.items() if chave != "co_municipio"
    }
    casos = (
        ("sem corpo", None),
        ("sem co_entidade", sem_codigo),
        ("sem co_municipio", sem_municipio),
        ("co_municipio inexistente", {**NOVA, "co_municipio": 9999999}),
        ("co_municipio como texto", {**NOVA, "co_municipio": str(JOAO_PESSOA)}),
        ("co_uf diferente do município", {**NOVA, "co_uf": 26}),
        ("co_uf inexistente", {**NOVA, "co_uf": 99}),
        ("indicador igual a 2", {**NOVA, "is_internet": 2}),
        ("indicador como texto", {**NOVA, "is_esgoto": "sim"}),
    )
    for descricao, corpo in casos:
        conferir(
            f"POST {descricao} retorna 400", requisitar("POST", ROTA, corpo)[0] == 400
        )


def testar_criacao():
    indicadores = {"is_internet": True, "is_biblioteca": 1, "is_esgoto": False}
    status, criada, _ = requisitar("POST", ROTA, {**NOVA, **indicadores})
    conferir("cria instituição", status == 201)
    conferir(
        "preenche co_uf, no_uf e no_municipio pelo município",
        criada["co_uf"] == 25
        and criada["no_uf"]
        and criada["no_municipio"] == "João Pessoa",
    )
    marcados = {
        campo: valor for campo, valor in criada.items() if campo.startswith("is_")
    }
    verdadeiros = {campo for campo, valor in marcados.items() if valor is True}
    conferir(
        "os 7 indicadores voltam como booleanos",
        len(marcados) == 7
        and all(isinstance(valor, bool) for valor in marcados.values())
        and verdadeiros == {"is_internet", "is_biblioteca"},
    )
    conferir("GET devolve o mesmo que o POST", requisitar("GET", ITEM)[1] == criada)
    conferir("código repetido retorna 409", requisitar("POST", ROTA, NOVA)[0] == 409)
    id_repetido = {**NOVA, "co_entidade": 25999996, "id": criada["id"]}
    conferir(
        "id repetido (integridade) retorna 409",
        requisitar("POST", ROTA, id_repetido)[0] == 409,
    )


def testar_atualizacao():
    mudancas = {"no_entidade": "ESCOLA ATUALIZADA", "qt_mat_bas": 100}
    conferir("atualiza instituição", requisitar("PUT", ITEM, mudancas)[0] == 200)
    salva = requisitar("GET", ITEM)[1]
    conferir(
        "atualização foi gravada",
        salva["no_entidade"] == "ESCOLA ATUALIZADA" and salva["qt_mat_bas"] == 100,
    )
    status, salva, _ = requisitar("PUT", ITEM, {"is_agua_potavel": 1, "is_internet": 0})
    conferir(
        "atualiza indicadores",
        status == 200
        and salva["is_agua_potavel"] is True
        and salva["is_internet"] is False,
    )
    casos = (
        ("mudando co_entidade", {"co_entidade": 12345}),
        ("com indicador inválido", {"is_quadra_esportes": "1"}),
        ("com co_municipio inexistente", {"co_municipio": 9999999}),
        ("com co_uf diferente do município", {"co_uf": 26}),
    )
    for descricao, corpo in casos:
        conferir(
            f"PUT {descricao} retorna 400", requisitar("PUT", ITEM, corpo)[0] == 400
        )
    status = requisitar("PUT", f"{ROTA}/0", {"no_entidade": "FANTASMA"})[0]
    conferir("PUT de instituição inexistente retorna 404", status == 404)


def testar_exclusao_logica():
    status, corpo, _ = requisitar("DELETE", ITEM)
    conferir(
        "DELETE sem tipo faz exclusão lógica",
        status == 200 and corpo["tipo"] == "logico",
    )
    conferir("instituição inativa retorna 404", requisitar("GET", ITEM)[0] == 404)
    conferir("excluir de novo retorna 404", requisitar("DELETE", ITEM)[0] == 404)
    conferir(
        "código de inativa pode ser reusado", requisitar("POST", ROTA, NOVA)[0] == 201
    )
    conferir(
        "aceita ?tipo=logico", requisitar("DELETE", f"{ITEM}?tipo=logico")[0] == 200
    )


def testar_exclusao_fisica():
    status, corpo, _ = requisitar("DELETE", f"{ITEM}?tipo=fisico")
    conferir("exclusão física de inativa", status == 200 and corpo["tipo"] == "fisico")
    status = requisitar("DELETE", f"{ITEM}?tipo=fisico")[0]
    conferir("exclusão física repetida retorna 404", status == 404)
    status = requisitar("DELETE", f"{ROTA}/0?tipo=invalido")[0]
    conferir("tipo de exclusão inválido retorna 400", status == 400)


antes = contar_linhas()
try:
    testar_listagem()
    testar_busca()
    testar_criacao_invalida()
    testar_criacao()
    testar_atualizacao()
    testar_exclusao_logica()
    testar_exclusao_fisica()
finally:
    requisitar("DELETE", f"{ITEM}?tipo=fisico")
conferir("contagens das tabelas voltaram às iniciais", contar_linhas() == antes)
resumo()
