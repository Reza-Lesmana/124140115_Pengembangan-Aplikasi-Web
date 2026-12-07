from fastapi import FastAPI, HTTPException


from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#bag 3 no1: matkulin matkulout
class MatkulIn(BaseModel):
    kode: str = Field(..., pattern=r"^IF\d{2}-\d{5}$", examples=["IF25-22020"])
    nama: str = Field(..., min_length=3, examples=["Kecerdasan Buatan"])
    sks: int = Field(..., ge=1, le=6, examples=[3])


class MatkulOut(BaseModel):
    kode: str
    nama: str
    sks: int

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


NILAI_A = 5  # Digit terakhir NIM 124140115


# TODO 1: GET /matkul dengan query sks (opsional) dan batas (bawaan 5 + A)
@app.get("/matkul")
def daftar_matkul(sks: int | None = None, batas: int = 5 + NILAI_A):
    hasil = DATA
    if sks is not None:
        hasil = [m for m in hasil if m["sks"] == sks]
    return hasil[:batas]

# TODO 2: GET /matkul/{kode}, 404 bila tidak ada
@app.get("/matkul/{kode}")
def detail_matkul(kode: str):
    for m in DATA:
        if m["kode"] == kode:
            return m
    raise HTTPException(
        status_code=404,
        detail=f"Mata kuliah dengan kode {kode} tidak ditemukan",
    )

#bag2 no4: bales sapaan
@app.get("/halo/{nama}")
def sapa_nama(nama: str):
    return {"pesan": f"Halo, {nama}! Selamat datang di API KRS."}


#bag3 no 2 POST /matkul (201 Created, 409 Conflict bila kode sudah ada) (TODO 3)
@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(body: MatkulIn):
    for m in DATA:
        if m["kode"] == body.kode:
            raise HTTPException(
                status_code=409,
                detail=f"Mata kuliah dengan kode {body.kode} sudah terdaftar",
            )
    matkul_baru = body.model_dump()
    DATA.append(matkul_baru)
    return matkul_baru

#bag 3 no4: PUT /matkul/{kode}  (TODO 4)
@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, body: MatkulIn):
    for i, m in enumerate(DATA):
        if m["kode"] == kode:
            DATA[i] = body.model_dump()
            return DATA[i]
    raise HTTPException(
        status_code=404,
        detail=f"Mata kuliah dengan kode {kode} tidak ditemukan",
    )


#baggg4 no 1 DELETE /matkul/{kode} (204 No Content)
@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    for i, m in enumerate(DATA):
        if m["kode"] == kode:
            DATA.pop(i)
            return
    raise HTTPException(
        status_code=404,
        detail=f"Mata kuliah dengan kode {kode} tidak ditemukan",
    )
