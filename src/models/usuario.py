from typing import Optional

from sqlalchemy import Identity, Index, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from helpers.database import db


class Usuario(db.Model):
    __tablename__ = "tb_usuario"
    __table_args__ = (
        Index("idx_tb_usuario_email", "email", "ativo"),
        Index("idx_tb_usuario_listagem", "ativo", "id"),
    )

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    nome: Mapped[str] = mapped_column(Text)
    email: Mapped[str] = mapped_column(Text)
    perfil: Mapped[Optional[str]] = mapped_column(Text)
    ativo_usuario: Mapped[int] = mapped_column(server_default=text("1"))
    ativo: Mapped[int] = mapped_column(server_default=text("1"))
