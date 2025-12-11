from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class BaseEntity(DeclarativeBase):
    """"""


class Purl2CPEEntity(BaseEntity):
    __tablename__ = "purl2cpe"

    purl: Mapped[str] = mapped_column(primary_key=True)
    cpe: Mapped[str]
