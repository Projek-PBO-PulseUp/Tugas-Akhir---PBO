"""
tim_startup.py
Class TimStartup: menyimpan data tim, daftar metrik, dan hasil evaluasi.
"""
from metrik import Metrik, Status


class TimStartup:
    """Satu tim startup beserta metrik dan hasil evaluasinya."""

    def __init__(self, id_tim, nama_tim):
        self._id_tim = self._bersihkan(id_tim, "ID tim")
        self._nama_tim = self._bersihkan(nama_tim, "Nama tim")
        self._daftar_metrik = []
        self._reset_hasil()

    @staticmethod
    def _bersihkan(nilai, nama_kolom):
        teks = str(nilai).strip()
        if not teks:
            raise ValueError(f"{nama_kolom} tidak boleh kosong.")
        return teks

    def _reset_hasil(self):
        self._skor_akhir = None
        self._status_akhir = None
        self._rekomendasi = []

    # ---- properti baca-saja (enkapsulasi) ----
    @property
    def id_tim(self):
        return self._id_tim

    @property
    def nama_tim(self):
        return self._nama_tim

    @property
    def daftar_metrik(self):
        return list(self._daftar_metrik)   # salinan: list asli tidak bisa diubah dari luar

    @property
    def skor_akhir(self):
        return self._skor_akhir

    @property
    def status_akhir(self):
        return self._status_akhir

    @property
    def rekomendasi(self):
        return list(self._rekomendasi)

    # ---- perilaku ----
    def ganti_metrik(self, daftar_metrik):
        """Ganti seluruh daftar metrik (input ulang tidak menumpuk metrik).

        Hasil evaluasi lama dihapus karena sudah tidak sesuai dengan metrik baru.
        """
        daftar = list(daftar_metrik)
        if not daftar:
            raise ValueError("Daftar metrik tidak boleh kosong.")
        for m in daftar:
            if not isinstance(m, Metrik):
                raise TypeError("Semua item harus berupa objek Metrik.")
        self._daftar_metrik = daftar
        self._reset_hasil()

    def simpan_hasil(self, skor, status, rekomendasi):
        """Simpan hasil evaluasi (dipanggil oleh PenilaiStartup)."""
        if not isinstance(status, Status):
            raise TypeError("status harus berupa Status.")
        self._skor_akhir = float(skor)
        self._status_akhir = status
        self._rekomendasi = list(rekomendasi)

    def sudah_dinilai(self):
        return self._status_akhir is not None

    def ambil_hasil(self):
        """Kembalikan hasil evaluasi sebagai dict (siap dipakai GUI)."""
        return {
            "id_tim": self._id_tim,
            "nama_tim": self._nama_tim,
            "skor_akhir": self._skor_akhir,
            "status_akhir": self._status_akhir,
            "rekomendasi": list(self._rekomendasi),
            "metrik": [
                {"nama": m.nama_metrik, "skor": m.skor, "status": m.status}
                for m in self._daftar_metrik
            ],
        }
