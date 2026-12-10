from sqlalchemy import Identity, Text
from sqlalchemy.orm import Mapped, mapped_column

from helpers.database import db


class Uf(db.Model):
    __tablename__ = "tb_uf"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    co_uf: Mapped[int] = mapped_column(unique=True)
    no_uf: Mapped[str] = mapped_column(Text)
