from teste_util import conferir, contar_linhas, requisitar, resumo

EMAIL = "teste4.usuario@example.com"
ids_criados = []


def criar_usuario(corpo):
    status, usuario, _ = requisitar("POST", "/usuarios", corpo)
    if status == 201:
        ids_criados.append(usuario["id"])
    return status, usuario


def testar_consultar_usuarios():
    status, usuarios, _ = requisitar("GET", "/usuarios")
    conferir("lista usuários", status == 200 and len(usuarios) > 0)
    conferir(
        "busca usuário por id",
        requisitar("GET", f"/usuarios/{usuarios[0]['id']}")[0] == 200,
    )
    conferir(
        "usuário inexistente retorna 404", requisitar("GET", "/usuarios/9999")[0] == 404
    )


def testar_criar_usuario():
    status, usuario = criar_usuario(
        {"nome": "Usuario Teste", "email": EMAIL, "perfil": "pesquisador"}
    )
    conferir("cria usuário com id automático", status == 201 and usuario["id"] > 0)
    conferir(
        "e-mail repetido retorna 409",
        criar_usuario({"nome": "Outro", "email": EMAIL})[0] == 409,
    )
    conferir(
        "criar sem e-mail retorna 400", criar_usuario({"nome": "Sem Email"})[0] == 400
    )
    return usuario["id"]


def testar_atualizar_usuario(id_usuario):
    rota = f"/usuarios/{id_usuario}"
    conferir(
        "atualiza usuário", requisitar("PUT", rota, {"nome": "Nome Novo"})[0] == 200
    )
    conferir(
        "atualização foi gravada", requisitar("GET", rota)[1]["nome"] == "Nome Novo"
    )
    conferir(
        "PUT mudando o id retorna 400",
        requisitar("PUT", rota, {"id": id_usuario + 1})[0] == 400,
    )
    status = requisitar("PUT", "/usuarios/9999", {"nome": "Fantasma"})[0]
    conferir("PUT de usuário inexistente retorna 404", status == 404)


def testar_excluir_usuario(id_usuario):
    rota = f"/usuarios/{id_usuario}"
    conferir("exclusão lógica", requisitar("DELETE", f"{rota}?tipo=logico")[0] == 200)
    conferir("excluir de novo retorna 404", requisitar("DELETE", rota)[0] == 404)
    conferir("exclusão física", requisitar("DELETE", f"{rota}?tipo=fisico")[0] == 200)


def testar_rotas_e_metodos_invalidos():
    status, erro, _ = requisitar("GET", "/rota-inexistente")
    conferir(
        "rota inexistente retorna 404",
        status == 404 and erro == {"erro": "Rota não encontrada"},
    )
    status, erro, _ = requisitar("PATCH", "/instituicoesensino")
    conferir(
        "método não permitido retorna 405",
        status == 405 and erro == {"erro": "Método não permitido para esta rota"},
    )
    status = requisitar("GET", "/instituicoesensino/abc")[0]
    conferir("código não numérico na URL retorna 404", status == 404)


def testar_aliases():
    for sufixo, esperado in (
        ("?limit=3", 200),
        ("/25139401", 200),
        ("/25139401/cursos", 200),
    ):
        plural = requisitar("GET", f"/instituicoesensino{sufixo}")
        singular = requisitar("GET", f"/instituicaoensino{sufixo}")
        conferir(
            f"plural e singular iguais em {sufixo}",
            plural[0] == esperado and plural == singular,
        )
    curta = requisitar("GET", "/instituicoes/25139401/cursos")
    conferir("/instituicoes/<codigo>/cursos responde igual", curta == plural)


def testar_paginacao():
    status, lista, total = requisitar("GET", "/instituicoesensino?limit=3")
    conferir(
        "limit é respeitado e há X-Total-Count",
        status == 200 and len(lista) == 3 and int(total) > 3,
    )
    status, lista, _ = requisitar("GET", "/instituicoesensino?limit=5000")
    conferir(
        "limit acima do máximo é reduzido para 1000",
        status == 200 and len(lista) == 1000,
    )
    status = requisitar("GET", "/instituicoesensino?limit=abc")[0]
    conferir("limit inválido retorna 400", status == 400)


antes = contar_linhas()
try:
    testar_consultar_usuarios()
    id_teste = testar_criar_usuario()
    testar_atualizar_usuario(id_teste)
    testar_excluir_usuario(id_teste)
    testar_rotas_e_metodos_invalidos()
    testar_aliases()
    testar_paginacao()
finally:
    for id_criado in ids_criados:
        requisitar("DELETE", f"/usuarios/{id_criado}?tipo=fisico")
conferir("contagens das tabelas voltaram às iniciais", contar_linhas() == antes)
resumo()
