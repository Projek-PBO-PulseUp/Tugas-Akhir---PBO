"""
jalankan_semua_uji.py
Menjalankan seluruh pengujian PulseUP sekaligus: domain, adaptor, dan web.

Menjalankan:  python jalankan_semua_uji.py
"""
import unittest

MODUL = ("uji_class", "uji_adaptor", "uji_web")

if __name__ == "__main__":
    suite = unittest.TestSuite()
    pemuat = unittest.TestLoader()
    for nama in MODUL:
        suite.addTests(pemuat.loadTestsFromName(nama))
    hasil = unittest.TextTestRunner(verbosity=2).run(suite)
    print(f"\nTotal: {hasil.testsRun} uji, "
          f"{len(hasil.failures)} gagal, {len(hasil.errors)} error.")
    raise SystemExit(0 if hasil.wasSuccessful() else 1)
