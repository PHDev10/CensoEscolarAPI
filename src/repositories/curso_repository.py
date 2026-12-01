from repositories.base_repository import BaseRepository


class CursoRepository(BaseRepository):
    tabela = "cursos"
    pk = "id"
    ordem_padrao = "id"

    def listar_por_instituicao(self, instituicao_id, page, limit):
        """Cursos ativos ligados a uma instituição (instituicoes.id)."""
        return self._executar(
            "SELECT c.* FROM cursos c "
            "JOIN instituicao_curso ic ON ic.curso_id = c.id "
            "WHERE ic.instituicao_id = %s AND c.ativo = 1 "
            "ORDER BY c.id LIMIT %s OFFSET %s",
            (instituicao_id, limit, (page - 1) * limit),
        )

    def contar_por_instituicao(self, instituicao_id):
        linha = self._executar(
            "SELECT COUNT(*) AS total FROM instituicao_curso ic "
            "JOIN cursos c ON c.id = ic.curso_id "
            "WHERE ic.instituicao_id = %s AND c.ativo = 1",
            (instituicao_id,),
            fetch="one",
        )
        return linha["total"]

    def listar_instituicoes_do_curso(self, curso_id, page, limit):
        """Instituições ativas que oferecem o curso (cursos.id)."""
        return self._executar(
            "SELECT i.* FROM instituicoes i "
            "JOIN instituicao_curso ic ON ic.instituicao_id = i.id "
            "WHERE ic.curso_id = %s AND i.ativo = 1 "
            "ORDER BY i.co_entidade, i.id LIMIT %s OFFSET %s",
            (curso_id, limit, (page - 1) * limit),
        )

    def contar_instituicoes_do_curso(self, curso_id):
        linha = self._executar(
            "SELECT COUNT(*) AS total FROM instituicao_curso ic "
            "JOIN instituicoes i ON i.id = ic.instituicao_id "
            "WHERE ic.curso_id = %s AND i.ativo = 1",
            (curso_id,),
            fetch="one",
        )
        return linha["total"]
