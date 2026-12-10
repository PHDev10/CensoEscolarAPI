from sqlalchemy import func, select

from models import Usuario
from repositories.base_repository import BaseRepository


class UsuarioRepository(BaseRepository):
    modelo = Usuario
    pk = "id"
    ordem_padrao = "id"
    renomear = {"ativo": "ativo_usuario"}

    def proximo_id(self):
        with self._sessao() as sessao:
            return sessao.scalar(select(func.coalesce(func.max(Usuario.id), 0) + 1))

    def id_ja_utilizado(self, id_valor):
        consulta = select(Usuario.id).where(Usuario.id == id_valor)
        with self._sessao() as sessao:
            return sessao.scalar(consulta) is not None

    def existe_email(self, email):
        return self.existe_ativo("email", email)
