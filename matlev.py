"""Kinerja Matlev: action plan tetap, yang diisi hanya level (0-5)."""
from datetime import date
from flask import render_template, request, redirect, url_for, flash, abort, g

# (nomor, judul, [(nomor anak, kegiatan, bobot)])
PLAN = {
 "K3": [
  ('1', 'Leadership & Management Comitment', [
    ('1.1', 'Menyusun RKAP Bidang K3 berdasarkan kajian IBPPR terhadap aktifitas operasional unit', 1),
    ('1.2', 'Menerapan Contractor Safety Management System (CSMS)', 1),
    ('1.3', 'Membangun Sistem Manajemen K3 Terintegrasi', 1),
  ]),
  ('2', 'Audit, Assessment and Inspection', [
    ('2.1', 'Melakukan Inspeksi K3 Manajemen', 1),
    ('2.2', 'Melakukan Audit Internal SMK3', 1),
    ('2.3', 'Melakukan Audit K3 pada Mitra Kerja', 1),
    ('2.4', 'Melakukan Pengukuran Lingkungan Kerja', 1),
    ('2.5', 'Melakukan Pengukuran Lingkungan Kerja Melakukan Pemeriksaan Kesehatan Pegawai', 1),
    ('2.6', 'Melakukan Pengukuran Hygiene Factor Mitra Kerja', 1),
  ]),
  ('3', 'Penerapan Identifikasi Bahaya, Penilaian dan Pengendalian Risiko (IBPPR)', [
    ('3.1', 'Menerapkan Ijin Kerja (WP) pada setiap pekerjaan yang memiliki tingkat risiko sesuai hasil Risk Assessment Pekerjaan', 1),
    ('3.2', 'Menyediakan Sistem Proteksi Kebakaran Instalasi Ketenagalistrikan sesuai IBPPR', 1),
    ('3.3', 'Melaksanakan Simulasi Peralatan Proteksi Kebakaran dan Simulasi Tanggap Darurat', 1),
  ]),
  ('4', 'Safety Training and Education', [
    ('4.1', 'Melaksanakan Pelatihan K3 Manajemen', 1),
    ('4.2', 'Melakukan Edukasi K3 Internal (Pegawai dan Karyawan Mitra Kerja)', 1),
  ]),
  ('5', 'Safety Campaign and Communication', [
    ('5.1', 'Melaksanakan Rapat P2K3', 1),
    ('5.2', 'Melakukan Edukasi dan Upaya Pencegahan Kecelakaan Masyarakat Umum dan dampak aktifitas ketenagalistrikan terhadap masyarakat', 1),
  ]),
  ('6', 'Reporting', [
    ('6.1', 'Melaksanakan pelaporan pada Aplikasi Inspekta', 1),
  ]),
 ],
 "KAM": [
  ('1', 'KEPEMIMPINAN DAN KOMITMEN MANAJEMEN', [
    ('1.1', 'Penyusunan RKAP dan penetapan SKKO bidang Keamanan yang mencakup program kerja di Unit Induk dan Unit Pelaksana.', 1),
    ('1.2', 'Manajemen melakukan inspeksi keamanan', 1),
    ('1.3', 'Melakukan Penerapan Sistem Manajemen Pengamanan berbasis IT', 1),
    ('1.4', 'Pembentukan organisasi pengamanan dan penyusunan Rencana Kegiatan (Rengiat) serta Rencana Pengamanan (Renpam)', 1),
  ]),
  ('2', 'SOSIALISASI, KOORDINASI DAN KERJASAMA DENGAN STAKEHOLDER PENGAMANAN', [
    ('2.1', 'Melakukan Koordinasi dan kerjasama dengan stakeholder pengamanan', 1),
    ('2.2', 'Melakukan Sosialisasi dan Peningkatan pemahaman Sistem Pengamanan', 1),
  ]),
  ('3', 'IMPLEMENTASI SMP, AUDIT DAN TINJAUAN MANAJEMEN SISTEM PENGAMANAN', [
    ('3.1', 'Implementasi Sistem Manajemen Pengamanan.', 1),
    ('3.2', 'Audit Internal Sistem Manajemen Pengamanan (SMP).', 1),
    ('3.3', 'Rapat Tinjauan Manajemen SMP.', 1),
  ]),
  ('4', 'IDENTIFIKASI TINGKAT KERAWANAN KEAMANAN, ANALISA RISIKO DAN KONTIJENSI KEAMANAN', [
    ('4.1', 'Melakukan Tindakan Preemtif, Preventif, Represif Pengamanan dan Pengendalian Profil Risiko', 1),
    ('4.2', 'Penyusunan Analisa Resiko Pengamanan (ARP) dan Objek Target Program (OTP), Rencana Kontijensi Pengamanan (Renkon).', 1),
    ('4.3', 'Pencegahan Tindak Pidana Terorisme.', 1),
  ]),
  ('5', 'KOMPETENSI DAN PELATIHAN', [
    ('5.1', 'Pelatihan, Sertifikasi Gada Utama Pegawai dan Pembinaan Teknis Satpam.', 1),
    ('5.2', 'Pengembangan Kompetensi Pengelola SDM Keamanan', 1),
  ]),
  ('6', 'PERFORMANCE BUJP', [
    ('6.1', 'Audit Badan Usaha Jasa Pengamanan (BUJP).', 1),
    ('6.2', 'Manajemen BUJP melakukan pembinaan dan inspeksi', 1),
    ('6.3', 'Pelatihan dan/atau sertifikasi Satuan Pengamanan.', 1),
  ]),
  ('7', 'PELAPORAN', [
    ('7.1', 'Pelaporan bidang keamanan Unit Induk dan seluruh Unit Pelaksana ke Divisi HSSE dan aplikasi Inspekta.', 1),
    ('7.2', 'Digitalisasi Pengelolaan Keamanan', 1),
  ]),
 ],
 "Lingkungan": [
  ('A', 'Kebijakan Lingkungan dan Sistem Manajemen Lingkungan', [
    ('A1', 'Kebijakan Lingkungan dan Sistem Manajemen Lingkungan', 0.075),
    ('A2', 'Pelaksanaan, Pemantauan, dan Evaluasi Kinerja Lingkungan', 0.075),
  ]),
  ('B', 'Pengembangan Sumber Daya Manusia dan Kesadaran Keberlanjutan', [
    ('B1', 'Pengembangan Kompetensi Lingkungan dan Kepatuhan Regulasi', 0.07),
    ('B2', 'Kesadaran Keberlanjutan dan Efisiensi Energi', 0.05),
  ]),
  ('C', 'Pengelolaan dan Efisiensi Energi', [
    ('C1', 'Pengelolaan Konsumsi dan Efisiensi Energi', 0.06),
    ('C2', 'Audit dan Investasi Teknologi Energi', 0.04),
  ]),
  ('D', 'Pengelolaan dan Penurunan Emisi Gas Rumah Kaca (GRK) dan Emisi Non-GRK', [
    ('D1', 'Identifikasi, Kuantifikasi, dan Pengurangan Emisi GRK', 0.05),
    ('D2', 'Kuantifikasi dan Pengurangan Emisi Non-GRK', 0.03),
  ]),
  ('E', 'Pengelolaan dan Pemanfaatan Limbah B3', [
    ('E1', 'Penyimpanan, Pengangkutan, dan Pengelolaan Limbah B3', 0.075),
    ('E2', 'Strategi Pengurangan, Pemanfaatan, dan Inovasi dalam Pengelolaan Limbah B3', 0.075),
  ]),
  ('F', 'Pengelolaan dan Pemanfaatan Limbah Non-B3', [
    ('F1', 'Pemetaan dan Pengelolaan Limbah FABA', 0.0),
    ('F2', 'Pemetaan dan Pengelolaan Sampah', 0.1),
  ]),
  ('G', 'Pengelolaan dan Pemanfaatan Air Limbah', [
    ('G1', 'Efisiensi Konsumsi Air dan Pengelolaan Limbah Cair', 0.15),
  ]),
  ('H', 'Keanekaragaman Hayati dan Pengelolaan Lingkungan Prioritas', [
    ('H1', 'Pengelolaan Keanekaragaman Hayati dan Ekosistem Prioritas', 0.05),
  ]),
  ('I', 'Kepatuhan dan Dokumentasi Regulasi', [
    ('I1', 'Kepatuhan terhadap Regulasi Lingkungan', 0.05),
  ]),
  ('J', 'Pelaporan dan Komunikasi Kinerja Lingkungan', [
    ('J1', 'Pelaporan dan Komunikasi Kinerja Lingkungan', 0.05),
  ]),
 ],
}
TAHUN_LIST = [2025, 2026, 2027]
PERIODE = {
  "K3": [f"Semester {s} ({t})" for t in TAHUN_LIST for s in (1, 2)],
  "KAM": [f"Triwulan {q} ({t})" for t in TAHUN_LIST for q in (1, 2, 3, 4)],
  "Lingkungan": [f"Semester {s} ({t})" for t in TAHUN_LIST for s in (1, 2)],
}

def pasang(app, db, peran, units):
    with app.app_context():
        db().execute("CREATE TABLE IF NOT EXISTS matlev_nilai(bidang TEXT, periode TEXT, tahun INTEGER,"
                     " unit TEXT, nomor TEXT, level REAL, PRIMARY KEY(bidang, periode, tahun, unit, nomor))")
        db().commit()

    @app.route("/matlev", methods=["GET", "POST"])
    @peran()
    def matlev():
        bidang = request.args.get("bidang", "")
        if bidang not in PLAN:
            return render_template("matlev.html", bidang="", title="Kinerja Matlev")
        periode = request.args.get("periode", "")
        if periode not in PERIODE[bidang]: periode = PERIODE[bidang][0]
        tahun = 0
        unit = request.args.get("unit", "")
        if g.user["role"] == "admin": unit = g.user["unit"]
        elif unit not in units: unit = units[0]
        boleh = g.user["role"] in ("admin", "master")
        kunci = (bidang, periode, tahun, unit)
        if request.method == "POST":
            if not boleh: abort(403)
            isi = []
            for _, _, anak in PLAN[bidang]:
                for nomor, _, _ in anak:
                    teks = request.form.get("level_" + nomor, "").strip().replace(",", ".")
                    if not teks: continue
                    try: level = float(teks)
                    except ValueError: abort(400)
                    if not 0 <= level <= 5: abort(400)
                    isi.append((*kunci, nomor, level))
            db().execute("DELETE FROM matlev_nilai WHERE bidang=? AND periode=? AND tahun=? AND unit=?", kunci)
            db().executemany("INSERT INTO matlev_nilai VALUES(?,?,?,?,?,?)", isi)
            db().commit()
            flash("Level tersimpan.")
            return redirect(url_for("matlev", bidang=bidang, periode=periode, unit=unit))
        nilai = {r["nomor"]: f"{r['level']:g}" for r in db().execute(
            "SELECT nomor, level FROM matlev_nilai WHERE bidang=? AND periode=? AND tahun=? AND unit=?", kunci)}
        return render_template("matlev.html", bidang=bidang, title=f"Kinerja Matlev {bidang}", plan=PLAN[bidang],
                               daftar_periode=PERIODE[bidang], periode=periode, unit=unit,
                               nilai=nilai, boleh=boleh, berbobot=bidang == "Lingkungan")

def jumlah(db):
    """Banyak lembar penilaian yang sudah diisi, untuk Beranda."""
    admin = g.user["role"] == "admin"
    sql = "SELECT DISTINCT bidang, periode, tahun, unit FROM matlev_nilai" + (" WHERE unit=?" if admin else "")
    return len(db().execute(sql, (g.user["unit"],) if admin else ()).fetchall())

