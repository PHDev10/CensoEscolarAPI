# CensoEscolarApi

API Flask (com **Flask-RESTful** e **SQLAlchemy**) com dados do Censo Escolar 2025, persistidos em PostgreSQL (Docker).

Projeto de extração e carga dos dados (cria e popula as tabelas `tb_*`): https://github.com/PHDev10/CensoEscolarData/tree/sqlalchemy

Vídeo de demonstração: https://youtu.be/_bdAjraYPDI?si=JrngThobBuYbAa68

## Ordem de execução

1. Suba o container do PostgreSQL (seção [Banco de dados](#banco-de-dados-postgresql-no-docker)).
2. No projeto **CensoEscolarData** (branch `sqlalchemy`), com o `.env` apontando para o mesmo banco, rode nesta ordem:

   1. `extractor.py`
   2. `atualizar_esquema.py`
   3. `carga_referencias.py`
   4. `carga_indicadores.py`
   5. `carga_cursos.py`

3. Suba esta API (seção [Execução](#execução)).

Se alguma tabela necessária não existir, a API não sobe e o log informa quais faltam e a ordem acima.

## Arquitetura

O fluxo de uma requisição é **Controller → Service → Repository**:

| Camada | Pasta | Responsabilidade |
|---|---|---|
| Controller | `src/controllers/` | Classes `Resource` do Flask-RESTful: leem a request, chamam o service e devolvem JSON e status |
| Service | `src/services/` | Regras de negócio e validações; sinaliza erros com exceções de domínio |
| Repository | `src/repositories/` | Acesso ao banco com SQLAlchemy 2.0 (`select`, `func`, `db.session`) |
| Models | `src/models/` | Classes mapeadas para as tabelas `tb_*` |
| Helpers | `src/helpers/` | Configuração (`.env`), conexão com o banco, logger, tratamento de erros e registro das rotas (`helpers/api`) |

### Flask-RESTful

Todas as rotas são registradas em `src/helpers/api/__init__.py` com `api.add_resource(Recurso, "/rota")`. O prefixo comum das rotas fica na constante `PREFIXO_API` (hoje vazio; poderia ser `/v1`).

O Flask-RESTful normalmente intercepta as exceções dos Resources e ignora os `@app.errorhandler`. A classe `ApiComErros` sobrescreve `error_router` para devolver o tratamento ao Flask, mantendo o mapeamento único de erros em `helpers/erros`:

| Status | Quando |
|---|---|
| `400` | Validação (corpo, campo ou parâmetro inválido) |
| `404` | Registro não encontrado e rota inexistente |
| `405` | Método não permitido para a rota |
| `409` | Conflito (código ou e-mail repetido, vínculo duplicado, violação de integridade) |
| `500` | Erro interno |
| `503` | Banco de dados indisponível |

Toda resposta de erro tem o formato `{"erro": "mensagem"}`.

## Banco de dados (PostgreSQL no Docker)

A API **não recarrega o censo**: ela lê e escreve nas tabelas criadas e populadas (~120 mil escolas) pelo projeto [CensoEscolarData](https://github.com/PHDev10/CensoEscolarData/tree/sqlalchemy). A única tabela criada pela API é a `tb_usuario`.

| Tabela | Descrição |
|---|---|
| `tb_instituicao_ensino` | Instituições: `id` (PK), `co_entidade` (não é único), `no_entidade`, `co_uf` → `tb_uf`, `co_municipio` → `tb_municipio`, `no_uf`, `sg_uf`, `no_municipio`, `nu_ano_censo`, matrículas (`qt_mat_*`), `ativo` e os indicadores `is_*` (0/1) |
| `tb_uf` | `co_uf`, `no_uf` |
| `tb_municipio` | `co_municipio`, `co_uf`, `no_municipio` |
| `tb_curso_tecnico` | Cursos: `id` (PK), `co_curso` (único), `no_curso`, `co_area`, `no_area`, `ativo` |
| `tb_instituicao_curso` | Vínculo N:N: `instituicao_id` → `tb_instituicao_ensino.id` e `curso_id` → `tb_curso_tecnico.id` (PK composta, `ON DELETE CASCADE` nas duas), `ano_censo`, `qt_cursos`, `qt_matriculas` |
| `tb_usuario` | `id` (PK), `nome`, `email`, `perfil`, `ativo` |

Uma instituição oferece vários cursos e um curso é oferecido por várias instituições. As chaves estrangeiras usam `tb_instituicao_ensino.id` porque `co_entidade` não é único. Apagar fisicamente uma instituição ou um curso remove os vínculos dele.

O delete lógico apenas marca `ativo = 0`; as listagens e buscas só enxergam registros ativos.

Suba o container (troque `SUA_SENHA` por uma senha de sua escolha; a porta do host é 5435):

```bash
docker run -d --name postgres20262 \
  -e POSTGRES_PASSWORD=SUA_SENHA \
  -e POSTGRES_DB=censoescolar \
  -p 5435:5432 \
  -v pgdata_censo:/var/lib/postgresql \
  postgres:18.7-alpine3.24
```

Comandos úteis (não destrutivos): `docker ps`, `docker logs postgres20262`, `docker stop postgres20262` e `docker start postgres20262`.

Se o banco estiver inacessível na subida, a API encerra com uma mensagem clara no log (sem fallback). Se ele cair com a API no ar, as rotas respondem `503` com `{"erro": "Banco de dados indisponível"}`.

## Instalação

Requer Python 3.9 ou superior.

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Se o `venv` falhar no Linux, instale o pacote `python3-venv` (Debian/Ubuntu).

## Variáveis de ambiente

Crie o arquivo `.env` a partir do exemplo (o `.env` não é versionado) e preencha os dados do seu banco, inclusive a senha:

```powershell
Copy-Item .env.example .env     # Windows
```

```bash
cp .env.example .env            # Linux / macOS
```

| Variável | Descrição | Padrão |
|---|---|---|
| `DB_HOST` | Host do PostgreSQL | `localhost` |
| `DB_PORT` | Porta do PostgreSQL no host | `5435` |
| `DB_NAME` | Nome do banco | `censoescolar` |
| `DB_USER` | Usuário do banco | `postgres` |
| `DB_PASSWORD` | Senha do banco | _(vazio)_ |
| `FLASK_DEBUG` | Modo debug do Flask (`true`/`false`) | `false` |
| `FLASK_PORT` | Porta do servidor | `5000` |
| `LIMIT_MAXIMO_PAGINA` | Maior valor aceito em `limit` | `1000` |

Se a variável não existir no `.env`, vale o padrão da tabela.

## Execução

```bash
cd src
python main.py      # no Linux, com o venv ativo, `python` também funciona
```

A API sobe em `http://127.0.0.1:5000` (ou na porta definida em `FLASK_PORT`), com o container do PostgreSQL já em execução.

## Rotas

Nas rotas de instituição, `/instituicoesensino` e `/instituicaoensino` são equivalentes. `<co_entidade>` é o código da instituição; `<id_curso>` é o `id` do curso em `tb_curso_tecnico`.

### Instituições

| Método | Rota | Descrição |
|---|---|---|
| GET | `/instituicoesensino` | Lista paginada (aceita `codigo`, `page` e `limit`) |
| GET | `/instituicoesensino/<co_entidade>` | Busca por código |
| POST | `/instituicoesensino` | Cria |
| PUT | `/instituicoesensino/<co_entidade>` | Atualiza |
| DELETE | `/instituicoesensino/<co_entidade>?tipo=logico\|fisico` | Remove (padrão: lógico) |
| GET | `/instituicoesensino/indicadores?co_uf=<co_uf>` | Totais de infraestrutura de uma UF |

Para criar, `co_entidade` (inteiro), `no_entidade` e `co_municipio` (existente em `tb_municipio`) são obrigatórios. `co_uf`, `no_uf` e `no_municipio` são preenchidos a partir do município; se `co_uf` for enviado, precisa corresponder ao município. Os indicadores `is_*` aceitam `0`, `1`, `true` ou `false`. Não é permitido alterar o `co_entidade` de uma instituição.

`sg_uf` não acompanha o município informado: a `tb_uf` não tem sigla, então a API grava o `sg_uf` enviado no corpo e não o recalcula quando o município muda.

```json
GET /instituicoesensino/25139401

{
  "id": 28626,
  "co_entidade": 25139401,
  "no_entidade": "EM PROFESSORA ANAYDE BEIRIZ",
  "co_uf": 25,
  "no_uf": "Paraíba",
  "sg_uf": "PB",
  "co_municipio": 2507507,
  "no_municipio": "João Pessoa",
  "nu_ano_censo": 2025,
  "qt_mat_bas": 1922,
  "qt_mat_inf": 193,
  "qt_mat_fund": 1538,
  "qt_mat_med": 0,
  "qt_mat_prof": 0,
  "qt_mat_eja": 191,
  "qt_mat_esp": 148,
  "is_internet": true,
  "is_biblioteca": true,
  "is_laboratorio_informatica": false,
  "is_quadra_esportes": true,
  "is_acessibilidade": true,
  "is_agua_potavel": true,
  "is_esgoto": true,
  "ativo": true
}
```

### Indicadores por UF

`GET /instituicoesensino/indicadores?co_uf=25` conta as instituições ativas da UF e soma cada indicador (todos inteiros):

```json
{
  "qt_instituicao_ensino": 4624,
  "qt_internet": 4379,
  "qt_biblioteca": 1502,
  "qt_lab_informatica": 866,
  "qt_quadra_esportes": 1164,
  "qt_acessibilidade": 3785,
  "qt_agua_potavel": 4595,
  "qt_esgoto": 4584
}
```

| Situação | Resposta |
|---|---|
| `co_uf` ausente ou não numérico | `400` |
| UF que não existe em `tb_uf` | `404` `{"erro": "UF não encontrada"}` |
| UF sem instituições ativas carregadas | `404` `{"erro": "Não há instituições carregadas para a UF informada"}` |

### Resumo do município

`GET /municipios/<co_municipio>/resumo` (alias `/municipio/<co_municipio>/resumo`) devolve a quantidade de instituições ativas do município e a soma de `qt_mat_bas` delas:

```json
GET /municipios/2507507/resumo

{"qt_instituicao_ensino": 495, "qt_matricula": 179035}
```

Município inexistente retorna `404` (`{"erro": "Município não encontrado"}`). Município sem instituições retorna `200` com zeros.

### Cursos

| Método | Rota | Descrição |
|---|---|---|
| GET | `/cursos` | Lista paginada de cursos ativos |
| GET | `/cursos/<id_curso>` | Busca curso pelo `id` (`404` se não existir ou estiver inativo) |
| POST | `/cursos` | Cria (`co_curso` inteiro e `no_curso` obrigatórios; `co_area` e `no_area` opcionais) |
| PUT | `/cursos/<id_curso>` | Atualiza (não é permitido alterar o `co_curso`) |
| DELETE | `/cursos/<id_curso>?tipo=logico\|fisico` | Remove (padrão: lógico; o físico apaga também os vínculos) |
| GET | `/cursos/<id_curso>/instituicoesensino` (ou `/instituicaoensino`) | Instituições ativas que oferecem o curso |

Um `co_curso` já usado, mesmo por curso inativo, retorna `409`.

```json
GET /cursos/4

{
  "id": 4,
  "co_curso": 1001,
  "no_curso": "Agente Comunitário de Saúde",
  "co_area": 1000,
  "no_area": "Ambiente e saúde",
  "ativo": true
}
```

### Cursos de uma instituição (vínculos)

A rota principal é `/instituicoes/<co_entidade>/cursos`; `/instituicoesensino/<co_entidade>/cursos` e `/instituicaoensino/<co_entidade>/cursos` são aliases com a mesma resposta.

| Método | Rota | Descrição |
|---|---|---|
| GET | `/instituicoes/<co_entidade>/cursos` | Cursos ativos da instituição com os campos do vínculo, paginados (lista vazia se não tiver cursos) |
| POST | `/instituicoes/<co_entidade>/cursos` | Associa um curso à instituição |
| GET | `/instituicoes/<co_entidade>/cursos/<id_curso>` | Lê um vínculo |
| PUT | `/instituicoes/<co_entidade>/cursos/<id_curso>` | Atualiza `ano_censo`, `qt_cursos` e `qt_matriculas` |
| DELETE | `/instituicoes/<co_entidade>/cursos/<id_curso>` | Remove só o vínculo (o curso e a instituição permanecem) |

No `POST`, informe exatamente um entre `co_curso` e `id_curso`; `ano_censo`, `qt_cursos` (padrão `1`) e `qt_matriculas` são opcionais e devem ser inteiros maiores ou iguais a 0. Curso inexistente ou inativo retorna `400`, vínculo repetido retorna `409` e instituição inexistente ou inativa retorna `404`.

```json
POST /instituicoes/21004013/cursos
{"co_curso": 1001, "ano_censo": 2025, "qt_matriculas": 38}

201
{
  "id": 4,
  "co_curso": 1001,
  "no_curso": "Agente Comunitário de Saúde",
  "co_area": 1000,
  "no_area": "Ambiente e saúde",
  "ativo": true,
  "ano_censo": 2025,
  "qt_cursos": 1,
  "qt_matriculas": 38
}
```

```json
DELETE /instituicoes/21004013/cursos/4

{"mensagem": "Vínculo removido", "curso": {"id": 4, "...": "..."}}
```

### Usuários

| Método | Rota | Descrição |
|---|---|---|
| GET | `/usuarios` | Lista paginada (aceita `page` e `limit`) |
| GET | `/usuarios/<id>` | Busca por id |
| POST | `/usuarios` | Cria (`nome` e `email` obrigatórios; e-mail de usuário ativo repetido retorna `409`) |
| PUT | `/usuarios/<id>` | Atualiza (não é permitido alterar o `id`) |
| DELETE | `/usuarios/<id>?tipo=logico\|fisico` | Remove (padrão: lógico) |

```json
GET /usuarios/2

{
  "id": 2,
  "nome": "Bruno Lima",
  "email": "bruno.lima@example.com",
  "perfil": "pesquisador",
  "ativo": true
}
```

## Paginação e volume de dados

Com ~120 mil instituições, **toda listagem é paginada**:

- `page` (padrão `1`) e `limit` (padrão `100`, máximo `LIMIT_MAXIMO_PAGINA`, ou seja, `1000`; valores maiores são reduzidos ao máximo).
- `page` ou `limit` não numérico, zero ou negativo retorna `400`.
- O total de registros ativos vem sempre no header `X-Total-Count`.
- Sem parâmetros, a API devolve a primeira página (100 itens).

Volume observado (API local com PostgreSQL no Docker):

| Requisição | Tempo | Tamanho |
|---|---|---|
| `GET /instituicoesensino` (padrão, 100 itens) | ~15 ms | ~48 KB |
| `GET /instituicoesensino?limit=1000` | ~45 ms | ~484 KB |
| `GET /instituicoesensino?page=120&limit=1000` | ~95 ms | ~486 KB |
| `GET /instituicoesensino/indicadores?co_uf=25` | ~10 ms | < 1 KB |

Os tempos são aproximados e variam com a máquina.

## Testes

Com a API rodando e o banco carregado, em outro terminal (na raiz do projeto):

```bash
python teste.py     # instituições
python teste2.py    # catálogo de cursos
python teste3.py    # vínculos entre instituições e cursos
python teste4.py    # usuários e comportamento geral da API (rotas, aliases, paginação)
python teste5.py    # indicadores por UF e resumo por município (somente leitura)
```

Cada arquivo roda sozinho e imprime `OK` ou `FALHA` por verificação; o código de saída é 1 se alguma falhar. `teste_util.py` reúne as funções de apoio.

Os testes de `teste.py` a `teste4.py` **alteram o banco**: criam os próprios registros (códigos fictícios altos), apagam fisicamente ao final e conferem que as contagens das tabelas voltaram às iniciais. O `teste5.py` só lê e compara com valores da Paraíba (UF 25) e de João Pessoa conferidos no banco carregado. Faça um backup antes de rodar, **fora da pasta do projeto** (arquivos `*.dump` já são ignorados pelo git):

```bash
docker exec postgres20262 pg_dump -U <usuario> -d <banco> -Fc -f /tmp/backup_pre_teste.dump
docker cp postgres20262:/tmp/backup_pre_teste.dump <pasta-fora-do-projeto>
```
