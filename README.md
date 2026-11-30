# PulseUP — Sistem Pemantauan Kesehatan Startup

Aplikasi web berbasis **Python** dengan pendekatan **Object-Oriented Programming (OOP)** untuk membantu memantau kesehatan startup melalui tiga metrik, yaitu keuangan, produk, dan pengguna.

Proyek mata kuliah **Analisis dan Desain Pemrograman Berorientasi Objek (Python)** Program Studi Sistem Informasi, Fakultas Sains dan Teknologi, Universitas Jambi — Tahun 2026.

| Informasi | Keterangan |
|---|---|
| Status | Implementasi dan integrasi akhir |
| Bahasa | Python 3 |
| Framework | Flask |
| Pengujian | 107 pengujian berhasil |
| Penyimpanan data | Sementara di memori |

---

## 1. Deskripsi

**PulseUP** merupakan sistem pemantauan kesehatan startup yang menilai kondisi startup berdasarkan tiga aspek, yaitu keuangan, produk, dan pengguna.

Sistem menghitung skor, menentukan status kesehatan startup, serta memberikan rekomendasi berdasarkan hasil penilaian.

Status kesehatan terdiri dari:
- **SEHAT**
- **WASPADA**
- **KRITIS**

## 2. Pengguna dan Fitur

Sistem memiliki dua peran pengguna.

### Tim Startup
- Memilih peran Tim Startup.
- Memasukkan ID tim untuk identifikasi.
- Mengisi data metrik keuangan, produk, dan pengguna.
- Mendapatkan validasi apabila input tidak sesuai.
- Melihat hasil penilaian dan rekomendasi.

### Mentor
- Melihat rekapitulasi tim yang sudah dievaluasi.
- Memfilter tim berdasarkan status kesehatan.
- Melihat skor, status, dan hasil penilaian tim.

## 3. Metrik Penilaian

| Metrik | Data Masukan | Dasar Penilaian |
|---|---|---|
| MetrikKeuangan | Saldo kas dan pengeluaran bulanan | Runway atau kemampuan kas membiayai operasional |
| MetrikProduk | Target dan capaian milestone | Persentase milestone yang tercapai |
| MetrikPengguna | Jumlah pengguna dan target pengguna | Persentase pencapaian target pengguna |

### Ambang Batas Status

| Metrik | SEHAT | WASPADA | KRITIS |
|---|---|---|---|
| Keuangan | ≥ 6 bulan | ≥ 3 dan < 6 bulan | < 3 bulan |
| Produk | ≥ 50% | ≥ 25% dan < 50% | < 25% |
| Pengguna | ≥ 80% | ≥ 50% dan < 80% | < 50% |

Status keseluruhan ditentukan berdasarkan status terburuk dari ketiga metrik. Urutan tingkat risiko adalah:

`SEHAT < WASPADA < KRITIS`

Skor akhir dihitung dari rata-rata skor ketiga metrik. Sistem juga memberikan rekomendasi berdasarkan metrik yang belum mencapai status SEHAT.

## 4. Validasi Input

Sistem melakukan validasi terhadap data yang dimasukkan pengguna, antara lain:
- Menolak input kosong dan input yang bukan angka.
- Menolak angka negatif.
- Menolak angka yang tidak valid atau tidak terbatas.
- Memastikan target produk dan pengguna lebih dari nol.
- Memastikan pengeluaran bulanan lebih dari nol agar runway dapat dihitung.
- Memastikan data target dan capaian yang harus berupa bilangan bulat tidak menggunakan pecahan.
- Memastikan capaian milestone tidak melebihi targetnya.

Validasi dilakukan pada lapisan domain dan adaptor form agar data yang diproses tetap sesuai ketentuan.

## 5. Penerapan OOP

Beberapa konsep OOP yang diterapkan dalam proyek ini:

- **Encapsulation:** menjaga validitas data melalui validasi di dalam class.
- **Inheritance:** class MetrikKeuangan, MetrikProduk, dan MetrikPengguna merupakan turunan dari class Metrik.
- **Polymorphism:** setiap jenis metrik memiliki cara perhitungan skor dan status masing-masing.
- **Abstraction:** class Metrik menjadi class abstrak yang mendefinisikan method yang harus diterapkan oleh subclass.

### Prinsip SOLID

- **Single Responsibility Principle (SRP):** tanggung jawab pengelolaan metrik, penilaian, data tim, dan tampilan dipisahkan.
- **Open/Closed Principle (OCP):** penilaian menggunakan perilaku objek metrik sehingga jenis metrik dapat dikembangkan tanpa mengubah seluruh proses penilaian.

## 6. Struktur File

```text
Tugas-Akhir---PBO/
├── .github/
├── docs/
│   └── team-plan.md
├── static/
│   └── style.css
├── templates/
│   ├── base.html
│   ├── beranda.html
│   ├── galat.html
│   ├── hasil.html
│   ├── identifikasi.html
│   ├── input_data.html
│   └── rekap_mentor.html
├── adaptor_form.py
├── app.py
├── bukti_eksekusi.py
├── data_tim.py
├── jalankan_semua_uji.py
├── mentor.py
├── metrik.py
├── penilai.py
├── requirements.txt
├── tim_startup.py
├── uji_adaptor.py
├── uji_class.py
└── uji_web.py
```

### Fungsi File Utama

| File | Fungsi |
|---|---|
| `metrik.py` | Class metrik abstrak dan tiga subclass metrik |
| `tim_startup.py` | Mengelola data dan hasil evaluasi tim startup |
| `penilai.py` | Menghitung skor akhir, status, dan rekomendasi |
| `mentor.py` | Mengelola rekapitulasi dan filter hasil penilaian |
| `data_tim.py` | Menyediakan data tim contoh |
| `adaptor_form.py` | Menghubungkan data formulir dengan class domain |
| `app.py` | Menjalankan aplikasi web menggunakan Flask |
| `uji_class.py` | Pengujian class domain |
| `uji_adaptor.py` | Pengujian adaptor form |
| `uji_web.py` | Pengujian aplikasi web |
| `jalankan_semua_uji.py` | Menjalankan seluruh pengujian sekaligus |

## 7. Cara Menjalankan Aplikasi

Pastikan Python sudah terpasang dan terminal berada di folder proyek.

### 1. Instal dependensi

```bash
pip install -r requirements.txt
```

### 2. Jalankan aplikasi

```bash
python app.py
```

Setelah server berjalan, buka alamat lokal yang ditampilkan pada terminal melalui browser.

### 3. Menjalankan seluruh pengujian

```bash
python jalankan_semua_uji.py
```

File tersebut menjalankan tiga kelompok pengujian:
- `uji_class`
- `uji_adaptor`
- `uji_web`

## 8. Hasil Pengujian

Pengujian dilakukan menggunakan file `jalankan_semua_uji.py`.

**Hasil pengujian terakhir:**

| Keterangan | Hasil |
|---|---:|
| Total pengujian | 107 |
| Gagal | 0 |
| Error | 0 |
| Status | Berhasil |

Seluruh 107 pengujian berhasil dijalankan tanpa kegagalan maupun error.

## 9. Batasan Sistem

- Sistem memiliki dua peran, yaitu Tim Startup dan Mentor.
- Penilaian menggunakan tiga metrik: keuangan, produk, dan pengguna.
- Data tim yang digunakan merupakan data contoh.
- Data disimpan sementara di memori selama aplikasi berjalan.
- Sistem belum menggunakan database.
- Sistem belum menyediakan fitur login.
- Sistem berfokus pada data bulan berjalan dan belum menyimpan riwayat penilaian antarperiode.

## 10. Tim Pengembang

| Nama | NIM | Peran |
|---|---|---|
| Selvy Amanda Saputri | F1E125069 | Ketua, desain class, prinsip SOLID, dan review kode |
| M. Akmal Faizhin Hafiz | F1E125073 | Backend domain dan rute Flask |
| Salma Mahira | F1E125029 | Pengujian dan template halaman |
| Rionza | F1E125015 | Dokumentasi, pemilik repositori, dan integrasi |

**Dosen Pengampu:** Edi Saputra, S.T., M.Sc.; Pariyadi, S.Kom., M.Kom.; Hamzah Alghifari, M.Kom.; Muhammad Damas Fatih, S.Kom., M.Kom.

## 11. Referensi

1. E. Ries, *The Lean Startup*. Crown Business, 2011.
2. D. Skok, "SaaS Metrics 2.0 – A Guide to Measuring and Improving What Matters," *For Entrepreneurs*.
3. K. A. Lambert, *Fundamentals of Python: First Programs*, 2nd ed. Cengage Learning, 2017.
4. R. C. Martin, *Agile Software Development, Principles, Patterns, and Practices*. Prentice Hall, 2002.
5. Python Software Foundation, "abc — Abstract Base Classes," *Python Documentation*.
