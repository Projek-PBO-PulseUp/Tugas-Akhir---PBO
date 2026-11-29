"""
data_tim.py
Data tim contoh yang disimpan sementara di memori (tanpa database).
"""
from mentor import Mentor
from metrik import MetrikKeuangan, MetrikPengguna, MetrikProduk
from penilai import PenilaiStartup
from tim_startup import TimStartup


def buat_data_contoh(sudah_dinilai=True):
    """Buat daftar tim contoh. T04 sengaja dibiarkan belum dinilai."""
    tim1 = TimStartup("T01", "AgriLink Jambi")
    tim2 = TimStartup("T02", "KampusKu Market")
    tim3 = TimStartup("T03", "EduPulse")
    tim4 = TimStartup("T04", "Warung Digital")
    daftar = [tim1, tim2, tim3, tim4]

    if sudah_dinilai:
        penilai = PenilaiStartup()
        data = [
            (tim1, (5_000_000, 2_000_000), (10, 8), (90, 100)),    # keuangan KRITIS
            (tim2, (14_000_000, 2_000_000), (10, 4), (90, 100)),   # produk WASPADA
            (tim3, (20_000_000, 2_000_000), (10, 9), (95, 100)),   # semua SEHAT
        ]
        for tim, (kas, keluar), (target_ms, capai_ms), (user, target_user) in data:
            tim.ganti_metrik([
                MetrikKeuangan(kas, keluar),
                MetrikProduk(target_ms, capai_ms),
                MetrikPengguna(user, target_user),
            ])
            penilai.evaluasi(tim)
    return daftar


def cari_tim(daftar_tim, id_tim):
    """Cari tim menurut ID (tidak peka huruf besar/kecil). None bila tidak ada."""
    kunci = str(id_tim).strip().upper()
    for tim in daftar_tim:
        if tim.id_tim.upper() == kunci:
            return tim
    return None


# Objek bersama yang akan dipakai GUI di Milestone 3
DAFTAR_TIM = buat_data_contoh()
PENILAI = PenilaiStartup()
MENTOR = Mentor("Dosen Mentor", DAFTAR_TIM)
