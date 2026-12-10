from typing import Optional

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from helpers.database import db


class InstituicaoCurso(db.Model):
    """Associação N:N entre instituição e curso, com os números do censo."""

    __tablename__ = "tb_instituicao_curso"

    instituicao_id: Mapped[int] = mapped_column(
        ForeignKey("tb_instituicao_ensino.id", ondelete="CASCADE"), primary_key=True
    )
    curso_id: Mapped[int] = mapped_column(
        ForeignKey("tb_curso_tecnico.id", ondelete="CASCADE"), primary_key=True
    )
    ano_censo: Mapped[Optional[int]]
    qt_cursos: Mapped[Optional[int]]
    qt_matriculas: Mapped[Optional[int]]

    instituicao: Mapped["InstituicaoEnsino"] = relationship(
        "InstituicaoEnsino", back_populates="cursos"
    )
    curso: Mapped["CursoTecnico"] = relationship(
        "CursoTecnico", back_populates="instituicoes"
    )
