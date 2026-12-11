from teste_util import conferir, contar_linhas, requisitar, resumo

INST_A, INST_B = 25999997, 25999996
CURSOS_A = f"/instituicoes/{INST_A}/cursos"
CURSOS_B = f"/instituicoes/{INST_B}/cursos"
ids_cursos = []


def preparar_dados():
    for codigo in (INST_A, INST_B):
        corpo = {
            "co_entidade": codigo,
            "no_entidade": "ESCOLA DE VINCULOS",
            "co_municipio": 2507507,
        }
        conferir(
            f"cria instituição {codigo}",
            requisitar("POST", "/instituicoesensino", corpo)[0] == 201,
        )
    for co_curso in (9999901, 9999902, 9999903):
        status, curso, _ = requisitar(
            "POST", "/cursos", {"co_curso": co_curso, "no_curso": "CURSO"}
        )
        conferir(f"cria curso {co_curso}", status == 201)
        ids_cursos.append(curso["id"])


def testar_associar(c1, c2):
    dados = {
        "co_curso": 9999901,
        "ano_censo": 2025,
        "qt_cursos": 2,
        "qt_matriculas": 30,
    }
    status, v1, _ = requisitar("POST", CURSOS_A, dados)
    conferir(
        "associa por co_curso",
        status == 201
        and v1["id"] == c1
        and v1["ano_censo"] == 2025
        and v1["qt_cursos"] == 2
        and v1["qt_matriculas"] == 30,
    )
    status, v2, _ = requisitar("POST", CURSOS_A, {"id_curso": c2})
    conferir(
        "associa por id_curso com valores padrão",
        status == 201
        and v2["ano_censo"] is None
        and v2["qt_cursos"] == 1
        and v2["qt_matriculas"] is None,
    )
    conferir(
        "vínculo duplicado retorna 409",
        requisitar("POST", CURSOS_A, {"id_curso": c1})[0] == 409,
    )
    casos = (
        ("sem corpo", None),
        ("sem co_curso nem id_curso", {"qt_cursos": 1}),
        ("com co_curso e id_curso", {"id_curso": c1, "co_curso": 9999901}),
        ("com co_curso inexistente", {"co_curso": 9999909}),
        ("com id_curso inexistente", {"id_curso": 0}),
        ("com id_curso como texto", {"id_curso": str(c1)}),
        ("com qt_cursos negativo", {"id_curso": c1, "qt_cursos": -1}),
        ("com qt_matriculas como texto", {"id_curso": c1, "qt_matriculas": "10"}),
        ("com ano_censo nulo", {"id_curso": c1, "ano_censo": None}),
    )
    for descricao, corpo in casos:
        conferir(
            f"POST {descricao} retorna 400",
            requisitar("POST", CURSOS_A, corpo)[0] == 400,
        )
    status = requisitar("POST", "/instituicoes/999999999/cursos", {"id_curso": c1})[0]
    conferir("associar a instituição inexistente retorna 404", status == 404)
    return v1, v2


def testar_consultar(v1, v2):
    status, lista, total = requisitar("GET", CURSOS_A)
    conferir(
        "lista cursos com os campos do vínculo",
        status == 200 and lista == [v1, v2] and total == "2",
    )
    for pagina, esperado in ((1, [v1]), (2, [v2]), (3, [])):
        status, lista, total = requisitar("GET", f"{CURSOS_A}?page={pagina}&limit=1")
        conferir(
            f"página {pagina} dos cursos",
            status == 200 and lista == esperado and total == "2",
        )
    for parametro in ("limit=abc", "page=0"):
        conferir(
            f"cursos com {parametro} retorna 400",
            requisitar("GET", f"{CURSOS_A}?{parametro}")[0] == 400,
        )
    status, lista, total = requisitar("GET", CURSOS_B)
    conferir(
        "instituição sem cursos devolve lista vazia",
        status == 200 and lista == [] and total == "0",
    )
    status, vinculo, _ = requisitar("GET", f"{CURSOS_A}/{v1['id']}")
    conferir("lê um vínculo", status == 200 and vinculo == v1)
    status, erro, _ = requisitar("GET", f"{CURSOS_A}/0")
    conferir(
        "vínculo inexistente retorna 404",
        status == 404 and erro == {"erro": "Curso não encontrado nesta instituição"},
    )
    for caminho in (
        "/instituicoes/999999999/cursos",
        f"/instituicoes/999999999/cursos/{v1['id']}",
    ):
        conferir(f"GET {caminho} retorna 404", requisitar("GET", caminho)[0] == 404)


def testar_atualizar(v1):
    rota = f"{CURSOS_A}/{v1['id']}"
    status, editado, _ = requisitar(
        "PUT", rota, {"qt_matriculas": 45, "desconhecido": 1}
    )
    conferir(
        "atualiza só o campo enviado",
        status == 200 and editado == {**v1, "qt_matriculas": 45},
    )
    for corpo in ({}, {"qt_cursos": -1}, {"ano_censo": 2025.5}):
        conferir(
            f"PUT com {corpo} retorna 400", requisitar("PUT", rota, corpo)[0] == 400
        )
    status = requisitar("PUT", f"{CURSOS_A}/0", {"qt_cursos": 3})[0]
    conferir("PUT de vínculo inexistente retorna 404", status == 404)


def testar_remover(v2):
    rota = f"{CURSOS_A}/{v2['id']}"
    status, corpo, _ = requisitar("DELETE", rota)
    conferir(
        "remove vínculo",
        status == 200 and corpo == {"mensagem": "Vínculo removido", "curso": v2},
    )
    conferir("vínculo removido retorna 404", requisitar("GET", rota)[0] == 404)
    conferir("remover de novo retorna 404", requisitar("DELETE", rota)[0] == 404)
    conferir(
        "o curso continua existindo", requisitar("GET", f"/cursos/{v2['id']}")[0] == 200
    )
    conferir(
        "a instituição continua existindo",
        requisitar("GET", f"/instituicoesensino/{INST_A}")[0] == 200,
    )


def testar_aliases_dos_vinculos(c1, c2):
    lista = requisitar("GET", CURSOS_A)
    item = requisitar("GET", f"{CURSOS_A}/{c1}")
    for prefixo in ("instituicoesensino", "instituicaoensino"):
        rota = f"/{prefixo}/{INST_A}/cursos"
        conferir(f"{prefixo}: mesma lista", requisitar("GET", rota) == lista)
        conferir(f"{prefixo}: mesmo vínculo", requisitar("GET", f"{rota}/{c1}") == item)
    singular = f"/instituicaoensino/{INST_A}/cursos"
    conferir(
        "POST pelo singular", requisitar("POST", singular, {"id_curso": c2})[0] == 201
    )
    conferir(
        "PUT pelo singular",
        requisitar("PUT", f"{singular}/{c2}", {"qt_cursos": 4})[0] == 200,
    )
    status = requisitar("DELETE", f"/instituicoesensino/{INST_A}/cursos/{c2}")[0]
    conferir("DELETE pelo plural", status == 200)


def instituicoes_do_curso(id_curso):
    status, lista, total = requisitar("GET", f"/cursos/{id_curso}/instituicoesensino")
    if status != 200:
        return status
    codigos = sorted(item["co_entidade"] for item in lista)
    return codigos if total == str(len(codigos)) else "X-Total-Count errado"


def testar_instituicoes_do_curso(c1, c2):
    conferir(
        "associa C1 também à instituição B",
        requisitar("POST", CURSOS_B, {"id_curso": c1})[0] == 201,
    )
    conferir(
        "associa C2 de novo à instituição A",
        requisitar("POST", CURSOS_A, {"id_curso": c2})[0] == 201,
    )
    conferir(
        "C1 está em duas instituições", instituicoes_do_curso(c1) == [INST_B, INST_A]
    )
    conferir("C2 está só na instituição A", instituicoes_do_curso(c2) == [INST_A])
    conferir(
        "instituições de curso inexistente retorna 404", instituicoes_do_curso(0) == 404
    )


def testar_curso_inativo(c1, c2, c3):
    conferir("associa C3", requisitar("POST", CURSOS_A, {"id_curso": c3})[0] == 201)
    conferir("inativa C3", requisitar("DELETE", f"/cursos/{c3}")[0] == 200)
    conferir(
        "vínculo com curso inativo retorna 404",
        requisitar("GET", f"{CURSOS_A}/{c3}")[0] == 404,
    )
    status = requisitar("POST", CURSOS_A, {"co_curso": 9999903})[0]
    conferir("associar curso inativo retorna 400", status == 400)
    lista = requisitar("GET", CURSOS_A)[1]
    conferir(
        "curso inativo some da lista", [curso["id"] for curso in lista] == [c1, c2]
    )
    conferir(
        "instituições de curso inativo retorna 404", instituicoes_do_curso(c3) == 404
    )


def testar_instituicao_inativa(c1):
    conferir(
        "inativa instituição B",
        requisitar("DELETE", f"/instituicoesensino/{INST_B}")[0] == 200,
    )
    conferir("instituição inativa some do curso", instituicoes_do_curso(c1) == [INST_A])
    for prefixo in ("instituicoes", "instituicoesensino"):
        status = requisitar("GET", f"/{prefixo}/{INST_B}/cursos")[0]
        conferir(f"{prefixo}: cursos de instituição inativa retorna 404", status == 404)


def contar_vinculos():
    return contar_linhas()["tb_instituicao_curso"]


def testar_exclusao_fisica(c1, c2):
    vinculos = contar_vinculos()
    conferir(
        "apaga curso C1", requisitar("DELETE", f"/cursos/{c1}?tipo=fisico")[0] == 200
    )
    conferir("os 2 vínculos de C1 somem junto", contar_vinculos() == vinculos - 2)
    conferir(
        "vínculo apagado retorna 404", requisitar("GET", f"{CURSOS_A}/{c1}")[0] == 404
    )
    vinculos = contar_vinculos()
    status = requisitar("DELETE", f"/instituicoesensino/{INST_A}?tipo=fisico")[0]
    conferir("apaga instituição A", status == 200)
    conferir("os 2 vínculos de A somem junto", contar_vinculos() == vinculos - 2)
    conferir(
        "o curso C2 continua existindo", requisitar("GET", f"/cursos/{c2}")[0] == 200
    )
    conferir("C2 fica sem instituições", instituicoes_do_curso(c2) == [])


def limpar():
    for codigo in (INST_A, INST_B):
        requisitar("DELETE", f"/instituicoesensino/{codigo}?tipo=fisico")
    for id_curso in ids_cursos:
        requisitar("DELETE", f"/cursos/{id_curso}?tipo=fisico")


antes = contar_linhas()
try:
    preparar_dados()
    c1, c2, c3 = ids_cursos
    v1, v2 = testar_associar(c1, c2)
    testar_consultar(v1, v2)
    testar_atualizar(v1)
    testar_remover(v2)
    testar_aliases_dos_vinculos(c1, c2)
    testar_instituicoes_do_curso(c1, c2)
    testar_curso_inativo(c1, c2, c3)
    testar_instituicao_inativa(c1)
    testar_exclusao_fisica(c1, c2)
finally:
    limpar()
conferir("contagens das tabelas voltaram às iniciais", contar_linhas() == antes)
resumo()
