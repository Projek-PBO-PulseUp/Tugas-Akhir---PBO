"""
mentor.py
Class Mentor: menyediakan data rekap dan penyaringan tim. Mentor hanya MELIHAT
hasil; tidak ada method untuk mengubah data tim.
"""
from metrik import Status


class Mentor:
    def __init__(self, nama_mentor, daftar_tim=None):
        self._nama_mentor = nama_mentor
        # Sengaja menyimpan referensi (bukan salinan) agar tim yang baru
        # dinilai otomatis muncul di rekap.
        self._daftar_tim = daftar_tim if daftar_tim is not None else []

    @property
    def nama_mentor(self):
        return self._nama_mentor

    @property
    def daftar_tim(self):
        return tuple(self._daftar_tim)

    def ambil_rekap(self):
        """Hasil (dict) semua tim yang SUDAH dinilai."""
        return [tim.ambil_hasil() for tim in self._daftar_tim if tim.sudah_dinilai()]

    def filter_status(self, status=None):
        """Rekap yang disaring menurut status.

        status boleh Status, teks ("KRITIS", "waspada", ...), atau None / "Semua"
        untuk tanpa penyaringan.
        """
        if status is None:
            return self.ambil_rekap()
        if isinstance(status, str):
            nama = status.strip().upper()
            if nama in ("", "SEMUA"):
                return self.ambil_rekap()
            try:
                status = Status[nama]
            except KeyError:
                raise ValueError(f"Status tidak dikenal: {status!r}") from None
        if not isinstance(status, Status):
            raise TypeError("status harus berupa Status, teks, atau None.")
        return [h for h in self.ambil_rekap() if h["status_akhir"] == status]
