from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import engine
from app.models import Item, Kategori

DATA_AWAL = [
    ("Pantai Mutun", "Pantai", "Pesawaran", 25000, "08.00-18.00"),
    ("Pantai Gigi Hiu", "Pantai", "Tanggamus", 20000, "09.00-17.00"),
    ("Air Terjun Way Lalaan", "Air Terjun", "Tanggamus", 10000, "09.00-17.00"),
    ("Rio by the Beach", "Pantai", "Lampung Selatan", 40000, "07.00-20.00"),
    ("Navara City Park", "Taman Bermain", "Kota Bandar Lampung", 50000, "08.00-21.00"),
    ("Krakatau Park", "Taman Bermain", "Lampung Selatan", 100000, "09.00-17.00"),
    ("Lampung Marriott Resort & Spa", "Resort", "Pesawaran", 1900000, "09.00-22.00"),
    ("Raden Intan Beach", "Pantai", "Lampung Selatan", 15000, "09.00-18.00"),
    ("Lentana", "Waterpark", "Tanggamus", 20000, "09.00-17.00"),
]

with Session(engine) as db:
    map_kat = {}
    for _, nama_kat, _, _, _ in DATA_AWAL:
        if nama_kat not in map_kat:
            kat = db.scalar(select(Kategori).where(Kategori.nama == nama_kat))
            if not kat:
                kat = Kategori(nama=nama_kat, deskripsi=f"Destinasi kategori {nama_kat} di Lampung")
                db.add(kat)
                db.flush()
            map_kat[nama_kat] = kat.id

    for judul, nama_kat, kab, harga, jam in DATA_AWAL:
        ada = db.scalar(select(Item).where(Item.judul == judul))
        if not ada:
            db.add(
                Item(
                    kategori_id=map_kat[nama_kat],
                    judul=judul,
                    kabupaten=kab,
                    harga=harga,
                    jam_buka=jam,
                )
            )
    db.commit()
print("Seed data TIYUH EXPLORE berhasil!")
