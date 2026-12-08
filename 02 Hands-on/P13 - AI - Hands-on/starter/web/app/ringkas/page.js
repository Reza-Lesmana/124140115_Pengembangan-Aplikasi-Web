"use client";

import { useRef, useState } from "react";

const CONTOH_TEKS =
  "Pengumuman Akademik: Seluruh mahasiswa Program Studi Teknik Informatika wajib melakukan pengisian KRS semester genap paling lambat tanggal 20 Desember 2026 melalui portal akademik. Mahasiswa yang melewati batas waktu akan dikenakan sanksi administrasi sesuai ketentuan.";

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [status, setStatus] = useState("");
  const [hasil, setHasil] = useState(null);
  const [galat, setGalat] = useState("");
  const abortRef = useRef(null);

  async function handleRingkas(e) {
    e.preventDefault();
    setGalat("");
    setHasil(null);
    setMemuat(true);
    setStatus("Sedang memproses ringkasan dengan AI... (perkiraan waktu: ~2-5 detik)");

    const controller = new AbortController();
    abortRef.current = controller;

    try {
      const resp = await fetch("http://127.0.0.1:8000/ringkas", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks }),
        signal: controller.signal,
      });

      if (!resp.ok) {
        const errData = await resp.json().catch(() => ({}));
        if (resp.status === 502) {
          throw new Error("Galat 502 Bad Gateway: Layanan AI mengembalikan format yang tidak valid.");
        }
        if (resp.status === 422) {
          throw new Error("Galat 422: Teks harus memiliki panjang antara 50 hingga 4500 karakter.");
        }
        throw new Error(errData.detail || `Terjadi kesalahan server (${resp.status}).`);
      }

      const data = await resp.json();
      setHasil({
        kategori: data.kategori,
        poinText: data.poin.join("\n"),
      });
      setStatus("");
    } catch (err) {
      if (err.name === "AbortError") {
        setStatus("Permintaan ringkasan dibatalkan oleh pengguna.");
      } else {
        setStatus("");
        setGalat(err.message || "Gagal terhubung ke server FastAPI. Pastikan server aktif.");
      }
    } finally {
      setMemuat(false);
      abortRef.current = null;
    }
  }

  function handleBatal() {
    if (abortRef.current) {
      abortRef.current.abort();
    }
  }

  return (
    <main style={{ maxWidth: 680, margin: "2rem auto", fontFamily: "sans-serif", padding: "0 1rem" }}>
      <h1>Ringkas Pengumuman</h1>

      <form onSubmit={handleRingkas}>
        <div style={{ marginBottom: "0.75rem" }}>
          <button type="button" onClick={() => setTeks(CONTOH_TEKS)} disabled={memuat}>
            Isi Contoh Pengumuman
          </button>
        </div>

        <textarea
          rows={6}
          style={{ width: "100%", padding: "0.5rem" }}
          placeholder="Tempel teks pengumuman minimal 50 karakter..."
          value={teks}
          onChange={(e) => setTeks(e.target.value)}
        />

        <div style={{ marginTop: "0.75rem", display: "flex", gap: "0.5rem" }}>
          <button type="submit" disabled={memuat}>
            {memuat ? "Memproses..." : "Ringkas"}
          </button>

          {memuat && (
            <button type="button" onClick={handleBatal}>
              Batalkan
            </button>
          )}
        </div>
      </form>

      {status && <p style={{ marginTop: "1rem", color: "#0369a1" }}>{status}</p>}

      {galat && (
        <div style={{ marginTop: "1rem", padding: "0.75rem", background: "#fee2e2", color: "#991b1b" }}>
          {galat}
        </div>
      )}

      {hasil && (
        <section style={{ marginTop: "1.5rem", padding: "1rem", border: "1px solid #cbd5e1", borderRadius: 8 }}>
          <span
            style={{
              display: "inline-block",
              padding: "0.2rem 0.6rem",
              background: "#dbeafe",
              color: "#1e40af",
              fontWeight: "bold",
              borderRadius: 4,
              marginBottom: "0.75rem",
            }}
          >
            Dibuat AI (Dapat Diedit)
          </span>

          <div style={{ marginBottom: "0.75rem" }}>
            <label style={{ display: "block", fontWeight: "bold" }}>Kategori:</label>
            <select
              value={hasil.kategori}
              onChange={(e) => setHasil({ ...hasil, kategori: e.target.value })}
            >
              <option value="akademik">akademik</option>
              <option value="administrasi">administrasi</option>
              <option value="kegiatan">kegiatan</option>
              <option value="umum">umum</option>
            </select>
          </div>

          <div>
            <label style={{ display: "block", fontWeight: "bold" }}>Poin Ringkasan (Edit jika perlu):</label>
            <textarea
              rows={4}
              style={{ width: "100%", padding: "0.5rem" }}
              value={hasil.poinText}
              onChange={(e) => setHasil({ ...hasil, poinText: e.target.value })}
            />
          </div>
        </section>
      )}
    </main>
  );
}
