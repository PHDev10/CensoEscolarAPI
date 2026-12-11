from flask_restful import Api

from controllers.curso_controller import (
    CursoInstituicoesResource,
    CursoResource,
    CursosResource,
)
from controllers.instituicao_ensino_controller import (
    InstituicaoResource,
    InstituicoesResource,
)
from controllers.instituicao_ensino_cursos_controller import (
    InstituicaoEnsinoCursoController,
    InstituicaoEnsinoCursosController,
)
from controllers.indicador_controller import IndicadoresResource
from controllers.municipio_controller import MunicipioResumoResource
from controllers.usuario_controller import UsuarioResource, UsuariosResource

# Prefixo único de todas as rotas (ex.: "/v1"). Vazio = rotas na raiz.
PREFIXO_API = ""


class ApiComErros(Api):
    def error_router(self, original_handler, e):
        return original_handler(e)


api = ApiComErros(prefix=PREFIXO_API)

api.add_resource(InstituicoesResource, "/instituicoesensino", "/instituicaoensino")
api.add_resource(
    IndicadoresResource,
    "/instituicoesensino/indicadores",
    "/instituicaoensino/indicadores",
)
api.add_resource(
    MunicipioResumoResource,
    "/municipios/<int:co_municipio>/resumo",
    "/municipio/<int:co_municipio>/resumo",
)
api.add_resource(
    InstituicaoResource,
    "/instituicoesensino/<int:co_entidade>",
    "/instituicaoensino/<int:co_entidade>",
)

api.add_resource(UsuariosResource, "/usuarios")
api.add_resource(UsuarioResource, "/usuarios/<int:id_usuario>")

api.add_resource(
    InstituicaoEnsinoCursosController,
    "/instituicoes/<int:co_entidade>/cursos",  # rota principal; as demais são aliases
    "/instituicoesensino/<int:co_entidade>/cursos",
    "/instituicaoensino/<int:co_entidade>/cursos",
)
api.add_resource(
    InstituicaoEnsinoCursoController,
    "/instituicoes/<int:co_entidade>/cursos/<int:id_curso>",
    "/instituicoesensino/<int:co_entidade>/cursos/<int:id_curso>",
    "/instituicaoensino/<int:co_entidade>/cursos/<int:id_curso>",
)
api.add_resource(CursosResource, "/cursos")
api.add_resource(CursoResource, "/cursos/<int:id_curso>")
api.add_resource(
    CursoInstituicoesResource,
    "/cursos/<int:id_curso>/instituicoesensino",
    "/cursos/<int:id_curso>/instituicaoensino",
)
