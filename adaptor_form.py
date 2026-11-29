"""
adaptor_form.py
Jembatan antara data form (teks) dan lapisan domain PulseUP.

Berkas ini TIDAK mengimpor Flask, sehingga seluruh logikanya dapat diuji
dengan unittest biasa tanpa menjalankan server. View di app.py hanya
memanggil fungsi-fungsi di sini (pemisahan tampilan dan logika, SRP).
"""
from metrik import (DataTidakValidError, MetrikKeuangan, MetrikPengguna,
                    MetrikProduk, Status)

# Satu entri per metrik: (kunci, class, nilai aman awal, urutan kolom form).
# Nilai aman awal dipakai agar setiap kolom dapat divalidasi satu per satu
# sehingga pengguna melihat pesan kesalahan pada kolom yang tepat.
_PEMBUAT_METRIK = (
    ("keuangan", MetrikKeuangan, (1, 1), ("saldo_kas", "pengeluaran_bulanan")),
    ("produk", MetrikProduk, (10 ** 9, 0), ("target_milestone", "capaian_milestone")),
    ("pengguna", MetrikPengguna, (0, 1), ("jumlah_pengguna", "target_pengguna")),
)

# Semua kolom form, dipakai template untuk menampilkan ulang isian pengguna.
KOLOM_FORM = tuple(kolom for _, _, _, kolom_metrik in _PEMBUAT_METRIK
                   for kolom in kolom_metrik)

PILIHAN_FILTER = ("Semua", "KRITIS", "WASPADA")

# Contoh isian yang dipakai tombol "Isi contoh" pada halaman input.
DATA_CONTOH_FORM = {
    "saldo_kas": "5000000",
    "pengeluaran_bulanan": "2000000",
    "target_milestone": "10",
    "capaian_milestone": "8",
    "jumlah_pengguna": "90",
    "target_pengguna": "100",
}


def buat_metrik_dari_form(data):
    """Ubah data form menjadi daftar Metrik.

    data: objek mirip dict (dict biasa atau ImmutableMultiDict milik Flask).
    Mengembalikan (daftar_metrik, galat). galat adalah dict
    {nama_kolom: pesan}; kosong bila seluruh data valid. Semua kolom selalu
    diperiksa, jadi pengguna melihat seluruh kesalahan sekaligus.
    """
    daftar_metrik = []
    galat = {}
    for _, kelas, nilai_awal, kolom_metrik in _PEMBUAT_METRIK:
        metrik = kelas(*nilai_awal)
        rusak = False
        for nama in kolom_metrik:
            try:
                setattr(metrik, nama, data.get(nama, ""))
            except DataTidakValidError as e:
                galat[nama] = str(e)
                rusak = True
        if not rusak:
            daftar_metrik.append(metrik)
    return daftar_metrik, galat


def normalkan_filter(teks):
    """Ubah teks filter dari URL menjadi salah satu PILIHAN_FILTER."""
    kunci = (teks or "").strip().upper()
    for pilihan in PILIHAN_FILTER:
        if pilihan.upper() == kunci:
            return pilihan
    return "Semua"


def format_hasil(hasil):
    """Ubah dict dari TimStartup.ambil_hasil() menjadi data siap tampil.

    Status (enum) diganti teks dan nama kelas CSS supaya template tidak perlu
    mengetahui tipe Status.
    """
    siap = dict(hasil)
    siap["status_teks"] = hasil["status_akhir"].name
    siap["status_kelas"] = siap["status_teks"].lower()
    siap["metrik"] = [
        {
            "nama": m["nama"],
            "skor": m["skor"],
            "status_teks": m["status"].name,
            "status_kelas": m["status"].name.lower(),
        }
        for m in hasil["metrik"]
    ]
    return siap


def rincian_metrik(daftar_metrik):
    """Detail tiap metrik untuk kartu dan grafik di halaman hasil.

    Hanya membaca objek domain; tidak ada perhitungan status atau skor di sini.
    """
    rincian = []
    for m in daftar_metrik:
        status = m.hitung_status()
        item = {
            "nama": m.nama_metrik,
            "skor": m.hitung_skor(),
            "status_teks": status.name,
            "status_kelas": status.name.lower(),
            "rekomendasi": m.buat_rekomendasi(),
        }
        if isinstance(m, MetrikKeuangan):
            item["nilai_utama"] = f"{m.hitung_runway():.1f}".replace(".", ",") + " bulan"
            item["keterangan"] = (f"Runway: {rupiah(m.saldo_kas)} "
                                  f"÷ {rupiah(m.pengeluaran_bulanan)} per bulan")
            item["aturan"] = "SEHAT ≥ 6 bulan · WASPADA 3 – <6 · KRITIS < 3"
        elif isinstance(m, MetrikProduk):
            item["nilai_utama"] = f"{m.hitung_pencapaian():.1f}%"
            item["keterangan"] = (f"Milestone tercapai: {m.capaian_milestone} "
                                  f"dari {m.target_milestone}")
            item["aturan"] = "SEHAT ≥ 50% · WASPADA 25 – <50% · KRITIS < 25%"
        else:
            item["nilai_utama"] = f"{m.hitung_pencapaian():.1f}%"
            item["keterangan"] = (f"Pengguna: {m.jumlah_pengguna} "
                                  f"dari target {m.target_pengguna}")
            item["aturan"] = "SEHAT ≥ 80% · WASPADA 50 – <80% · KRITIS < 50%"
        rincian.append(item)
    return rincian


def hitung_ringkasan(rekap):
    """Jumlah tim per status untuk kartu ringkasan dan grafik mentor."""
    ringkasan = {"total": len(rekap)}
    for status in Status:
        ringkasan[status.name] = sum(
            1 for h in rekap if h["status_akhir"] == status
        )
    return ringkasan


def rupiah(nilai):
    """Format angka menjadi teks rupiah dengan pemisah ribuan titik."""
    return "Rp " + f"{int(round(nilai)):,}".replace(",", ".")
