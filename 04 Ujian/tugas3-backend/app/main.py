from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Item, Kategori

app = FastAPI(title="API TIYUH EXPLORE - Destinasi Wisata Lampung")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class KategoriIn(BaseModel):
    nama: str = Field(..., min_length=2, max_length=50, examples=["Pantai"])
    deskripsi: str | None = Field(default=None, examples=["Wisata pesisir dan bahari"])


class KategoriOut(BaseModel):
    id: int
    nama: str
    deskripsi: str | None = None


class ItemIn(BaseModel):
    judul: str = Field(..., min_length=2, max_length=120, examples=["Pantai Mutun"])
    kategori_id: int | None = Field(default=None, examples=[1])
    kategori: str | None = Field(default=None, examples=["Pantai"])
    kabupaten: str = Field(..., min_length=2, max_length=80, examples=["Pesawaran"])
    harga: int = Field(..., ge=0, examples=[25000])
    jamBuka: str = Field(..., min_length=3, max_length=30, examples=["08.00-18.00"])


class ItemOut(BaseModel):
    id: int
    kategori_id: int
    kategori: str
    judul: str
    kabupaten: str
    harga: int
    jamBuka: str


def serialize_item(item: Item) -> ItemOut:
    return ItemOut(
        id=item.id,
        kategori_id=item.kategori_id,
        kategori=item.kategori_rel.nama if item.kategori_rel else "",
        judul=item.judul,
        kabupaten=item.kabupaten,
        harga=item.harga,
        jamBuka=item.jam_buka,
    )


def resolve_kategori_id(body: ItemIn, db: Session) -> int:
    if body.kategori_id is not None:
        kat = db.get(Kategori, body.kategori_id)
        if not kat:
            raise HTTPException(status_code=404, detail="Kategori ID tidak ditemukan")
        return kat.id
    if body.kategori:
        kat = db.scalar(select(Kategori).where(Kategori.nama.ilike(body.kategori.strip())))
        if not kat:
            kat = Kategori(nama=body.kategori.strip())
            db.add(kat)
            db.flush()
        return kat.id
    raise HTTPException(status_code=422, detail="Wajib mengisi kategori_id atau nama kategori")


@app.get("/")
def beranda():
    return {"pesan": "API TIYUH EXPLORE PostgreSQL aktif"}


@app.get("/kategori", response_model=list[KategoriOut])
def daftar_kategori(db: Session = Depends(get_db)):
    return db.scalars(select(Kategori).order_by(Kategori.id)).all()


@app.post("/kategori", response_model=KategoriOut, status_code=201)
def tambah_kategori(body: KategoriIn, db: Session = Depends(get_db)):
    duplikat = db.scalar(select(Kategori).where(Kategori.nama.ilike(body.nama.strip())))
    if duplikat:
        raise HTTPException(status_code=409, detail=f"Kategori '{body.nama}' sudah ada")
    kat = Kategori(nama=body.nama.strip(), deskripsi=body.deskripsi)
    db.add(kat)
    db.commit()
    db.refresh(kat)
    return kat


@app.get("/item", response_model=list[ItemOut])
def daftar_item(q: str | None = None, kategori_id: int | None = None, db: Session = Depends(get_db)):
    stmt = select(Item).options(joinedload(Item.kategori_rel)).order_by(Item.id)
    if kategori_id is not None:
        stmt = stmt.where(Item.kategori_id == kategori_id)
    if q:
        stmt = stmt.where(Item.judul.ilike(f"%{q}%"))
    items = db.scalars(stmt).all()
    return [serialize_item(i) for i in items]


@app.get("/item/{item_id}", response_model=ItemOut)
def detail_item(item_id: int, db: Session = Depends(get_db)):
    item = db.scalar(
        select(Item).options(joinedload(Item.kategori_rel)).where(Item.id == item_id)
    )
    if not item:
        raise HTTPException(status_code=404, detail="Destinasi wisata tidak ditemukan")
    return serialize_item(item)


@app.post("/item", response_model=ItemOut, status_code=201)
def tambah_item(body: ItemIn, db: Session = Depends(get_db)):
    duplikat = db.scalar(select(Item).where(Item.judul.ilike(body.judul.strip())))
    if duplikat:
        raise HTTPException(status_code=409, detail=f"Destinasi '{body.judul}' sudah terdaftar")
    kat_id = resolve_kategori_id(body, db)
    item_baru = Item(
        kategori_id=kat_id,
        judul=body.judul.strip(),
        kabupaten=body.kabupaten.strip(),
        harga=body.harga,
        jam_buka=body.jamBuka.strip(),
    )
    db.add(item_baru)
    db.commit()
    item_saved = db.scalar(
        select(Item).options(joinedload(Item.kategori_rel)).where(Item.id == item_baru.id)
    )
    return serialize_item(item_saved)


@app.put("/item/{item_id}", response_model=ItemOut)
def ubah_item(item_id: int, body: ItemIn, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Destinasi wisata tidak ditemukan")
    duplikat = db.scalar(
        select(Item).where(Item.judul.ilike(body.judul.strip()), Item.id != item_id)
    )
    if duplikat:
        raise HTTPException(status_code=409, detail=f"Destinasi '{body.judul}' sudah terdaftar")
    item.kategori_id = resolve_kategori_id(body, db)
    item.judul = body.judul.strip()
    item.kabupaten = body.kabupaten.strip()
    item.harga = body.harga
    item.jam_buka = body.jamBuka.strip()
    db.commit()
    item_updated = db.scalar(
        select(Item).options(joinedload(Item.kategori_rel)).where(Item.id == item_id)
    )
    return serialize_item(item_updated)


@app.delete("/item/{item_id}", status_code=204)
def hapus_item(item_id: int, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Destinasi wisata tidak ditemukan")
    db.delete(item)
    db.commit()
    return
