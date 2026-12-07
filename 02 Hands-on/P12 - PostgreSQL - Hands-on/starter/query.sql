-- Bag1 No.2: tambah data diri ke tabel mahasiswa laliu ambil 3 mata kuliah di KRS semester 3
INSERT INTO mahasiswa (nim, nama)
VALUES ('124140115', 'Reza Lesmana');

INSERT INTO krs (mahasiswa_id, matkul_id, semester)
VALUES
  ((SELECT id FROM mahasiswa WHERE nim = '124140115'), 1, 3),
  ((SELECT id FROM mahasiswa WHERE nim = '124140115'), 2, 3),
  ((SELECT id FROM mahasiswa WHERE nim = '124140115'), 3, 3);