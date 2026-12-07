from repositories.base_repository import BaseRepository


class InstituicaoEnsinoRepository(BaseRepository):
    tabela = "instituicoes"
    pk = "co_entidade"
    ordem_padrao = "co_entidade"

    def listar_cursos(self, instituicao_id, page, limit):
        """Cursos ativos ligados a uma instituição (instituicoes.id)."""
        return self._executar(
            "SELECT c.* FROM cursos c "
            "JOIN instituicao_curso ic ON ic.curso_id = c.id "
            "WHERE ic.instituicao_id = %s AND c.ativo = 1 "
            "ORDER BY c.id LIMIT %s OFFSET %s",
            (instituicao_id, limit, (page - 1) * limit),
        )

    def contar_cursos(self, instituicao_id):
        linha = self._executar(
            "SELECT COUNT(*) AS total FROM instituicao_curso ic "
            "JOIN cursos c ON c.id = ic.curso_id "
            "WHERE ic.instituicao_id = %s AND c.ativo = 1",
            (instituicao_id,),
            fetch="one",
        )
        return linha["total"]
