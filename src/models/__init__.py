"""Modelos ORM. Importar o pacote registra todos, e as relações usam nomes em string.

As tabelas tb_* são criadas e carregadas pelo CensoEscolarData; a API só cria a
tb_usuario.
"""
from models.curso_tecnico import CursoTecnico
from models.instituicao_curso import InstituicaoCurso
from models.instituicao_ensino import CAMPOS_INDICADORES, InstituicaoEnsino
from models.municipio import Municipio
from models.uf import Uf
from models.usuario import Usuario

__all__ = [
    "CAMPOS_INDICADORES",
    "CursoTecnico",
    "InstituicaoCurso",
    "InstituicaoEnsino",
    "Municipio",
    "Uf",
    "Usuario",
]
