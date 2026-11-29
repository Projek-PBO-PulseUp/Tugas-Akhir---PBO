"""
uji_web.py
Pengujian rute dan halaman Flask memakai test client (server tidak perlu
dijalankan manual). Setiap uji memakai data contoh yang segar.

Menjalankan:  python -m unittest uji_web -v
"""
import unittest

import data_tim
from app import app

FORM_VALID = {
    "saldo_kas": "5000000",
    "pengeluaran_bulanan": "2000000",
    "target_milestone": "10",
    "capaian_milestone": "8",
    "jumlah_pengguna": "90",
    "target_pengguna": "100",
}


class UjiWebDasar(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.klien = app.test_client()
        # Data di memori dipakai bersama; kembalikan ke kondisi awal tiap uji.
        data_tim.DAFTAR_TIM[:] = data_tim.buat_data_contoh()

    def teks(self, respons):
        return respons.get_data(as_text=True)


class UjiBeranda(UjiWebDasar):
    def test_beranda_menampilkan_dua_peran(self):           # F01
        r = self.klien.get("/")
        self.assertEqual(r.status_code, 200)
        isi = self.teks(r)
        self.assertIn("Tim Startup", isi)
        self.assertIn("Mentor", isi)

    def test_beranda_menautkan_kedua_halaman(self):
        isi = self.teks(self.klien.get("/"))
        self.assertIn('href="/tim"', isi)
        self.assertIn('href="/mentor"', isi)


class UjiIdentifikasiTim(UjiWebDasar):
    def test_halaman_identifikasi_tampil(self):             # F02
        r = self.klien.get("/tim")
        self.assertEqual(r.status_code, 200)
        self.assertIn("ID tim", self.teks(r))

    def test_id_benar_diarahkan_ke_form_input(self):
        r = self.klien.post("/tim", data={"id_tim": "T04"})
        self.assertEqual(r.status_code, 302)
        self.assertIn("/tim/T04/input", r.headers["Location"])

    def test_id_huruf_kecil_tetap_diterima(self):
        r = self.klien.post("/tim", data={"id_tim": " t01 "})
        self.assertEqual(r.status_code, 302)
        self.assertIn("/tim/T01/input", r.headers["Location"])

    def test_id_tidak_terdaftar_menampilkan_pesan(self):
        r = self.klien.post("/tim", data={"id_tim": "T99"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("tidak ditemukan", self.teks(r))

    def test_id_kosong_menampilkan_pesan(self):
        r = self.klien.post("/tim", data={"id_tim": "   "})
        self.assertIn("tidak boleh kosong", self.teks(r))


class UjiInputData(UjiWebDasar):
    def test_form_input_tampil_dengan_enam_kolom(self):     # F03
        isi = self.teks(self.klien.get("/tim/T04/input"))
        for kolom in FORM_VALID:
            self.assertIn(f'name="{kolom}"', isi)

    def test_tombol_isi_contoh_mengisi_form(self):
        isi = self.teks(self.klien.get("/tim/T04/input?contoh=1"))
        self.assertIn('value="5000000"', isi)

    def test_tim_tidak_terdaftar_menghasilkan_404(self):
        r = self.klien.get("/tim/T99/input")
        self.assertEqual(r.status_code, 404)
        self.assertIn("tidak ditemukan", self.teks(r))

    def test_data_valid_diarahkan_ke_halaman_hasil(self):
        r = self.klien.post("/tim/T04/input", data=FORM_VALID)
        self.assertEqual(r.status_code, 302)
        self.assertIn("/tim/T04/hasil", r.headers["Location"])

    def test_data_valid_tersimpan_di_objek_tim(self):
        self.klien.post("/tim/T04/input", data=FORM_VALID)
        tim = data_tim.cari_tim(data_tim.DAFTAR_TIM, "T04")
        self.assertTrue(tim.sudah_dinilai())
        self.assertEqual(tim.skor_akhir, 70.6)

    def test_peringatan_input_ulang_muncul_untuk_tim_yang_sudah_dinilai(self):
        isi = self.teks(self.klien.get("/tim/T01/input"))
        self.assertIn("menggantikan", isi)

    def test_input_ulang_tidak_menumpuk_metrik(self):       # S11
        self.klien.post("/tim/T01/input", data=FORM_VALID)
        tim = data_tim.cari_tim(data_tim.DAFTAR_TIM, "T01")
        self.assertEqual(len(tim.daftar_metrik), 3)


class UjiValidasiLewatHalaman(UjiWebDasar):
    def test_data_salah_tidak_mengubah_data_tim(self):      # F04
        tim = data_tim.cari_tim(data_tim.DAFTAR_TIM, "T04")
        r = self.klien.post("/tim/T04/input", data=dict(FORM_VALID, saldo_kas="abc"))
        self.assertEqual(r.status_code, 200)
        self.assertFalse(tim.sudah_dinilai())

    def test_pesan_kesalahan_menyebut_kolom(self):
        isi = self.teks(self.klien.post("/tim/T04/input",
                                        data=dict(FORM_VALID, saldo_kas="-5")))
        self.assertIn("Saldo kas tidak boleh negatif.", isi)

    def test_pengeluaran_nol_ditolak_di_halaman(self):
        isi = self.teks(self.klien.post("/tim/T04/input",
                                        data=dict(FORM_VALID, pengeluaran_bulanan="0")))
        self.assertIn("harus lebih dari 0", isi)

    def test_capaian_melebihi_target_ditolak_di_halaman(self):
        isi = self.teks(self.klien.post("/tim/T04/input",
                                        data=dict(FORM_VALID, capaian_milestone="12")))
        self.assertIn("melebihi target", isi)

    def test_isian_pengguna_ditampilkan_ulang_setelah_gagal(self):
        isi = self.teks(self.klien.post("/tim/T04/input",
                                        data=dict(FORM_VALID, saldo_kas="abc")))
        self.assertIn('value="2000000"', isi)   # kolom lain tidak ikut hilang

    def test_beberapa_kesalahan_dihitung_di_ringkasan(self):
        isi = self.teks(self.klien.post(
            "/tim/T04/input",
            data=dict(FORM_VALID, saldo_kas="abc", target_pengguna="0")))
        self.assertIn("Terdapat 2 isian", isi)


class UjiHalamanHasil(UjiWebDasar):
    def test_hasil_menampilkan_skor_status_dan_rekomendasi(self):   # F05, F06
        isi = self.teks(self.klien.get("/tim/T01/hasil"))
        self.assertIn("70.6", isi)
        self.assertIn("KRITIS", isi)
        self.assertIn("Segera kurangi pengeluaran", isi)

    def test_hasil_menampilkan_ketiga_metrik(self):
        isi = self.teks(self.klien.get("/tim/T01/hasil"))
        for nama in ("Keuangan", "Produk", "Pengguna"):
            self.assertIn(nama, isi)

    def test_hasil_memuat_grafik(self):
        isi = self.teks(self.klien.get("/tim/T01/hasil"))
        self.assertIn("<svg", isi)
        self.assertIn("2,5 bulan", isi)

    def test_tim_belum_dinilai_diarahkan_ke_input(self):
        r = self.klien.get("/tim/T04/hasil")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/tim/T04/input", r.headers["Location"])

    def test_alur_penuh_input_lalu_hasil(self):
        self.klien.post("/tim/T04/input", data=FORM_VALID)
        isi = self.teks(self.klien.get("/tim/T04/hasil"))
        self.assertIn("Warung Digital", isi)
        self.assertIn("70.6", isi)


class UjiRekapMentor(UjiWebDasar):
    def test_rekap_menampilkan_tim_yang_sudah_dinilai(self):        # F07
        isi = self.teks(self.klien.get("/mentor"))
        for id_tim in ("T01", "T02", "T03"):
            self.assertIn(id_tim, isi)

    def test_tim_belum_dinilai_tidak_muncul_di_tabel(self):
        isi = self.teks(self.klien.get("/mentor"))
        self.assertNotIn("Warung Digital", isi)
        self.assertIn("1 tim belum dinilai", isi)

    def test_filter_kritis_hanya_menampilkan_tim_kritis(self):      # F08
        isi = self.teks(self.klien.get("/mentor?status=KRITIS"))
        self.assertIn("AgriLink Jambi", isi)
        self.assertNotIn("EduPulse", isi)

    def test_filter_waspada(self):
        isi = self.teks(self.klien.get("/mentor?status=WASPADA"))
        self.assertIn("KampusKu Market", isi)
        self.assertNotIn("AgriLink Jambi", isi)

    def test_filter_tidak_dikenal_dianggap_semua(self):
        isi = self.teks(self.klien.get("/mentor?status=xyz"))
        self.assertIn("EduPulse", isi)

    def test_filter_tanpa_hasil_menampilkan_pesan(self):            # S15
        for tim in data_tim.DAFTAR_TIM:
            if tim.sudah_dinilai() and tim.status_akhir.name == "KRITIS":
                tim.ganti_metrik(tim.daftar_metrik)      # hapus hasil tim KRITIS
        isi = self.teks(self.klien.get("/mentor?status=KRITIS"))
        self.assertIn("Tidak ada tim dengan status KRITIS", isi)

    def test_rekap_kosong_menampilkan_pesan(self):                  # F10, S12
        for tim in data_tim.DAFTAR_TIM:
            if tim.daftar_metrik:
                tim.ganti_metrik(tim.daftar_metrik)      # hasil lama terhapus
        isi = self.teks(self.klien.get("/mentor"))
        self.assertIn("Belum ada tim yang dinilai", isi)

    def test_ringkasan_jumlah_per_status(self):
        isi = self.teks(self.klien.get("/mentor"))
        self.assertIn("Sebaran Status", isi)
        self.assertIn("Tim dinilai", isi)

    def test_atur_ulang_mengembalikan_data_contoh(self):
        self.klien.post("/tim/T04/input", data=FORM_VALID)
        r = self.klien.post("/mentor/atur-ulang")
        self.assertEqual(r.status_code, 302)
        tim = data_tim.cari_tim(data_tim.DAFTAR_TIM, "T04")
        self.assertFalse(tim.sudah_dinilai())

    def test_mentor_tidak_menyediakan_jalur_pengubah_data(self):
        """Mentor hanya melihat: tidak ada tautan ke form input di halamannya."""
        isi = self.teks(self.klien.get("/mentor"))
        self.assertNotIn("/input", isi)


class UjiHalamanGalat(UjiWebDasar):
    def test_alamat_tidak_dikenal_menghasilkan_404(self):
        r = self.klien.get("/halaman-yang-tidak-ada")
        self.assertEqual(r.status_code, 404)

    def test_halaman_404_menyediakan_jalan_kembali(self):
        isi = self.teks(self.klien.get("/tim/T99/hasil"))
        self.assertIn("Kembali ke halaman awal", isi)


if __name__ == "__main__":
    unittest.main(verbosity=2)
