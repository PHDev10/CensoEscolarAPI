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
    InstituicaoEnsinoCursosController,
)
from controllers.usuario_controller import UsuarioResource, UsuariosResource

# Prefixo único de todas as rotas (ex.: "/v1"). Vazio = rotas na raiz.
PREFIXO_API = ""


class ApiComErros(Api):
    """Api que deixa o Flask tratar as exceções.

    O Flask-RESTful troca app.handle_exception/handle_user_exception por este
    roteador e passaria a usar o próprio handle_error, ignorando os
    @app.errorhandler de helpers/erros. Devolvendo ao handler original, o mapeamento
    de erros -> status HTTP continua definido num só lugar.
    """

    def error_router(self, original_handler, e):
        return original_handler(e)


api = ApiComErros(prefix=PREFIXO_API)

api.add_resource(InstituicoesResource, "/instituicoesensino", "/instituicaoensino")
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
api.add_resource(CursosResource, "/cursos")
api.add_resource(CursoResource, "/cursos/<int:id_curso>")
api.add_resource(
    CursoInstituicoesResource,
    "/cursos/<int:id_curso>/instituicoesensino",
    "/cursos/<int:id_curso>/instituicaoensino",
)
