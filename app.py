"""
app.py
Titik masuk aplikasi web PulseUP (Flask).

Berkas ini hanya mengurus tampilan: menerima input dari form, memanggil class
domain, menangkap kesalahan validasi, dan menampilkan halaman. Tidak ada satu
pun rumus penilaian di sini (SRP: logika penilaian berada di class domain).

Menjalankan:  python app.py   lalu buka http://127.0.0.1:5000
"""
from flask import Flask, abort, redirect, render_template, request, url_for

import data_tim
from adaptor_form import (DATA_CONTOH_FORM, KOLOM_FORM, PILIHAN_FILTER,
                          buat_metrik_dari_form, format_hasil,
                          hitung_ringkasan, normalkan_filter, rincian_metrik)
from data_tim import MENTOR, PENILAI, cari_tim

app = Flask(__name__)


# ---------------------------------------------------------------- pembantu
def ambil_tim_atau_404(id_tim):
    """Cari tim di data memori; 404 bila ID tidak terdaftar."""
    tim = cari_tim(data_tim.DAFTAR_TIM, id_tim)
    if tim is None:
        abort(404, description=f"Tim dengan ID '{id_tim}' tidak ditemukan.")
    return tim


@app.context_processor
def nilai_bersama():
    """Nilai yang dipakai hampir semua template."""
    return {"judul_aplikasi": "PulseUP", "pilihan_filter": PILIHAN_FILTER}


# ---------------------------------------------------------------- F01
@app.route("/")
def beranda():
    """Halaman awal: pemilihan peran Tim Startup atau Mentor."""
    return render_template("beranda.html")


# ---------------------------------------------------------------- F02
@app.route("/tim", methods=["GET", "POST"])
def identifikasi_tim():
    """Identifikasi tim lewat ID tim sebelum mengisi data."""
    galat = None
    id_diisi = ""
    if request.method == "POST":
        id_diisi = request.form.get("id_tim", "").strip()
        if not id_diisi:
            galat = "ID tim tidak boleh kosong."
        else:
            tim = cari_tim(data_tim.DAFTAR_TIM, id_diisi)
            if tim is None:
                galat = (f"ID tim \"{id_diisi}\" tidak ditemukan. "
                         "Periksa kembali atau kembali ke halaman awal.")
            else:
                return redirect(url_for("input_data", id_tim=tim.id_tim))
    return render_template(
        "identifikasi.html", galat=galat, id_diisi=id_diisi,
        daftar_id=[t.id_tim for t in data_tim.DAFTAR_TIM],
    )


# ---------------------------------------------------------------- F03 & F04
@app.route("/tim/<id_tim>/input", methods=["GET", "POST"])
def input_data(id_tim):
    """Form input metrik bulanan. Input ulang menggantikan data sebelumnya."""
    tim = ambil_tim_atau_404(id_tim)
    nilai = {kolom: "" for kolom in KOLOM_FORM}
    galat = {}

    if request.method == "POST":
        nilai = {kolom: request.form.get(kolom, "").strip() for kolom in KOLOM_FORM}
        daftar_metrik, galat = buat_metrik_dari_form(request.form)
        if not galat:
            # Data tim hanya berubah bila seluruh kolom valid.
            tim.ganti_metrik(daftar_metrik)
            PENILAI.evaluasi(tim)
            return redirect(url_for("hasil", id_tim=tim.id_tim))
    elif request.args.get("contoh") == "1":
        nilai = dict(DATA_CONTOH_FORM)

    return render_template(
        "input_data.html", tim=tim, nilai=nilai, galat=galat,
        fokus=next(iter(galat), None), sudah_dinilai=tim.sudah_dinilai(),
    )


# ---------------------------------------------------------------- F05 & F06
@app.route("/tim/<id_tim>/hasil")
def hasil(id_tim):
    """Hasil evaluasi: skor akhir, status keseluruhan, dan rekomendasi."""
    tim = ambil_tim_atau_404(id_tim)
    if not tim.sudah_dinilai():
        return redirect(url_for("input_data", id_tim=tim.id_tim))
    return render_template(
        "hasil.html", tim=tim, hasil=format_hasil(tim.ambil_hasil()),
        rincian=rincian_metrik(tim.daftar_metrik),
    )


# ---------------------------------------------------------------- F07, F08, F10
@app.route("/mentor")
def rekap_mentor():
    """Rekap seluruh tim yang sudah dinilai beserta penyaringan status."""
    filter_aktif = normalkan_filter(request.args.get("status"))
    rekap = MENTOR.ambil_rekap()
    terpilih = MENTOR.filter_status(filter_aktif)
    return render_template(
        "rekap_mentor.html",
        mentor=MENTOR,
        baris=[format_hasil(h) for h in terpilih],
        ringkasan=hitung_ringkasan(rekap),
        jumlah_belum=len(data_tim.DAFTAR_TIM) - len(rekap),
        filter_aktif=filter_aktif,
    )


@app.route("/mentor/atur-ulang", methods=["POST"])
def atur_ulang():
    """Kembalikan data contoh (membantu saat demo dan pengujian manual)."""
    data_tim.DAFTAR_TIM[:] = data_tim.buat_data_contoh()
    return redirect(url_for("rekap_mentor"))


# ---------------------------------------------------------------- galat
@app.errorhandler(404)
def halaman_tidak_ditemukan(e):
    pesan = getattr(e, "description", "Halaman tidak ditemukan.")
    return render_template("galat.html", kode=404, pesan=pesan), 404


if __name__ == "__main__":
    app.run(debug=True)
