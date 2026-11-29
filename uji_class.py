"""
uji_class.py
Pengujian class domain PulseUP tanpa GUI (Milestone 2).

Jalankan:  python uji_class.py     atau     python -m unittest uji_class -v
"""
import unittest

import data_tim
from mentor import Mentor
from metrik import (DataTidakValidError, Metrik, MetrikKeuangan,
                    MetrikPengguna, MetrikProduk, Status)
from penilai import PenilaiStartup
from tim_startup import TimStartup


def buat_tim(kas, keluar, target_ms, capai_ms, user, target_user, id_tim="T01"):
    """Pembantu: buat TimStartup lengkap dengan tiga metrik."""
    tim = TimStartup(id_tim, f"Tim {id_tim}")
    tim.ganti_metrik([
        MetrikKeuangan(kas, keluar),
        MetrikProduk(target_ms, capai_ms),
        MetrikPengguna(user, target_user),
    ])
    return tim


class UjiStatus(unittest.TestCase):
    def test_urutan_status(self):
        self.assertLess(Status.SEHAT, Status.WASPADA)
        self.assertLess(Status.WASPADA, Status.KRITIS)
        self.assertEqual(max(Status.SEHAT, Status.KRITIS, Status.WASPADA), Status.KRITIS)

    def test_metrik_abstrak_tidak_bisa_dibuat(self):
        with self.assertRaises(TypeError):
            Metrik("x")


class UjiMetrikKeuangan(unittest.TestCase):
    def test_runway_2_5_bulan_kritis(self):            # skenario S2
        m = MetrikKeuangan(5_000_000, 2_000_000)
        self.assertAlmostEqual(m.hitung_runway(), 2.5)
        self.assertEqual(m.hitung_skor(), 41.7)
        self.assertEqual(m.hitung_status(), Status.KRITIS)

    def test_runway_4_5_bulan_waspada(self):           # skenario S3
        m = MetrikKeuangan(9_000_000, 2_000_000)
        self.assertEqual(m.hitung_skor(), 75.0)
        self.assertEqual(m.hitung_status(), Status.WASPADA)

    def test_runway_7_bulan_sehat_skor_dibatasi_100(self):
        m = MetrikKeuangan(14_000_000, 2_000_000)
        self.assertEqual(m.hitung_skor(), 100.0)
        self.assertEqual(m.hitung_status(), Status.SEHAT)

    def test_batas_3_dan_6_bulan(self):
        self.assertEqual(MetrikKeuangan(6_000_000, 2_000_000).hitung_status(), Status.WASPADA)  # tepat 3
        self.assertEqual(MetrikKeuangan(5_999_999, 2_000_000).hitung_status(), Status.KRITIS)   # <3
        self.assertEqual(MetrikKeuangan(12_000_000, 2_000_000).hitung_status(), Status.SEHAT)   # tepat 6
        self.assertEqual(MetrikKeuangan(11_999_999, 2_000_000).hitung_status(), Status.WASPADA) # <6

    def test_saldo_nol_boleh_dan_kritis(self):
        self.assertEqual(MetrikKeuangan(0, 1_000_000).hitung_status(), Status.KRITIS)

    def test_input_tidak_valid_ditolak(self):           # skenario S6, S7
        for kas in ("abc", -1, "", None, float("nan"), True):
            with self.assertRaises(DataTidakValidError, msg=repr(kas)):
                MetrikKeuangan(kas, 1_000_000)
        with self.assertRaises(DataTidakValidError):
            MetrikKeuangan(1_000_000, 0)
        with self.assertRaises(DataTidakValidError):
            MetrikKeuangan(1_000_000, -5)

    def test_teks_dari_form_diterima(self):
        m = MetrikKeuangan("5000000", "2000000")
        self.assertAlmostEqual(m.runway, 2.5)
        self.assertAlmostEqual(MetrikKeuangan("5000000", "2000000,5").pengeluaran_bulanan, 2000000.5)

    def test_setter_memvalidasi_saat_diubah(self):
        m = MetrikKeuangan(1, 1)
        with self.assertRaises(DataTidakValidError):
            m.saldo_kas = -10
        self.assertEqual(m.saldo_kas, 1)               # nilai lama tidak rusak


class UjiMetrikProduk(unittest.TestCase):
    def test_80_persen_sehat(self):                      # skenario S4
        m = MetrikProduk(10, 8)
        self.assertEqual(m.hitung_skor(), 80.0)
        self.assertEqual(m.hitung_status(), Status.SEHAT)

    def test_batas_50_dan_25_persen(self):
        self.assertEqual(MetrikProduk(10, 5).hitung_status(), Status.SEHAT)     # tepat 50
        self.assertEqual(MetrikProduk(100, 49).hitung_status(), Status.WASPADA) # <50
        self.assertEqual(MetrikProduk(4, 1).hitung_status(), Status.WASPADA)    # tepat 25
        self.assertEqual(MetrikProduk(100, 24).hitung_status(), Status.KRITIS)  # <25
        self.assertEqual(MetrikProduk(10, 0).hitung_status(), Status.KRITIS)

    def test_40_persen_waspada(self):
        self.assertEqual(MetrikProduk(10, 4).hitung_status(), Status.WASPADA)

    def test_capaian_melebihi_target_ditolak(self):     # skenario S8
        with self.assertRaises(DataTidakValidError):
            MetrikProduk(10, 12)

    def test_target_nol_atau_pecahan_ditolak(self):
        with self.assertRaises(DataTidakValidError):
            MetrikProduk(0, 0)
        with self.assertRaises(DataTidakValidError):
            MetrikProduk(10, 8.5)

    def test_target_tidak_boleh_di_bawah_capaian(self):
        m = MetrikProduk(10, 8)
        with self.assertRaises(DataTidakValidError):
            m.target_milestone = 5


class UjiMetrikPengguna(unittest.TestCase):
    def test_batas_80_dan_50_persen(self):
        self.assertEqual(MetrikPengguna(90, 100).hitung_status(), Status.SEHAT)
        self.assertEqual(MetrikPengguna(80, 100).hitung_status(), Status.SEHAT)     # tepat 80
        self.assertEqual(MetrikPengguna(60, 100).hitung_status(), Status.WASPADA)   # skenario S5
        self.assertEqual(MetrikPengguna(50, 100).hitung_status(), Status.WASPADA)   # tepat 50
        self.assertEqual(MetrikPengguna(49, 100).hitung_status(), Status.KRITIS)

    def test_pengguna_melebihi_target_skor_dibatasi_100(self):
        m = MetrikPengguna(120, 100)
        self.assertEqual(m.hitung_skor(), 100.0)
        self.assertEqual(m.hitung_status(), Status.SEHAT)

    def test_target_nol_ditolak(self):
        with self.assertRaises(DataTidakValidError):
            MetrikPengguna(10, 0)


class UjiTimStartup(unittest.TestCase):
    def test_ganti_metrik_tidak_menumpuk(self):          # skenario S11
        tim = buat_tim(5_000_000, 2_000_000, 10, 8, 90, 100)
        tim.ganti_metrik([MetrikKeuangan(1, 1), MetrikProduk(1, 1), MetrikPengguna(1, 1)])
        self.assertEqual(len(tim.daftar_metrik), 3)

    def test_ganti_metrik_menghapus_hasil_lama(self):
        tim = buat_tim(5_000_000, 2_000_000, 10, 8, 90, 100)
        PenilaiStartup().evaluasi(tim)
        self.assertTrue(tim.sudah_dinilai())
        tim.ganti_metrik([MetrikKeuangan(1, 1)])
        self.assertFalse(tim.sudah_dinilai())

    def test_ganti_metrik_menolak_isi_salah(self):
        tim = TimStartup("T01", "A")
        with self.assertRaises(ValueError):
            tim.ganti_metrik([])
        with self.assertRaises(TypeError):
            tim.ganti_metrik(["bukan metrik"])

    def test_daftar_metrik_adalah_salinan(self):
        tim = buat_tim(1, 1, 1, 1, 1, 1)
        tim.daftar_metrik.clear()
        self.assertEqual(len(tim.daftar_metrik), 3)

    def test_id_dan_nama_tidak_boleh_kosong(self):
        with self.assertRaises(ValueError):
            TimStartup("  ", "A")
        with self.assertRaises(ValueError):
            TimStartup("T01", "")

    def test_ambil_hasil_berisi_data_lengkap(self):
        tim = buat_tim(5_000_000, 2_000_000, 10, 8, 90, 100)
        PenilaiStartup().evaluasi(tim)
        hasil = tim.ambil_hasil()
        self.assertEqual(hasil["id_tim"], "T01")
        self.assertEqual(hasil["status_akhir"], Status.KRITIS)
        self.assertEqual([m["nama"] for m in hasil["metrik"]], ["Keuangan", "Produk", "Pengguna"])


class UjiPenilaiStartup(unittest.TestCase):
    def test_skenario_kritis(self):                      # skenario S9
        tim = buat_tim(5_000_000, 2_000_000, 10, 8, 90, 100)
        PenilaiStartup().evaluasi(tim)
        self.assertEqual(tim.skor_akhir, 70.6)
        self.assertEqual(tim.status_akhir, Status.KRITIS)   # status terburuk, bukan rata-rata
        self.assertEqual(len(tim.rekomendasi), 1)
        self.assertIn("kurangi pengeluaran", tim.rekomendasi[0])

    def test_skenario_waspada(self):                     # skenario S10
        tim = buat_tim(14_000_000, 2_000_000, 10, 4, 90, 100)
        PenilaiStartup().evaluasi(tim)
        self.assertEqual(tim.skor_akhir, 76.7)
        self.assertEqual(tim.status_akhir, Status.WASPADA)
        self.assertIn("milestone", tim.rekomendasi[0])

    def test_semua_sehat(self):
        tim = buat_tim(20_000_000, 2_000_000, 10, 9, 95, 100)
        PenilaiStartup().evaluasi(tim)
        self.assertEqual(tim.status_akhir, Status.SEHAT)
        self.assertEqual(len(tim.rekomendasi), 1)
        self.assertIn("SEHAT", tim.rekomendasi[0])

    def test_rekomendasi_kritis_didahulukan(self):
        tim = buat_tim(5_000_000, 2_000_000, 10, 4, 60, 100)   # K=KRITIS, P=WASPADA, U=WASPADA
        PenilaiStartup().evaluasi(tim)
        self.assertTrue(tim.rekomendasi[0].startswith("Keuangan"))
        self.assertEqual(len(tim.rekomendasi), 3)

    def test_tim_tanpa_metrik_ditolak(self):
        with self.assertRaises(ValueError):
            PenilaiStartup().evaluasi(TimStartup("T01", "A"))

    def test_input_ulang_menimpa_hasil(self):            # skenario S11
        tim = buat_tim(5_000_000, 2_000_000, 10, 8, 90, 100)
        penilai = PenilaiStartup()
        penilai.evaluasi(tim)
        self.assertEqual(tim.status_akhir, Status.KRITIS)
        tim.ganti_metrik([MetrikKeuangan(20_000_000, 2_000_000),
                          MetrikProduk(10, 9), MetrikPengguna(95, 100)])
        penilai.evaluasi(tim)
        self.assertEqual(tim.status_akhir, Status.SEHAT)
        self.assertEqual(len(tim.daftar_metrik), 3)

    def test_ocp_metrik_baru_tanpa_mengubah_penilai(self):
        class MetrikKekompakan(Metrik):                  # contoh metrik baru
            def __init__(self, skor_kompak):
                super().__init__("Kekompakan")
                self._nilai = skor_kompak
            def hitung_skor(self):
                self._skor = float(self._nilai)
                return self._skor
            def hitung_status(self):
                self._status = Status.KRITIS if self._nilai < 40 else Status.SEHAT
                return self._status
            def buat_rekomendasi(self):
                return "Adakan evaluasi dan pertemuan rutin tim."

        tim = buat_tim(20_000_000, 2_000_000, 10, 9, 95, 100)
        tim.ganti_metrik(tim.daftar_metrik + [MetrikKekompakan(30)])
        PenilaiStartup().evaluasi(tim)
        self.assertEqual(tim.status_akhir, Status.KRITIS)
        self.assertTrue(any("Kekompakan" in r for r in tim.rekomendasi))


class UjiPrinsipSolid(unittest.TestCase):
    """Bukti penerapan LSP, ISP, dan DIP (Pertemuan 11-13)."""

    def test_lsp_semua_subclass_menggantikan_metrik(self):
        # Setiap subclass dipakai lewat tipe induk Metrik dengan kontrak sama.
        daftar = [MetrikKeuangan(20_000_000, 2_000_000),
                  MetrikProduk(10, 9), MetrikPengguna(95, 100)]
        for metrik in daftar:
            self.assertIsInstance(metrik, Metrik)
            skor = metrik.hitung_skor()
            self.assertTrue(0 <= skor <= 100)
            self.assertIsInstance(metrik.hitung_status(), Status)
            self.assertIsInstance(metrik.buat_rekomendasi(), str)

    def test_isp_kontrak_metrik_kecil(self):
        # Interface hanya 3 method; tidak ada method gemuk yang dipaksakan.
        self.assertEqual(set(Metrik.__abstractmethods__),
                         {"hitung_skor", "hitung_status", "buat_rekomendasi"})

    def test_isp_subclass_tidak_punya_method_kosong(self):
        # Tidak ada subclass yang melempar NotImplementedError.
        for metrik in (MetrikKeuangan(1, 1), MetrikProduk(1, 1), MetrikPengguna(1, 1)):
            metrik.hitung_skor()
            metrik.hitung_status()
            metrik.buat_rekomendasi()

    def test_dip_penilai_bergantung_pada_abstraksi(self):
        class MetrikPalsu(Metrik):                       # pengganti untuk uji
            def __init__(self):
                super().__init__("Palsu")
            def hitung_skor(self):
                self._skor = 50.0
                return self._skor
            def hitung_status(self):
                self._status = Status.WASPADA
                return self._status
            def buat_rekomendasi(self):
                return "Rekomendasi palsu."

        tim = TimStartup("T99", "Tim Palsu")
        tim.ganti_metrik([MetrikPalsu()])
        PenilaiStartup().evaluasi(tim)
        self.assertEqual(tim.status_akhir, Status.WASPADA)

    def test_dip_mentor_menerima_daftar_tim_dari_luar(self):
        tim = buat_tim(20_000_000, 2_000_000, 10, 9, 95, 100, "T50")
        PenilaiStartup().evaluasi(tim)
        mentor = Mentor("Dosen", [tim])                  # dependency disuntikkan
        self.assertEqual(len(mentor.ambil_rekap()), 1)


class UjiMentor(unittest.TestCase):
    def setUp(self):
        self.daftar = data_tim.buat_data_contoh()        # T01 KRITIS, T02 WASPADA, T03 SEHAT, T04 belum
        self.mentor = Mentor("Dosen", self.daftar)

    def test_rekap_kosong_bila_belum_ada_yang_dinilai(self):      # skenario S12
        mentor = Mentor("Dosen", data_tim.buat_data_contoh(sudah_dinilai=False))
        self.assertEqual(mentor.ambil_rekap(), [])

    def test_rekap_hanya_tim_yang_sudah_dinilai(self):            # skenario S13
        rekap = self.mentor.ambil_rekap()
        self.assertEqual([h["id_tim"] for h in rekap], ["T01", "T02", "T03"])

    def test_filter_status(self):                                  # skenario S14
        self.assertEqual([h["id_tim"] for h in self.mentor.filter_status(Status.KRITIS)], ["T01"])
        self.assertEqual([h["id_tim"] for h in self.mentor.filter_status("waspada")], ["T02"])
        self.assertEqual(len(self.mentor.filter_status("Semua")), 3)
        self.assertEqual(len(self.mentor.filter_status(None)), 3)

    def test_filter_tanpa_hasil_mengembalikan_list_kosong(self):  # skenario S15
        mentor = Mentor("Dosen", [self.daftar[2]])               # hanya T03 (SEHAT)
        self.assertEqual(mentor.filter_status("KRITIS"), [])

    def test_filter_tidak_dikenal_ditolak(self):
        with self.assertRaises(ValueError):
            self.mentor.filter_status("gawat")
        with self.assertRaises(TypeError):
            self.mentor.filter_status(123)

    def test_tim_yang_baru_dinilai_langsung_muncul(self):
        tim4 = self.daftar[3]
        tim4.ganti_metrik([MetrikKeuangan(1_000_000, 2_000_000),
                           MetrikProduk(10, 1), MetrikPengguna(10, 100)])
        PenilaiStartup().evaluasi(tim4)
        self.assertEqual(len(self.mentor.ambil_rekap()), 4)
        self.assertEqual(len(self.mentor.filter_status("KRITIS")), 2)

    def test_mentor_tidak_punya_method_pengubah_data(self):
        publik = [n for n in dir(Mentor) if not n.startswith("_")]
        self.assertEqual(sorted(publik), ["ambil_rekap", "daftar_tim", "filter_status", "nama_mentor"])


class UjiDataTim(unittest.TestCase):
    def test_cari_tim(self):                                       # skenario S1
        daftar = data_tim.buat_data_contoh()
        self.assertEqual(data_tim.cari_tim(daftar, " t02 ").nama_tim, "KampusKu Market")
        self.assertIsNone(data_tim.cari_tim(daftar, "T99"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
