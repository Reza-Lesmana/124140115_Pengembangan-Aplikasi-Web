-- Bag1 No.2: tambah data diri ke tabel mahasiswa laliu ambil 3 mata kuliah di KRS semester 3
INSERT INTO mahasiswa (nim, nama)
VALUES ('124140115', 'Reza Lesmana');

INSERT INTO krs (mahasiswa_id, matkul_id, semester)
VALUES
  ((SELECT id FROM mahasiswa WHERE nim = '124140115'), 1, 3),
  ((SELECT id FROM mahasiswa WHERE nim = '124140115'), 2, 3),
  ((SELECT id FROM mahasiswa WHERE nim = '124140115'), 3, 3);

-- bag1 no3 : query krs lengkapp join 3 tabel
SELECT m.nim, m.nama AS nama_mahasiswa, mk.kode, mk.nama AS nama_matkul, mk.sks, k.semester
FROM krs k
JOIN mahasiswa m ON k.mahasiswa_id = m.id
JOIN matkul mk ON k.matkul_id = mk.id
WHERE k.semester = 3
ORDER BY m.nim, mk.kode;


-- bag 1 no4 Ttotal sks per mahasiswa yg di atas 6 (GROUP BY dan HAVING)
SELECT m.nim, m.nama, SUM(mk.sks) AS total_sks
FROM krs k
JOIN mahasiswa m ON k.mahasiswa_id = m.id
JOIN matkul mk ON k.matkul_id = mk.id
GROUP BY m.id, m.nim, m.nama
HAVING SUM(mk.sks) > 6
ORDER BY total_sks DESC;