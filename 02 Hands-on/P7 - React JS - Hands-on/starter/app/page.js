"use client";

import { useEffect, useState } from "react";
import KartuMatkul from "../components/KartuMatkul";

const API_URL = "http://localhost:8000/matkul";

export default function Beranda() {
  const [daftarMatkul, setDaftarMatkul] = useState([]);
  const [memuat, setMemuat] = useState(true);
  const [gagalMuat, setGagalMuat] = useState("");

  // State formulir tambah mata kuliah
  const [kode, setKode] = useState("");
  const [nama, setNama] = useState("");
  const [sks, setSks] = useState(3);

  // State pesan respons POST (201, 422, 409)
  const [pesanSukses, setPesanSukses] = useState("");
  const [pesanUmum, setPesanUmum] = useState("");
  const [errorKolom, setErrorKolom] = useState({});

  async function ambilMatkul() {
    setMemuat(true);
    setGagalMuat("");
    try {
      const res = await fetch(API_URL);
      if (!res.ok) throw new Error(`Gagal memuat data (status ${res.status})`);
      const data = await res.json();
      setDaftarMatkul(data);
    } catch (err) {
      setGagalMuat(err.message || "Gagal terhubung ke server FastAPI");
    } finally {
      setMemuat(false);
    }
  }

  useEffect(() => {
    ambilMatkul();
  }, []);

  async function handleTambah(e) {
    e.preventDefault();
    setPesanSukses("");
    setPesanUmum("");
    setErrorKolom({});

    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          kode,
          nama,
          sks: Number(sks),
        }),
      });

      if (res.status === 201) {
        setPesanSukses("Mata kuliah berhasil ditambahkan (201 Created)!");
        setKode("");
        setNama("");
        setSks(3);
        ambilMatkul();
        return;
      }

      const dataError = await res.json();

      if (res.status === 422 && Array.isArray(dataError.detail)) {
        // Petakan pesan validasi ke kolom terkait sekaligus tampilkan detail[0].msg
        const perKolom = {};
        dataError.detail.forEach((item) => {
          const namaField = item.loc?.[item.loc.length - 1];
          if (namaField) perKolom[namaField] = item.msg;
        });
        setErrorKolom(perKolom);
        setPesanUmum(`Validasi gagal (422): ${dataError.detail[0]?.msg}`);
      } else {
        setPesanUmum(dataError.detail || `Terjadi kesalahan (${res.status})`);
      }
    } catch (err) {
      setPesanUmum("Gagal mengirim data ke server FastAPI.");
    }
  }

  return (
    <main style={{ maxWidth: "640px", margin: "2rem auto", padding: "0 1rem" }}>
      <h1 style={{ marginBottom: "1rem" }}>Mata kuliah</h1>

      {/* Formulir Tambah Mata Kuliah */}
      <form
        onSubmit={handleTambah}
        style={{
          border: "1px solid #d1d5db",
          borderRadius: "8px",
          padding: "16px",
          marginBottom: "24px",
        }}
      >
        <h2 style={{ fontSize: "1.1rem", marginTop: 0 }}>Tambah Mata Kuliah</h2>

        <div style={{ marginBottom: "12px" }}>
          <label style={{ display: "block", marginBottom: "4px" }}>Kode</label>
          <input
            type="text"
            placeholder="Contoh: IF25-22020"
            value={kode}
            onChange={(e) => setKode(e.target.value)}
            style={{ width: "100%", padding: "8px", boxSizing: "border-box" }}
          />
          {errorKolom.kode && (
            <p style={{ color: "#dc2626", fontSize: "0.85rem", margin: "4px 0 0" }}>
              {errorKolom.kode}
            </p>
          )}
        </div>

        <div style={{ marginBottom: "12px" }}>
          <label style={{ display: "block", marginBottom: "4px" }}>Nama Mata Kuliah</label>
          <input
            type="text"
            placeholder="Minimal 3 karakter"
            value={nama}
            onChange={(e) => setNama(e.target.value)}
            style={{ width: "100%", padding: "8px", boxSizing: "border-box" }}
          />
          {errorKolom.nama && (
            <p style={{ color: "#dc2626", fontSize: "0.85rem", margin: "4px 0 0" }}>
              {errorKolom.nama}
            </p>
          )}
        </div>

        <div style={{ marginBottom: "12px" }}>
          <label style={{ display: "block", marginBottom: "4px" }}>SKS</label>
          <input
            type="number"
            value={sks}
            onChange={(e) => setSks(e.target.value)}
            style={{ width: "100%", padding: "8px", boxSizing: "border-box" }}
          />
          {errorKolom.sks && (
            <p style={{ color: "#dc2626", fontSize: "0.85rem", margin: "4px 0 0" }}>
              {errorKolom.sks}
            </p>
          )}
        </div>

        {pesanUmum && (
          <p style={{ color: "#dc2626", fontSize: "0.9rem", marginBottom: "10px" }}>
            {pesanUmum}
          </p>
        )}
        {pesanSukses && (
          <p style={{ color: "#16a34a", fontSize: "0.9rem", marginBottom: "10px" }}>
            {pesanSukses}
          </p>
        )}

        <button
          type="submit"
          style={{
            backgroundColor: "#2563eb",
            color: "#ffffff",
            border: "none",
            borderRadius: "6px",
            padding: "8px 16px",
            cursor: "pointer",
          }}
        >
          Simpan Mata Kuliah
        </button>
      </form>

      {/* Daftar Mata Kuliah dari FastAPI */}
      {memuat && <p>Memuat daftar mata kuliah...</p>}
      {gagalMuat && <p style={{ color: "#dc2626" }}>{gagalMuat}</p>}

      {!memuat &&
        !gagalMuat &&
        daftarMatkul.map((item) => (
          <KartuMatkul
            key={item.kode}
            kode={item.kode}
            nama={item.nama}
            sks={item.sks}
          />
        ))}
    </main>
  );
}