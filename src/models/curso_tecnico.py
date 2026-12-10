from typing import List, Optional

from sqlalchemy import Identity, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from helpers.database import db


class CursoTecnico(db.Model):
    __tablename__ = "tb_curso_tecnico"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    co_curso: Mapped[int] = mapped_column(unique=True)
    no_curso: Mapped[str] = mapped_column(Text)
    ativo: Mapped[int] = mapped_column(server_default=text("1"))
    co_area: Mapped[Optional[int]]
    no_area: Mapped[Optional[str]] = mapped_column(Text)

    instituicoes: Mapped[List["InstituicaoCurso"]] = relationship(
        "InstituicaoCurso",
        back_populates="curso",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
