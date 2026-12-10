from sqlalchemy import ForeignKey, Identity, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from helpers.database import db


class Municipio(db.Model):
    __tablename__ = "tb_municipio"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    co_municipio: Mapped[int] = mapped_column(unique=True)
    co_uf: Mapped[int] = mapped_column(ForeignKey("tb_uf.co_uf"))
    no_municipio: Mapped[str] = mapped_column(Text)

    uf: Mapped["Uf"] = relationship("Uf")
