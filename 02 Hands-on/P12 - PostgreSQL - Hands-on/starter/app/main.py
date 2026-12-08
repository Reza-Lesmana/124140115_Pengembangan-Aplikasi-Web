from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Matkul

app = FastAPI(title="API KRS dengan PostgreSQL")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

NILAI_A = 5  # Digit terakhir NIM 124140115


class MatkulIn(BaseModel):
    kode: str = Field(..., pattern=r"^IF\d{2}-\d{5}$", examples=["IF25-22040"])
    nama: str = Field(..., min_length=3, examples=["Pemrograman Web Lanjut"])
    sks: int = Field(..., ge=1, le=6, examples=[3])
    deskripsi: str | None = Field(default=None, examples=["Mata kuliah pengembangan web fullstack"])


class MatkulOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    kode: str
    nama: str
    sks: int
    deskripsi: str | None = None


@app.get("/")
def beranda():
    return {"pesan": "API KRS PostgreSQL berjalan"}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(
    sks: int | None = None,
    batas: int = 5 + NILAI_A,
    db: Session = Depends(get_db),
):
    stmt = select(Matkul).order_by(Matkul.id)
    if sks is not None:
        stmt = stmt.where(Matkul.sks == sks)
    return db.scalars(stmt.limit(batas)).all()


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str, db: Session = Depends(get_db)):
    matkul = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if not matkul:
        raise HTTPException(
            status_code=404,
            detail=f"Mata kuliah dengan kode {kode} tidak ditemukan",
        )
    return matkul


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(body: MatkulIn, db: Session = Depends(get_db)):
    duplikat = db.scalar(select(Matkul).where(Matkul.kode == body.kode))
    if duplikat:
        raise HTTPException(
            status_code=409,
            detail=f"Mata kuliah dengan kode {body.kode} sudah terdaftar",
        )
    matkul_baru = Matkul(**body.model_dump())
    db.add(matkul_baru)
    db.commit()
    db.refresh(matkul_baru)
    return matkul_baru


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, body: MatkulIn, db: Session = Depends(get_db)):
    matkul = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if not matkul:
        raise HTTPException(
            status_code=404,
            detail=f"Mata kuliah dengan kode {kode} tidak ditemukan",
        )
    if body.kode != kode:
        cek_kode = db.scalar(select(Matkul).where(Matkul.kode == body.kode))
        if cek_kode:
            raise HTTPException(
                status_code=409,
                detail=f"Mata kuliah dengan kode {body.kode} sudah terdaftar",
            )
    matkul.kode = body.kode
    matkul.nama = body.nama
    matkul.sks = body.sks
    matkul.deskripsi = body.deskripsi
    db.commit()
    db.refresh(matkul)
    return matkul


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str, db: Session = Depends(get_db)):
    matkul = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if not matkul:
        raise HTTPException(
            status_code=404,
            detail=f"Mata kuliah dengan kode {kode} tidak ditemukan",
        )
    db.delete(matkul)
    db.commit()
    return