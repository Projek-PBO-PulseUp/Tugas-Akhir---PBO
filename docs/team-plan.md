# Team Plan — PulseUP (Kelompok 2)

Mata kuliah: ISP132 Pemrograman Berorientasi Objek, Universitas Jambi. Repositori: https://github.com/cow-907/Tugas-Akhir---PBO

## Tujuan

PulseUP merupakan aplikasi web pemantauan kesehatan startup berbasis Python dan Flask. Sistem menilai tiga metrik, yaitu keuangan, produk, dan pengguna, untuk menentukan status SEHAT, WASPADA, atau KRITIS serta memberikan rekomendasi.

## Lingkup Sistem

Fitur yang dikembangkan:
- Pemilihan peran Tim Startup dan Mentor.
- Identifikasi tim menggunakan ID tim.
- Input data metrik keuangan, produk, dan pengguna.
- Validasi data masukan.
- Perhitungan skor dan penentuan status kesehatan startup.
- Penampilan hasil evaluasi dan rekomendasi.
- Rekapitulasi dan filter hasil penilaian untuk Mentor.

Batasan sistem:
- Belum menggunakan database.
- Belum menyediakan fitur login.
- Data tim menggunakan data contoh dan disimpan sementara di memori.
- Penilaian berfokus pada bulan berjalan dan belum menyimpan riwayat antarbulan.

## Peran Anggota

| Anggota | Peran | Berkas yang dipegang |
|---|---|---|
| Selvy Amanda Saputri | Ketua, desain class dan SOLID, review kode | `metrik.py`, `uji_web.py` |
| M. Akmal Faizhin Hafiz | Backend domain dan rute Flask | `tim_startup.py`, `penilai.py`, `app.py` |
| Salma Mahira | Pengujian dan template halaman | `mentor.py`, `data_tim.py`, `uji_class.py`, `templates/` |
| Rionza | Pemilik repositori, dokumentasi, integrasi | `adaptor_form.py`, `uji_adaptor.py`, `static/`, `README.md`, `docs/`, `.github/` |

## Kesepakatan Kerja

- Satu issue, satu branch, satu pull request.
- Nama branch menggunakan format `feat/<nomor>-<ringkasan>`.
- Maksimal dua kartu berada di kolom In Progress untuk seluruh tim.
- Setiap anggota melakukan commit dari laptop dan akun GitHub masing-masing.
- Email Git harus sesuai dengan email akun GitHub.
- Tidak ada push langsung ke branch `main`; perubahan dilakukan melalui pull request.
- Minimal satu rekan membaca perubahan kode sebelum pull request di-merge.
- Pertemuan singkat dilakukan setiap awal sesi untuk membahas hasil, rencana, dan hambatan.

## Awalan Pesan Commit

- `feat:` untuk fitur baru.
- `fix:` untuk perbaikan.
- `test:` untuk pengujian.
- `docs:` untuk dokumentasi.
- `chore:` untuk pekerjaan penunjang.

Setiap pesan commit menyertakan nomor issue, misalnya:

`feat: form input data metrik (#9)`

## Hasil Implementasi dan Pengujian

Aplikasi PulseUP telah dikembangkan menggunakan Python dan Flask dengan pemisahan antara class domain, adaptor form, dan antarmuka web.

Pengujian dilakukan melalui file `jalankan_semua_uji.py`, yang menjalankan tiga kelompok pengujian:
- `uji_class.py`
- `uji_adaptor.py`
- `uji_web.py`

Hasil pengujian terakhir pada branch `main`:

| Keterangan | Hasil |
|---|---:|
| Total pengujian | 107 |
| Pengujian gagal | 0 |
| Error | 0 |
| Status | Berhasil |

Seluruh 107 pengujian berhasil dijalankan.

## Definition of Done

Pekerjaan dinyatakan selesai apabila:
- Kriteria penerimaan pada issue terpenuhi.
- Seluruh pengujian dijalankan dan hasilnya dicatat.
- Perubahan kode telah diperiksa oleh rekan satu tim.
- Tidak ada `.venv`, `__pycache__`, atau kata sandi yang ikut di-commit.
- Pull request telah di-merge ke `main`.
- Kartu pada GitHub Projects dipindahkan ke Done.

## Papan Kanban

Pengelolaan pekerjaan menggunakan GitHub Projects pada papan `PulseUP Project`, dengan kolom:
- Backlog
- Ready
- In Progress
- Review
- Done

Field tambahan yang digunakan adalah Priority, Estimate, dan Target date.