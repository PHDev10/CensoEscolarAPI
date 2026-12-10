from typing import List, Optional

from sqlalchemy import ForeignKey, Identity, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from helpers.database import db

# Indicadores de infraestrutura, gravados como 0/1
CAMPOS_INDICADORES = (
    "is_internet",
    "is_biblioteca",
    "is_laboratorio_informatica",
    "is_quadra_esportes",
    "is_acessibilidade",
    "is_agua_potavel",
    "is_esgoto",
)


def _indicador():
    return mapped_column(server_default=text("0"))


class InstituicaoEnsino(db.Model):
    __tablename__ = "tb_instituicao_ensino"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    no_entidade: Mapped[str] = mapped_column(Text)
    co_entidade: Mapped[int]  # não é único
    no_uf: Mapped[Optional[str]] = mapped_column(Text)
    sg_uf: Mapped[Optional[str]] = mapped_column(Text)
    co_uf: Mapped[Optional[int]] = mapped_column(ForeignKey("tb_uf.co_uf"))
    no_municipio: Mapped[Optional[str]] = mapped_column(Text)
    co_municipio: Mapped[Optional[int]] = mapped_column(
        ForeignKey("tb_municipio.co_municipio")
    )
    nu_ano_censo: Mapped[Optional[int]]
    qt_mat_bas: Mapped[Optional[int]]
    qt_mat_inf: Mapped[Optional[int]]
    qt_mat_fund: Mapped[Optional[int]]
    qt_mat_med: Mapped[Optional[int]]
    qt_mat_prof: Mapped[Optional[int]]
    qt_mat_eja: Mapped[Optional[int]]
    qt_mat_esp: Mapped[Optional[int]]
    ativo: Mapped[int] = mapped_column(server_default=text("1"))
    is_internet: Mapped[int] = _indicador()
    is_biblioteca: Mapped[int] = _indicador()
    is_laboratorio_informatica: Mapped[int] = _indicador()
    is_quadra_esportes: Mapped[int] = _indicador()
    is_acessibilidade: Mapped[int] = _indicador()
    is_agua_potavel: Mapped[int] = _indicador()
    is_esgoto: Mapped[int] = _indicador()

    municipio: Mapped[Optional["Municipio"]] = relationship("Municipio")
    # passive_deletes: o ON DELETE CASCADE do banco remove os vínculos
    cursos: Mapped[List["InstituicaoCurso"]] = relationship(
        "InstituicaoCurso",
        back_populates="instituicao",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
