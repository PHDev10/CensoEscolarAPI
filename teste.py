import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from sqlalchemy import create_engine, delete, func, select  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from helpers.database import montar_url  # noqa: E402
from models import (  # noqa: E402
    CAMPOS_INDICADORES,
    CursoTecnico,
    InstituicaoCurso,
    InstituicaoEnsino,
    Municipio,
    Uf,
)

# acesso direto ao banco, só para consultar referências, preparar e limpar dados de teste
ENGINE = create_engine(montar_url())

with Session(ENGINE) as sessao:
    MUNICIPIO = sessao.scalar(
        select(Municipio).order_by((Municipio.co_uf != 25), Municipio.co_municipio).limit(1)
    )
    OUTRA_UF = sessao.scalar(
        select(Uf.co_uf).where(Uf.co_uf != MUNICIPIO.co_uf).order_by(Uf.co_uf).limit(1)
    )
MUNICIPIO_INEXISTENTE = 9999999
LOCAL = {"co_municipio": MUNICIPIO.co_municipio, "co_uf": MUNICIPIO.co_uf}

BASE_URL = "http://127.0.0.1:5000"

TOTAL = 0
FALHAS = []
HEADERS = {}  # headers da última resposta (ex.: X-Total-Count)


def requisitar(metodo, caminho, corpo=None, status_esperado=200, descricao=""):
    global TOTAL
    TOTAL += 1
    dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
    requisicao = urllib.request.Request(
        BASE_URL + caminho,
        data=dados,
        method=metodo,
        headers={"Content-Type": "application/json"} if dados else {},
    )
    try:
        with urllib.request.urlopen(requisicao) as resposta:
            status, conteudo = resposta.status, resposta.read()
            HEADERS.clear()
            HEADERS.update(resposta.headers)
    except urllib.error.HTTPError as erro:
        status, conteudo = erro.code, erro.read()
        HEADERS.clear()
        HEADERS.update(erro.headers)

    try:
        resposta_json = json.loads(conteudo)
    except json.JSONDecodeError:
        resposta_json = conteudo.decode("utf-8", errors="replace")

    if status == status_esperado:
        print(f"[OK]   {metodo:6} {caminho} -> {status}  {descricao}")
    else:
        print(
            f"[FAIL] {metodo:6} {caminho} -> {status} (esperado {status_esperado})  {descricao}"
        )
        FALHAS.append(descricao or caminho)
    return status, resposta_json


print("--- Instituições de ensino ---")

_, lista = requisitar(
    "GET",
    "/instituicaoensino",
    status_esperado=200,
    descricao="lista todas as instituições",
)
assert len(lista) > 0, "A lista de instituições não deveria estar vazia"

requisitar(
    "GET",
    "/instituicaoensino?codigo=25096850",
    status_esperado=200,
    descricao="busca instituição por querystring 'codigo'",
)
requisitar(
    "GET",
    "/instituicaoensino?codigo=99999999",
    status_esperado=404,
    descricao="busca por código inexistente retorna 404",
)
requisitar(
    "GET",
    "/instituicaoensino?codigo=abc",
    status_esperado=400,
    descricao="busca por código inválido retorna 400",
)
requisitar(
    "GET",
    "/instituicaoensino/25139401",
    status_esperado=200,
    descricao="busca instituição por ID na URL",
)
requisitar(
    "GET",
    "/instituicaoensino/0",
    status_esperado=404,
    descricao="busca por ID inexistente retorna 404",
)

novo_cod = 25999997
requisitar(
    "POST",
    "/instituicaoensino",
    corpo={
        "co_entidade": novo_cod,
        "no_entidade": "ESCOLA DE TESTES LTDA",
        "sg_uf": "PB",
        **LOCAL,
    },
    status_esperado=201,
    descricao="cria nova instituição",
)
requisitar(
    "POST",
    "/instituicaoensino",
    corpo={"co_entidade": novo_cod, "no_entidade": "DUPLICADA LTDA", **LOCAL},
    status_esperado=409,
    descricao="criação com código duplicado retorna 409",
)
requisitar(
    "POST",
    "/instituicaoensino",
    corpo={"no_entidade": "SEM CODIGO", **LOCAL},
    status_esperado=400,
    descricao="criação sem 'co_entidade' retorna 400",
)
requisitar(
    "POST",
    "/instituicaoensino",
    None,
    status_esperado=400,
    descricao="criação sem corpo JSON retorna 400",
)

requisitar(
    "PUT",
    f"/instituicaoensino/{novo_cod}",
    corpo={"no_entidade": "ESCOLA DE TESTES ATUALIZADA", "qt_mat_bas": 100},
    status_esperado=200,
    descricao="atualiza instituição existente",
)
_, atualizada = requisitar(
    "GET",
    f"/instituicaoensino/{novo_cod}",
    status_esperado=200,
    descricao="confirma atualização persistida",
)
assert (
    atualizada["no_entidade"] == "ESCOLA DE TESTES ATUALIZADA"
), "Atualização não persistida!"
assert atualizada["qt_mat_bas"] == 100, "Novo campo não persistido!"
requisitar(
    "PUT",
    f"/instituicaoensino/{novo_cod}",
    corpo={"co_entidade": 12345},
    status_esperado=400,
    descricao="alterar 'co_entidade' retorna 400",
)
requisitar(
    "PUT",
    "/instituicaoensino/0",
    corpo={"no_entidade": "FANTASMA"},
    status_esperado=404,
    descricao="atualização de inexistente retorna 404",
)

requisitar(
    "DELETE",
    f"/instituicaoensino/{novo_cod}",
    status_esperado=200,
    descricao="remove instituição criada (delete lógico padrão)",
)
requisitar(
    "DELETE",
    f"/instituicaoensino/{novo_cod}",
    status_esperado=404,
    descricao="remoção repetida retorna 404",
)
requisitar(
    "GET",
    f"/instituicaoensino/{novo_cod}",
    status_esperado=404,
    descricao="confirma remoção persistida",
)

novo_cod_fisico = 25999998
requisitar(
    "POST",
    "/instituicaoensino",
    corpo={
        "co_entidade": novo_cod_fisico,
        "no_entidade": "ESCOLA DO DELETE FISICO",
        "sg_uf": "PB",
        **LOCAL,
    },
    status_esperado=201,
    descricao="cria instituição para testar delete lógico/físico",
)
requisitar(
    "DELETE",
    f"/instituicaoensino/{novo_cod_fisico}?tipo=logico",
    status_esperado=200,
    descricao="delete lógico executa UPDATE ativo = 0",
)
requisitar(
    "GET",
    f"/instituicaoensino/{novo_cod_fisico}",
    status_esperado=404,
    descricao="GET não mais encontra registro inativado (filtro WHERE ativo = 1)",
)
requisitar(
    "DELETE",
    f"/instituicaoensino/{novo_cod_fisico}?tipo=fisico",
    status_esperado=200,
    descricao="delete físico executa DELETE FROM (purga do registro)",
)
requisitar(
    "DELETE",
    f"/instituicaoensino/{novo_cod_fisico}?tipo=fisico",
    status_esperado=404,
    descricao="delete físico repetido retorna 404",
)
requisitar(
    "DELETE",
    "/instituicaoensino/0?tipo=invalido",
    status_esperado=400,
    descricao="delete com 'tipo' inválido retorna 400",
)

print("\n--- Instituições: município, UF e indicadores ---")

cod_ind = 25999996
base = {"co_entidade": cod_ind, "no_entidade": "ESCOLA DE INDICADORES", "sg_uf": "PB"}
for corpo, descricao in (
    (base, "POST sem co_municipio"),
    ({**base, "co_municipio": MUNICIPIO_INEXISTENTE}, "co_municipio inexistente"),
    ({**base, "co_municipio": str(MUNICIPIO.co_municipio)}, "co_municipio como texto"),
    ({**base, **LOCAL, "co_uf": OUTRA_UF}, "co_uf incoerente com o município"),
    ({**base, **LOCAL, "co_uf": 99}, "co_uf inexistente"),
    ({**base, **LOCAL, "is_internet": 2}, "is_* igual a 2"),
    ({**base, **LOCAL, "is_esgoto": "sim"}, "is_* como texto"),
):
    requisitar("POST", "/instituicoesensino", corpo, 400, f"{descricao} retorna 400")

_, criada = requisitar(
    "POST",
    "/instituicoesensino",
    {
        **base,
        "co_municipio": MUNICIPIO.co_municipio,
        "is_internet": True,
        "is_biblioteca": 1,
        "is_esgoto": False,
    },
    201,
    "is_* válidos e co_uf omitido",
)
assert criada["co_uf"] == MUNICIPIO.co_uf, "co_uf não foi preenchido pelo município"
assert criada["no_municipio"] == MUNICIPIO.no_municipio and criada["no_uf"], "Nomes não preenchidos"
for campo in CAMPOS_INDICADORES:
    esperado = campo in ("is_internet", "is_biblioteca")
    assert criada[campo] is esperado, f"{campo} deveria ser o booleano {esperado}"
_, lida = requisitar("GET", f"/instituicoesensino/{cod_ind}", descricao="lê os indicadores gravados")
assert lida == criada, "GET diverge da resposta do POST"

_, alterada = requisitar(
    "PUT",
    f"/instituicoesensino/{cod_ind}",
    {"is_agua_potavel": 1, "is_internet": 0},
    descricao="PUT altera indicadores",
)
assert alterada["is_agua_potavel"] is True and alterada["is_internet"] is False, "PUT de is_* falhou"
for corpo, descricao in (
    ({"is_quadra_esportes": "1"}, "PUT com is_* inválido"),
    ({"co_municipio": MUNICIPIO_INEXISTENTE}, "PUT com co_municipio inexistente"),
    ({"co_uf": OUTRA_UF}, "PUT com co_uf incoerente com o município"),
):
    requisitar("PUT", f"/instituicoesensino/{cod_ind}", corpo, 400, f"{descricao} retorna 400")
requisitar("DELETE", f"/instituicoesensino/{cod_ind}?tipo=fisico", descricao="remove a instituição dos indicadores")

print("\n--- Usuários ---")

_, usuarios = requisitar(
    "GET", "/usuarios", status_esperado=200, descricao="lista todos os usuários"
)
assert len(usuarios) > 0, "A lista de usuários não deveria estar vazia"

requisitar("GET", "/usuarios/1", status_esperado=200, descricao="busca usuário por ID")
requisitar(
    "GET",
    "/usuarios/9999",
    status_esperado=404,
    descricao="usuário inexistente retorna 404",
)

requisitar(
    "POST",
    "/usuarios",
    corpo={
        "nome": "Diego Teste",
        "email": "diego.teste@example.com",
        "perfil": "pesquisador",
    },
    status_esperado=201,
    descricao="cria novo usuário (id automático)",
)
requisitar(
    "POST",
    "/usuarios",
    corpo={"nome": "Duplicado", "email": "diego.teste@example.com"},
    status_esperado=409,
    descricao="e-mail duplicado retorna 409",
)
requisitar(
    "POST",
    "/usuarios",
    corpo={"nome": "Sem Email"},
    status_esperado=400,
    descricao="criação sem 'email' retorna 400",
)

requisitar(
    "PUT",
    "/usuarios/1",
    corpo={"ativo": False},
    status_esperado=200,
    descricao="atualiza usuário existente",
)
_, atualizado = requisitar(
    "GET",
    "/usuarios/1",
    status_esperado=200,
    descricao="confirma atualização persistida",
)
assert atualizado["ativo"] is False, "Atualização de usuário não persistida!"
requisitar(
    "PUT",
    "/usuarios/1",
    corpo={"id": 50},
    status_esperado=400,
    descricao="alterar 'id' do usuário retorna 400",
)
requisitar(
    "PUT",
    "/usuarios/9999",
    corpo={"nome": "Fantasma"},
    status_esperado=404,
    descricao="atualização de usuário inexistente retorna 404",
)

_, usuarios = requisitar(
    "GET",
    "/usuarios",
    status_esperado=200,
    descricao="recarrega lista para localizar id criado",
)
id_criado = next(u["id"] for u in usuarios if u["email"] == "diego.teste@example.com")
requisitar(
    "DELETE",
    f"/usuarios/{id_criado}?tipo=logico",
    status_esperado=200,
    descricao="remove usuário criado (delete lógico)",
)
requisitar(
    "DELETE",
    f"/usuarios/{id_criado}",
    status_esperado=404,
    descricao="remoção repetida retorna 404",
)
requisitar(
    "DELETE",
    f"/usuarios/{id_criado}?tipo=fisico",
    descricao="delete físico remove o usuário criado pelo teste",
)

print("\n--- Flask-RESTful: rotas, aliases e erros ---")

_, a = requisitar("GET", "/instituicoesensino?limit=3", descricao="rota /instituicoesensino")
total_a = HEADERS.get("X-Total-Count")
_, b = requisitar("GET", "/instituicaoensino?limit=3", descricao="alias /instituicaoensino")
assert a == b and total_a == HEADERS.get("X-Total-Count"), "Aliases divergem!"
assert total_a is not None and len(a) <= 3, "X-Total-Count ausente ou limit ignorado"
requisitar("GET", "/instituicoesensino?limit=abc", status_esperado=400, descricao="limit inválido retorna 400")
requisitar("GET", "/instituicoesensino/abc", status_esperado=404, descricao="id não numérico retorna 404 (rota)")
_, erro = requisitar("GET", "/rota-inexistente", status_esperado=404, descricao="rota inexistente retorna 404")
assert erro == {"erro": "Rota não encontrada"}, "Corpo do 404 mudou!"
_, erro = requisitar("PATCH", "/instituicoesensino", status_esperado=405, descricao="método não permitido retorna 405")
assert erro == {"erro": "Método não permitido para esta rota"}, "Corpo do 405 mudou!"

print("\n--- Cursos (N:N) ---")
# Dados de teste inseridos direto no banco e removidos fisicamente no finally.
COD_INST_A, COD_INST_B, COD_INST_VAZIA = 25999991, 25999992, 25999993
COD_CURSOS = (990000001, 990000002, 990000003)
# todas as instituições que este script cria (25999999 não é dele)
CODIGOS_DE_TESTE = (COD_INST_A, COD_INST_B, COD_INST_VAZIA, 25999996, 25999997, 25999998)


def _limpar_dados_de_teste():
    with Session(ENGINE) as sessao, sessao.begin():
        # ON DELETE CASCADE remove os vínculos junto
        sessao.execute(delete(CursoTecnico).where(CursoTecnico.co_curso.in_(COD_CURSOS)))
        sessao.execute(
            delete(InstituicaoEnsino).where(InstituicaoEnsino.co_entidade.in_(CODIGOS_DE_TESTE))
        )


def _contar_vinculos_de_teste():
    consulta = (
        select(func.count())
        .select_from(InstituicaoCurso)
        .join(CursoTecnico, CursoTecnico.id == InstituicaoCurso.curso_id)
        .where(CursoTecnico.co_curso.in_(COD_CURSOS))
    )
    with Session(ENGINE) as sessao:
        return sessao.scalar(consulta)


def _preparar_dados_de_teste():
    """Cria 3 instituições (via API) e 3 cursos (o 3º inativo) com vínculos N:N."""
    for codigo in (COD_INST_A, COD_INST_B, COD_INST_VAZIA):
        requisitar(
            "POST",
            "/instituicoesensino",
            corpo={"co_entidade": codigo, "no_entidade": f"INSTITUICAO TESTE {codigo}", "sg_uf": "PB", **LOCAL},
            status_esperado=201,
            descricao=f"cria instituição de teste {codigo}",
        )
    with Session(ENGINE) as sessao, sessao.begin():
        ids_inst = {
            codigo: sessao.scalar(
                select(InstituicaoEnsino.id).where(InstituicaoEnsino.co_entidade == codigo)
            )
            for codigo in (COD_INST_A, COD_INST_B)
        }
        cursos = [
            CursoTecnico(co_curso=co_curso, no_curso=f"CURSO TESTE {co_curso}", ativo=0 if i == 2 else 1)
            for i, co_curso in enumerate(COD_CURSOS)
        ]
        sessao.add_all(cursos)
        sessao.flush()
        c1, c2, c3 = (curso.id for curso in cursos)
        sessao.add_all(
            InstituicaoCurso(instituicao_id=instituicao_id, curso_id=curso_id)
            for instituicao_id, curso_id in (
                (ids_inst[COD_INST_A], c1),
                (ids_inst[COD_INST_A], c2),
                (ids_inst[COD_INST_A], c3),  # curso inativo: não deve aparecer
                (ids_inst[COD_INST_B], c1),
            )
        )
    return c1, c2, c3


def comparar_rota_principal(sufixo, status_esperado=200, descricao=""):
    """/instituicoes/<sufixo> deve responder igual a /instituicoesensino/<sufixo>."""
    esperado = requisitar(
        "GET", f"/instituicoesensino/{sufixo}", status_esperado=status_esperado,
        descricao=f"alias: {descricao}",
    )
    total_esperado = HEADERS.get("X-Total-Count")
    obtido = requisitar(
        "GET", f"/instituicoes/{sufixo}", status_esperado=status_esperado,
        descricao=f"rota principal: {descricao}",
    )
    assert obtido == esperado, f"Status/corpo divergem em /instituicoes/{sufixo}"
    assert HEADERS.get("X-Total-Count") == total_esperado, f"X-Total-Count diverge em {sufixo}"


try:
    _limpar_dados_de_teste()  # resíduo de execução interrompida
    c1, c2, c3 = _preparar_dados_de_teste()

    _, cursos_a = requisitar("GET", f"/instituicoesensino/{COD_INST_A}/cursos", descricao="cursos da instituição A (só ativos)")
    assert sorted(c["id"] for c in cursos_a) == sorted([c1, c2]), "Cursos da instituição A incorretos"
    assert HEADERS.get("X-Total-Count") == "2", "X-Total-Count da instituição A deveria ser 2"
    assert all(c["ativo"] is True for c in cursos_a), "Curso inativo vazou na lista"

    _, pag1 = requisitar("GET", f"/instituicoesensino/{COD_INST_A}/cursos?page=1&limit=1", descricao="paginação: página 1")
    _, pag2 = requisitar("GET", f"/instituicoesensino/{COD_INST_A}/cursos?page=2&limit=1", descricao="paginação: página 2")
    assert len(pag1) == 1 and len(pag2) == 1 and pag1[0]["id"] != pag2[0]["id"], "Paginação de cursos incorreta"
    assert HEADERS.get("X-Total-Count") == "2", "X-Total-Count deve ser o total, não o da página"
    _, pag3 = requisitar("GET", f"/instituicoesensino/{COD_INST_A}/cursos?page=3&limit=1", descricao="página além do fim retorna lista vazia")
    assert pag3 == [], "Página além do fim deveria ser vazia"

    _, alias = requisitar("GET", f"/instituicaoensino/{COD_INST_A}/cursos", descricao="alias /instituicaoensino/<id>/cursos")
    assert alias == cursos_a, "Alias de cursos diverge da rota principal"

    _, cursos_b = requisitar("GET", f"/instituicoesensino/{COD_INST_B}/cursos", descricao="cursos da instituição B (N:N: C1 compartilhado)")
    assert [c["id"] for c in cursos_b] == [c1], "Cursos da instituição B incorretos"

    _, vazia = requisitar("GET", f"/instituicoesensino/{COD_INST_VAZIA}/cursos", descricao="instituição sem cursos retorna lista vazia")
    assert vazia == [] and HEADERS.get("X-Total-Count") == "0", "Instituição sem cursos deveria retornar [] e total 0"

    requisitar("GET", "/instituicoesensino/999999999/cursos", status_esperado=404, descricao="cursos de instituição inexistente retorna 404")
    requisitar("GET", f"/instituicoesensino/{COD_INST_A}/cursos?limit=abc", status_esperado=400, descricao="limit inválido nos cursos retorna 400")

    comparar_rota_principal(f"{COD_INST_A}/cursos", descricao="instituição com cursos")
    comparar_rota_principal(f"{COD_INST_A}/cursos?page=2&limit=1", descricao="paginação")
    comparar_rota_principal(f"{COD_INST_VAZIA}/cursos", descricao="instituição sem cursos")
    comparar_rota_principal(f"{COD_INST_A}/cursos?limit=abc", 400, "limit inválido")
    comparar_rota_principal(f"{COD_INST_A}/cursos?page=0", 400, "page inválido")
    comparar_rota_principal("999999999/cursos", 404, "instituição inexistente")

    _, lista_cursos = requisitar("GET", "/cursos?limit=5", descricao="lista de cursos paginada")
    assert isinstance(lista_cursos, list) and len(lista_cursos) <= 5, "Lista de cursos inválida"
    assert int(HEADERS.get("X-Total-Count", -1)) >= 2, "X-Total-Count de /cursos deveria ser >= 2"
    requisitar("GET", "/cursos?page=0", status_esperado=400, descricao="page inválido em /cursos retorna 400")

    _, curso = requisitar("GET", f"/cursos/{c1}", descricao="busca curso por id")
    assert curso["co_curso"] == COD_CURSOS[0] and curso["ativo"] is True, "Curso retornado incorreto"
    assert "co_area" in curso and "no_area" in curso, "Área do curso ausente no JSON"
    requisitar("GET", f"/cursos/{c3}", status_esperado=404, descricao="curso inativo retorna 404")
    requisitar("GET", "/cursos/0", status_esperado=404, descricao="curso inexistente retorna 404")
    requisitar("GET", "/cursos/abc", status_esperado=404, descricao="id de curso não numérico retorna 404 (rota)")

    _, insts_c1 = requisitar("GET", f"/cursos/{c1}/instituicoesensino", descricao="instituições do curso C1")
    assert sorted(i["co_entidade"] for i in insts_c1) == sorted([COD_INST_A, COD_INST_B]), "Instituições do curso C1 incorretas"
    assert HEADERS.get("X-Total-Count") == "2", "X-Total-Count das instituições do curso C1 deveria ser 2"
    _, insts_c2 = requisitar("GET", f"/cursos/{c2}/instituicoesensino", descricao="instituições do curso C2")
    assert [i["co_entidade"] for i in insts_c2] == [COD_INST_A], "Instituições do curso C2 incorretas"
    requisitar("GET", f"/cursos/{c3}/instituicoesensino", status_esperado=404, descricao="instituições de curso inativo retorna 404")
    requisitar("GET", "/cursos/0/instituicoesensino", status_esperado=404, descricao="instituições de curso inexistente retorna 404")

    # Instituição inativada some das listas do curso e as rotas dela retornam 404
    requisitar("DELETE", f"/instituicoesensino/{COD_INST_B}", descricao="inativa instituição B (delete lógico)")
    _, insts_c1 = requisitar("GET", f"/cursos/{c1}/instituicoesensino", descricao="curso C1 não lista instituição inativa")
    assert [i["co_entidade"] for i in insts_c1] == [COD_INST_A], "Instituição inativa não deveria aparecer"
    requisitar("GET", f"/instituicoesensino/{COD_INST_B}/cursos", status_esperado=404, descricao="cursos de instituição inativa retorna 404")
    comparar_rota_principal(f"{COD_INST_B}/cursos", 404, "instituição inativa")

    # Delete físico da instituição A remove os vínculos (ON DELETE CASCADE)
    assert _contar_vinculos_de_teste() > 0, "Pré-condição: deveria haver vínculos de teste"
    requisitar("DELETE", f"/instituicoesensino/{COD_INST_A}?tipo=fisico", descricao="delete físico da instituição A")
    _, insts_c1 = requisitar("GET", f"/cursos/{c1}/instituicoesensino", descricao="vínculos da A removidos em cascata")
    assert insts_c1 == [], "Vínculos deveriam ter sido removidos em cascata"
finally:
    _limpar_dados_de_teste()
    resto = _contar_vinculos_de_teste()
    print(f"Limpeza dos dados de teste de cursos concluída (vínculos restantes: {resto})")

print(f"\n{'=' * 60}")
if FALHAS:
    print(f"Resultado: {TOTAL - len(FALHAS)}/{TOTAL} testes passaram. Falhas:")
    for falha in FALHAS:
        print(f"  - {falha}")
    raise SystemExit(1)
print(
    f"Resultado: {TOTAL}/{TOTAL} testes passaram. Persistência no banco de dados PostgreSQL OK!"
)
