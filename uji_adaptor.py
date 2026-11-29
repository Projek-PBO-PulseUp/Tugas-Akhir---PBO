"""
uji_adaptor.py
Pengujian adaptor_form.py (jembatan form ke domain), tanpa menjalankan Flask.

Menjalankan:  python -m unittest uji_adaptor -v
"""
import unittest

from adaptor_form import (DATA_CONTOH_FORM, KOLOM_FORM, PILIHAN_FILTER,
                          buat_metrik_dari_form, format_hasil,
                          hitung_ringkasan, normalkan_filter, rincian_metrik,
                          rupiah)
from data_tim import buat_data_contoh
from metrik import MetrikKeuangan, MetrikPengguna, MetrikProduk, Status

FORM_VALID = {
    "saldo_kas": "5000000",
    "pengeluaran_bulanan": "2000000",
    "target_milestone": "10",
    "capaian_milestone": "8",
    "jumlah_pengguna": "90",
    "target_pengguna": "100",
}


class UjiBuatMetrikDariForm(unittest.TestCase):
    def test_form_valid_menghasilkan_tiga_metrik(self):
        metrik, galat = buat_metrik_dari_form(FORM_VALID)
        self.assertEqual(galat, {})
        self.assertEqual(len(metrik), 3)
        self.assertIsInstance(metrik[0], MetrikKeuangan)
        self.assertIsInstance(metrik[1], MetrikProduk)
        self.assertIsInstance(metrik[2], MetrikPengguna)

    def test_nilai_form_benar_benar_terbaca(self):
        metrik, _ = buat_metrik_dari_form(FORM_VALID)
        keuangan, produk, pengguna = metrik
        self.assertEqual(keuangan.saldo_kas, 5_000_000)
        self.assertEqual(keuangan.pengeluaran_bulanan, 2_000_000)
        self.assertEqual(produk.target_milestone, 10)
        self.assertEqual(produk.capaian_milestone, 8)
        self.assertEqual(pengguna.jumlah_pengguna, 90)
        self.assertEqual(pengguna.target_pengguna, 100)

    def test_data_contoh_form_valid(self):
        _, galat = buat_metrik_dari_form(DATA_CONTOH_FORM)
        self.assertEqual(galat, {})

    def test_galat_menunjuk_kolom_yang_salah(self):
        data = dict(FORM_VALID, saldo_kas="abc")
        metrik, galat = buat_metrik_dari_form(data)
        self.assertIn("saldo_kas", galat)
        self.assertIn("angka", galat["saldo_kas"])
        self.assertEqual(len(metrik), 2)   # metrik keuangan tidak terbentuk

    def test_semua_kesalahan_dilaporkan_sekaligus(self):
        data = dict(FORM_VALID, saldo_kas="-1", target_milestone="0", jumlah_pengguna="abc")
        _, galat = buat_metrik_dari_form(data)
        self.assertEqual(set(galat), {"saldo_kas", "target_milestone", "jumlah_pengguna"})

    def test_kolom_kosong_ditolak(self):
        data = dict(FORM_VALID, pengeluaran_bulanan="")
        _, galat = buat_metrik_dari_form(data)
        self.assertIn("tidak boleh kosong", galat["pengeluaran_bulanan"])

    def test_pengeluaran_nol_ditolak(self):
        data = dict(FORM_VALID, pengeluaran_bulanan="0")
        _, galat = buat_metrik_dari_form(data)
        self.assertIn("lebih dari 0", galat["pengeluaran_bulanan"])

    def test_capaian_melebihi_target_ditolak(self):
        data = dict(FORM_VALID, capaian_milestone="12")
        _, galat = buat_metrik_dari_form(data)
        self.assertEqual(list(galat), ["capaian_milestone"])
        self.assertIn("melebihi target", galat["capaian_milestone"])

    def test_target_salah_tidak_memicu_galat_palsu_pada_capaian(self):
        """Target tidak valid tidak boleh membuat capaian ikut dianggap salah."""
        data = dict(FORM_VALID, target_milestone="abc")
        _, galat = buat_metrik_dari_form(data)
        self.assertEqual(list(galat), ["target_milestone"])

    def test_pecahan_pada_kolom_bilangan_bulat_ditolak(self):
        data = dict(FORM_VALID, target_milestone="10.5")
        _, galat = buat_metrik_dari_form(data)
        self.assertIn("bilangan bulat", galat["target_milestone"])

    def test_koma_desimal_diterima_pada_kolom_rupiah(self):
        data = dict(FORM_VALID, saldo_kas="5000000,5")
        _, galat = buat_metrik_dari_form(data)
        self.assertEqual(galat, {})

    def test_kolom_hilang_dianggap_kosong(self):
        data = {k: v for k, v in FORM_VALID.items() if k != "saldo_kas"}
        _, galat = buat_metrik_dari_form(data)
        self.assertIn("saldo_kas", galat)

    def test_daftar_kolom_form_lengkap(self):
        self.assertEqual(set(KOLOM_FORM), set(FORM_VALID))


class UjiNormalkanFilter(unittest.TestCase):
    def test_pilihan_sah_dikenali_tanpa_peduli_huruf(self):
        self.assertEqual(normalkan_filter("kritis"), "KRITIS")
        self.assertEqual(normalkan_filter("  WaSpAdA "), "WASPADA")
        self.assertEqual(normalkan_filter("Semua"), "Semua")

    def test_nilai_tidak_dikenal_menjadi_semua(self):
        for nilai in (None, "", "sehat sekali", "xyz"):
            self.assertEqual(normalkan_filter(nilai), "Semua")

    def test_pilihan_filter_sesuai_laporan(self):
        self.assertEqual(PILIHAN_FILTER, ("Semua", "KRITIS", "WASPADA"))


class UjiFormatHasil(unittest.TestCase):
    def setUp(self):
        self.tim = buat_data_contoh()[0]      # T01, sudah dinilai

    def test_status_diubah_menjadi_teks_dan_kelas(self):
        siap = format_hasil(self.tim.ambil_hasil())
        self.assertEqual(siap["status_teks"], "KRITIS")
        self.assertEqual(siap["status_kelas"], "kritis")

    def test_setiap_metrik_punya_teks_status(self):
        siap = format_hasil(self.tim.ambil_hasil())
        self.assertEqual(len(siap["metrik"]), 3)
        for m in siap["metrik"]:
            self.assertIn(m["status_teks"], ("SEHAT", "WASPADA", "KRITIS"))
            self.assertEqual(m["status_kelas"], m["status_teks"].lower())

    def test_tidak_mengubah_dict_asli(self):
        asli = self.tim.ambil_hasil()
        format_hasil(asli)
        self.assertIsInstance(asli["status_akhir"], Status)


class UjiRincianMetrik(unittest.TestCase):
    def setUp(self):
        self.tim = buat_data_contoh()[0]
        self.rincian = rincian_metrik(self.tim.daftar_metrik)

    def test_tiga_metrik_dengan_kolom_lengkap(self):
        self.assertEqual(len(self.rincian), 3)
        for item in self.rincian:
            for kunci in ("nama", "skor", "status_teks", "status_kelas",
                          "rekomendasi", "nilai_utama", "keterangan", "aturan"):
                self.assertIn(kunci, item)

    def test_nilai_utama_keuangan_berupa_runway(self):
        self.assertEqual(self.rincian[0]["nilai_utama"], "2,5 bulan")

    def test_skor_sama_dengan_hasil_domain(self):
        skor = [m["skor"] for m in self.rincian]
        self.assertEqual(skor, [41.7, 80.0, 90.0])


class UjiRingkasanDanRupiah(unittest.TestCase):
    def test_hitung_ringkasan_data_contoh(self):
        daftar = buat_data_contoh()
        rekap = [t.ambil_hasil() for t in daftar if t.sudah_dinilai()]
        r = hitung_ringkasan(rekap)
        self.assertEqual(r, {"total": 3, "SEHAT": 1, "WASPADA": 1, "KRITIS": 1})

    def test_ringkasan_kosong(self):
        r = hitung_ringkasan([])
        self.assertEqual(r["total"], 0)
        self.assertEqual(r["KRITIS"], 0)

    def test_rupiah_memakai_titik_ribuan(self):
        self.assertEqual(rupiah(5_000_000), "Rp 5.000.000")
        self.assertEqual(rupiah(0), "Rp 0")


if __name__ == "__main__":
    unittest.main(verbosity=2)
