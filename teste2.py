from teste_util import conferir, contar_linhas, requisitar, resumo

NOVO = {
    "co_curso": 9999901,
    "no_curso": "CURSO DE TESTE",
    "co_area": 9000,
    "no_area": "Área de teste",
}
ids_criados = []


def criar_curso(corpo):
    status, curso, _ = requisitar("POST", "/cursos", corpo)
    if status == 201:
        ids_criados.append(curso["id"])
    return status, curso


def testar_listagem():
    status, cursos, total = requisitar("GET", "/cursos?limit=5")
    conferir(
        "lista cursos paginados", status == 200 and len(cursos) == 5 and int(total) > 5
    )
    conferir("page=0 retorna 400", requisitar("GET", "/cursos?page=0")[0] == 400)
    conferir("curso inexistente retorna 404", requisitar("GET", "/cursos/0")[0] == 404)
    conferir("id não numérico retorna 404", requisitar("GET", "/cursos/abc")[0] == 404)


def testar_criar_curso():
    status, curso = criar_curso(NOVO)
    conferir(
        "cria curso",
        status == 201 and curso["ativo"] is True and NOVO.items() <= curso.items(),
    )
    status, lido, _ = requisitar("GET", f"/cursos/{curso['id']}")
    conferir("GET devolve o curso criado", status == 200 and lido == curso)
    status, sem_area = criar_curso({"co_curso": 9999902, "no_curso": "SEM AREA"})
    conferir(
        "cria curso sem área",
        status == 201 and sem_area["co_area"] is None and sem_area["no_area"] is None,
    )
    conferir("co_curso repetido retorna 409", criar_curso(NOVO)[0] == 409)
    return curso["id"], sem_area["id"]


def testar_criacao_invalida():
    base = {"co_curso": 9999909, "no_curso": "NAO DEVE EXISTIR"}
    casos = (
        ("sem corpo", None),
        ("sem co_curso", {"no_curso": "SEM CODIGO"}),
        ("sem no_curso", {"co_curso": 9999909}),
        ("co_curso como texto", {**base, "co_curso": "123"}),
        ("co_curso booleano", {**base, "co_curso": True}),
        ("no_curso em branco", {**base, "no_curso": "   "}),
        ("no_curso numérico", {**base, "no_curso": 10}),
        ("co_area como texto", {**base, "co_area": "x"}),
        ("no_area numérico", {**base, "no_area": 5}),
    )
    for descricao, corpo in casos:
        conferir(f"POST {descricao} retorna 400", criar_curso(corpo)[0] == 400)


def testar_atualizar_curso(id_curso):
    rota = f"/cursos/{id_curso}"
    status, curso, _ = requisitar(
        "PUT", rota, {"no_curso": "ALTERADO", "co_area": 9001}
    )
    conferir(
        "atualiza curso sem apagar os outros campos",
        status == 200
        and curso["no_curso"] == "ALTERADO"
        and curso["co_area"] == 9001
        and curso["no_area"] == NOVO["no_area"],
    )
    status = requisitar(
        "PUT", rota, {"co_curso": NOVO["co_curso"], "no_area": "Outra"}
    )[0]
    conferir("PUT repetindo o mesmo co_curso é aceito", status == 200)
    status, erro, _ = requisitar("PUT", rota, {"co_curso": 9999909})
    conferir(
        "PUT mudando co_curso retorna 400",
        status == 400
        and erro == {"erro": "Não é permitido alterar o 'co_curso' do curso"},
    )
    conferir("PUT com corpo vazio retorna 400", requisitar("PUT", rota, {})[0] == 400)
    conferir(
        "PUT com no_curso vazio retorna 400",
        requisitar("PUT", rota, {"no_curso": ""})[0] == 400,
    )
    status = requisitar("PUT", "/cursos/0", {"no_curso": "FANTASMA"})[0]
    conferir("PUT de curso inexistente retorna 404", status == 404)


def testar_exclusao_logica(id_curso):
    rota = f"/cursos/{id_curso}"
    status = requisitar("DELETE", f"{rota}?tipo=invalido")[0]
    conferir("tipo de exclusão inválido retorna 400", status == 400)
    status, corpo, _ = requisitar("DELETE", rota)
    conferir(
        "DELETE sem tipo faz exclusão lógica",
        status == 200
        and corpo["tipo"] == "logico"
        and corpo["curso"]["id"] == id_curso,
    )
    conferir("curso inativo retorna 404", requisitar("GET", rota)[0] == 404)
    conferir("excluir de novo retorna 404", requisitar("DELETE", rota)[0] == 404)
    conferir(
        "PUT em curso inativo retorna 404",
        requisitar("PUT", rota, {"no_curso": "X"})[0] == 404,
    )
    conferir("co_curso de inativo continua dando 409", criar_curso(NOVO)[0] == 409)
    conferir(
        "excluir curso inexistente retorna 404",
        requisitar("DELETE", "/cursos/0")[0] == 404,
    )


def testar_exclusao_fisica(id_inativo, id_ativo):
    for id_curso, situacao in ((id_inativo, "inativo"), (id_ativo, "ativo")):
        status, corpo, _ = requisitar("DELETE", f"/cursos/{id_curso}?tipo=fisico")
        conferir(
            f"exclusão física de curso {situacao}",
            status == 200 and corpo["tipo"] == "fisico",
        )
    status = requisitar("DELETE", f"/cursos/{id_ativo}?tipo=fisico")[0]
    conferir("exclusão física repetida retorna 404", status == 404)


antes = contar_linhas()
try:
    testar_listagem()
    id_completo, id_sem_area = testar_criar_curso()
    testar_criacao_invalida()
    testar_atualizar_curso(id_completo)
    testar_exclusao_logica(id_completo)
    testar_exclusao_fisica(id_completo, id_sem_area)
finally:
    for id_criado in ids_criados:
        requisitar("DELETE", f"/cursos/{id_criado}?tipo=fisico")
conferir("contagens das tabelas voltaram às iniciais", contar_linhas() == antes)
resumo()
