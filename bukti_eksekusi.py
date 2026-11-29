"""bukti_eksekusi.py: menjalankan alur utama PulseUP tanpa GUI untuk bukti Laporan Milestone 2."""
import data_tim
from metrik import *
from tim_startup import TimStartup
from penilai import PenilaiStartup

def tampil(tim):
    h=tim.ambil_hasil()
    print(f"Tim {h['id_tim']} - {h['nama_tim']}")
    for m in h['metrik']:
        print(f"  {m['nama']:<9} skor {m['skor']:>5.1f}  {m['status'].name}")
    print(f"  Skor akhir : {h['skor_akhir']}")
    print(f"  Status akhir: {h['status_akhir'].name}")
    for r in h['rekomendasi']: print(f"  Rekomendasi: {r}")

print("=== Gambar 3: evaluasi tim T04 ===")
daftar=data_tim.buat_data_contoh()
tim=data_tim.cari_tim(daftar,"t04")
print("ID 't04' ditemukan:", tim.nama_tim, "| sudah dinilai:", tim.sudah_dinilai())
tim.ganti_metrik([MetrikKeuangan(5_000_000,2_000_000),MetrikProduk(10,8),MetrikPengguna(90,100)])
PenilaiStartup().evaluasi(tim)
tampil(tim)
print("--- Rekap mentor (filter KRITIS) ---")
from mentor import Mentor
m=Mentor("Dosen Mentor",daftar)
for h in m.filter_status("KRITIS"): print(f"  {h['id_tim']} {h['nama_tim']:<16} {h['skor_akhir']:>5}  {h['status_akhir'].name}")
print("--- Filter Semua ---")
for h in m.filter_status("Semua"): print(f"  {h['id_tim']} {h['nama_tim']:<16} {h['skor_akhir']:>5}  {h['status_akhir'].name}")

print("\n=== Gambar 4: validasi data tidak valid ===")
kasus=[("Saldo kas 'abc'",lambda:MetrikKeuangan("abc",2_000_000)),
 ("Saldo kas -100",lambda:MetrikKeuangan(-100,2_000_000)),
 ("Pengeluaran bulanan 0",lambda:MetrikKeuangan(5_000_000,0)),
 ("Capaian 12 dari target 10",lambda:MetrikProduk(10,12)),
 ("Jumlah pengguna 2,5",lambda:MetrikPengguna("2,5",100)),
 ("Target pengguna kosong",lambda:MetrikPengguna(60,""))]
for nama,f in kasus:
    try: f(); print(f"{nama}: DITERIMA (tidak seharusnya)")
    except DataTidakValidError as e: print(f"{nama}\n    -> DataTidakValidError: {e}")
print("ID 'T99':", data_tim.cari_tim(daftar,"T99"))
