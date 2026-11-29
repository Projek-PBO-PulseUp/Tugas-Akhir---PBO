"""
penilai.py
Class PenilaiStartup: menyimpulkan penilaian dari kumpulan Metrik milik sebuah tim.

PenilaiStartup hanya mengenal class induk Metrik, jadi metrik baru dapat
ditambahkan tanpa mengubah file ini (Open/Closed Principle).
"""
from metrik import Status


class PenilaiStartup:
    """Evaluator: menghitung skor akhir, status terburuk, dan rekomendasi."""

    def evaluasi(self, tim):
        """Nilai sebuah TimStartup lalu simpan hasilnya ke tim tersebut."""
        daftar = tim.daftar_metrik
        if not daftar:
            raise ValueError("Tim belum memiliki metrik untuk dinilai.")
        skor = self.hitung_skor_akhir(daftar)
        status = self.tentukan_status(daftar)
        rekomendasi = self.buat_rekomendasi(daftar)
        tim.simpan_hasil(skor, status, rekomendasi)

    def hitung_skor_akhir(self, daftar_metrik):
        """Rata-rata skor semua metrik (dibulatkan 1 desimal)."""
        total = sum(m.hitung_skor() for m in daftar_metrik)
        return round(total / len(daftar_metrik), 1)

    def tentukan_status(self, daftar_metrik):
        """Status terburuk di antara semua metrik (KRITIS > WASPADA > SEHAT)."""
        return max(m.hitung_status() for m in daftar_metrik)

    def buat_rekomendasi(self, daftar_metrik):
        """Himpun rekomendasi dari metrik yang tidak SEHAT, yang terburuk dulu."""
        bermasalah = []
        for m in daftar_metrik:
            status = m.hitung_status()
            if status != Status.SEHAT:
                bermasalah.append((status, f"{m.nama_metrik}: {m.buat_rekomendasi()}"))
        if not bermasalah:
            return ["Semua metrik berstatus SEHAT; pertahankan kinerja saat ini."]
        bermasalah.sort(key=lambda item: item[0], reverse=True)  # stabil: urutan awal terjaga
        return [teks for _, teks in bermasalah]
