from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Kategori(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nama: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    deskripsi: Mapped[str | None] = mapped_column(Text, nullable=True)

    items: Mapped[list["Item"]] = relationship(back_populates="kategori_rel")


class Item(Base):
    __tablename__ = "item"
    __table_args__ = (
        CheckConstraint("harga >= 0", name="item_harga_check"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    kategori_id: Mapped[int] = mapped_column(
        ForeignKey("kategori.id", ondelete="RESTRICT"), nullable=False
    )
    judul: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    kabupaten: Mapped[str] = mapped_column(String(80), nullable=False)
    harga: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    jam_buka: Mapped[str] = mapped_column(String(30), nullable=False)

    kategori_rel: Mapped["Kategori"] = relationship(back_populates="items")
