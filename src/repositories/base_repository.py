from contextlib import contextmanager

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from helpers.database import db
from helpers.logger import logger

CAMPOS_IGNORADOS_ESCRITA = ("ativo",)


class BaseRepository:
    """Operações CRUD + exclusão lógica e física genéricas para um modelo."""

    modelo = None
    pk = ""
    ordem_padrao = ""
    renomear = {}

    @property
    def tabela(self):
        return self.modelo.__tablename__

    @contextmanager
    def _sessao(self):
        """Entrega a sessão; em erro de banco, desfaz a transação e relança."""
        try:
            yield db.session
        except SQLAlchemyError:
            db.session.rollback()
            logger.error("Falha em uma operação na tabela '%s'", self.tabela)
            raise

    def _coluna(self, nome):
        return getattr(self.modelo, nome)

    def _colunas(self):
        return {atributo.key for atributo in self.modelo.__mapper__.column_attrs}

    def _copiar(self, registro):
        """Cópia fora da sessão, que sobrevive ao UPDATE/DELETE do original."""
        return self.modelo(
            **{coluna: getattr(registro, coluna) for coluna in self._colunas()}
        )

    def _mapear_campos(self, corpo, ignorar_pk=True):
        colunas = self._colunas()
        campos = {}
        for chave, valor in corpo.items():
            coluna = self.renomear.get(chave, chave)
            if chave in CAMPOS_IGNORADOS_ESCRITA or (ignorar_pk and coluna == self.pk):
                continue
            if coluna in colunas:
                campos[coluna] = valor
        return campos

    def _buscar_por_pk(self, sessao, id_valor):
        """Todos os registros (ativos ou não) com a chave, os ativos primeiro."""
        consulta = (
            select(self.modelo)
            .where(self._coluna(self.pk) == id_valor)
            .order_by(self.modelo.ativo.desc(), self.modelo.id)
        )
        return sessao.scalars(consulta).all()

    def listar(self, page, limit):
        consulta = (
            select(self.modelo)
            .where(self.modelo.ativo == 1)
            .order_by(self._coluna(self.ordem_padrao), self.modelo.id)
            .limit(limit)
            .offset((page - 1) * limit)
        )
        with self._sessao() as sessao:
            return sessao.scalars(consulta).all()

    def contar_ativos(self):
        consulta = (
            select(func.count()).select_from(self.modelo).where(self.modelo.ativo == 1)
        )
        with self._sessao() as sessao:
            return sessao.scalar(consulta)

    def obter(self, id_valor):
        consulta = (
            select(self.modelo)
            .where(self._coluna(self.pk) == id_valor, self.modelo.ativo == 1)
            .order_by(self.modelo.id)
            .limit(1)
        )
        with self._sessao() as sessao:
            return sessao.scalar(consulta)

    def existe_ativo(self, campo, valor):
        consulta = (
            select(self.modelo.id)
            .where(self._coluna(campo) == valor, self.modelo.ativo == 1)
            .limit(1)
        )
        with self._sessao() as sessao:
            return sessao.scalar(consulta) is not None

    def inserir(self, dados):
        campos = self._mapear_campos(dados, ignorar_pk=False)
        chave = campos.get(self.pk)
        with self._sessao() as sessao:
            if chave is not None:
                # um registro inativo com a mesma chave é substituído
                for antigo in self._buscar_por_pk(sessao, chave):
                    if not antigo.ativo:
                        sessao.delete(antigo)
                sessao.flush()
            novo = self.modelo(**campos)
            sessao.add(novo)
            sessao.commit()
            chave = getattr(novo, self.pk)
        logger.info("Registro inserido em '%s' (chave: %s)", self.tabela, chave)
        return self.obter(chave)

    def atualizar(self, id_valor, dados):
        registro = self.obter(id_valor)
        if registro is None:
            return None
        campos = self._mapear_campos(dados)
        if campos:
            with self._sessao() as sessao:
                for coluna, valor in campos.items():
                    setattr(registro, coluna, valor)
                sessao.commit()
            logger.info("Registro %s atualizado em '%s'", id_valor, self.tabela)
        return self.obter(id_valor)

    def remover(self, id_valor, tipo="logico"):
        """Retorna o registro como estava antes da exclusão, ou None se não houver."""
        with self._sessao() as sessao:
            registros = self._buscar_por_pk(sessao, id_valor)
            if not registros or (tipo == "logico" and not registros[0].ativo):
                return None
            anterior = self._copiar(registros[0])

            for registro in registros:
                if tipo == "logico":
                    registro.ativo = 0
                else:
                    sessao.delete(registro)
            sessao.commit()

        descricao = "LÓGICA" if tipo == "logico" else "FÍSICA"
        logger.info("Exclusão %s em '%s' (chave: %s)", descricao, self.tabela, id_valor)
        return anterior
