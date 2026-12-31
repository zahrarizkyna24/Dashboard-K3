"""Kinerja Matlev: UP2K Aceh dikecualikan, mendukung pilihan Akumulasi & Unduh Excel."""
from io import BytesIO
from flask import render_template, request, redirect, url_for, flash, abort, g, send_file
from openpyxl import Workbook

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

MATLEV_EXCLUDED = {"up2k aceh"}
AKUMULASI_VALUE = "__AKUMULASI__"

def hitung_skor(bidang, nilai_dict):
    berbobot = bidang == "Lingkungan"
    section_scores = {}
    sum_avg = 0.0
    total_weighted = 0.0
    valid_sec = 0
    lengkap = True
    for sec_no, _, anak in PLAN[bidang]:
        n = 0.0
        w = 0.0
        sec_kosong = False
        for nomor, _, bobot in anak:
            raw = str(nilai_dict.get(nomor, "")).strip().replace(",", ".")
            if raw == "":
                sec_kosong = True
                continue
            try:
                num = float(raw)
            except ValueError:
                sec_kosong = True
                continue
            if not 0 <= num <= 5:
                sec_kosong = True
                continue
            n += num * bobot
            w += bobot
        if sec_kosong or w == 0:
            section_scores[sec_no] = "-"
            lengkap = False
        else:
            avg = n / w
            section_scores[sec_no] = f"{avg:.2f}"
            total_weighted += n
            sum_avg += avg
            valid_sec += 1
    final_score = f"{(total_weighted if berbobot else sum_avg / valid_sec):.2f}" if (lengkap and valid_sec > 0) else "-"
    return section_scores, final_score

def avg_str(nums):
    if not nums:
        return "-"
    return f"{sum(nums) / len(nums):.2f}"

def pasang(app, db, peran, get_parent_units, parent_dari, is_sub_unit):
    with app.app_context():
        db().execute(
            "CREATE TABLE IF NOT EXISTS matlev_nilai("
            "bidang TEXT, periode TEXT, tahun INTEGER, unit TEXT, nomor TEXT, level REAL, "
            "PRIMARY KEY(bidang, periode, tahun, unit, nomor))"
        )
        db().commit()

    def units_kinerja():
        return [u for u in get_parent_units() if u.lower() not in MATLEV_EXCLUDED]

    @app.route("/matlev", methods=["GET", "POST"])
    @peran()
    def matlev():
        bidang = request.args.get("bidang", "")
        if bidang not in PLAN:
            return render_template("matlev.html", bidang="", title="Kinerja Matlev")

        periode = request.args.get("periode", "")
        if periode not in PERIODE[bidang]:
            periode = PERIODE[bidang][0]

        allowed_units = units_kinerja()
        own_unit = parent_dari(g.user["unit"]) or g.user["unit"] if g.user["role"] == "admin" else None
        is_excluded_admin = bool(own_unit and own_unit.lower() in MATLEV_EXCLUDED)
        unit_opsi = ([AKUMULASI_VALUE] if is_excluded_admin else [own_unit, AKUMULASI_VALUE]) if g.user["role"] == "admin" else (allowed_units + [AKUMULASI_VALUE])

        unit = request.args.get("unit", "")
        if unit not in unit_opsi:
            unit = unit_opsi[0]

        is_akumulasi = unit == AKUMULASI_VALUE
        boleh = (not is_akumulasi) and (
            g.user["role"] == "master" or (g.user["role"] == "admin" and not is_sub_unit(g.user["unit"]) and not is_excluded_admin)
        )
        berbobot = bidang == "Lingkungan"

        if is_akumulasi:
            data_unit = []
            for u in allowed_units:
                vals = {
                    r["nomor"]: f"{r['level']:g}"
                    for r in db().execute(
                        "SELECT nomor, level FROM matlev_nilai WHERE bidang=? AND periode=? AND tahun=0 AND unit=?",
                        (bidang, periode, u),
                    )
                }
                sec_s, fin_s = hitung_skor(bidang, vals)
                total_item = sum(len(a) for _, _, a in PLAN[bidang])
                terisi = len([v for v in vals.values() if v != ""])
                data_unit.append({"unit": u, "nilai": vals, "sec": sec_s, "akhir": fin_s, "terisi": terisi, "total": total_item})
            final_nums = [float(d["akhir"]) for d in data_unit if d["akhir"] != "-"]
            return render_template(
                "matlev.html",
                bidang=bidang, title=f"Akumulasi Kinerja Matlev {bidang}",
                plan=PLAN[bidang], daftar_periode=PERIODE[bidang], periode=periode,
                unit=unit, unit_opsi=unit_opsi, is_akumulasi=True,
                data_unit=data_unit, avg_akhir=avg_str(final_nums),
                unit_lengkap=len(final_nums), berbobot=berbobot,
                AKUMULASI_VALUE=AKUMULASI_VALUE, boleh=False, avg_str=avg_str,
            )

        kunci = (bidang, periode, 0, unit)
        if request.method == "POST":
            if not boleh:
                abort(403)
            if unit.lower() in MATLEV_EXCLUDED:
                abort(400)
            isi = []
            for _, _, anak in PLAN[bidang]:
                for nomor, _, _ in anak:
                    teks = request.form.get("level_" + nomor, "").strip().replace(",", ".")
                    if not teks:
                        continue
                    try:
                        level = float(teks)
                    except ValueError:
                        abort(400)
                    if not 0 <= level <= 5:
                        abort(400)
                    isi.append((*kunci, nomor, level))
            db().execute("DELETE FROM matlev_nilai WHERE bidang=? AND periode=? AND tahun=? AND unit=?", kunci)
            db().executemany("INSERT INTO matlev_nilai VALUES(?,?,?,?,?,?)", isi)
            db().commit()
            flash("Level tersimpan.")
            return redirect(url_for("matlev", bidang=bidang, periode=periode, unit=unit))

        nilai = {
            r["nomor"]: f"{r['level']:g}"
            for r in db().execute(
                "SELECT nomor, level FROM matlev_nilai WHERE bidang=? AND periode=? AND tahun=? AND unit=?", kunci
            )
        }
        sec_scores, final_score = hitung_skor(bidang, nilai)
        total_item = sum(len(a) for _, _, a in PLAN[bidang])
        return render_template(
            "matlev.html",
            bidang=bidang, title=f"Kinerja Matlev {bidang}",
            plan=PLAN[bidang], daftar_periode=PERIODE[bidang], periode=periode,
            unit=unit, unit_opsi=unit_opsi, is_akumulasi=False,
            nilai=nilai, sec_scores=sec_scores, final_score=final_score,
            terisi=len(nilai), total_item=total_item,
            boleh=boleh, berbobot=berbobot, AKUMULASI_VALUE=AKUMULASI_VALUE,
        )

    @app.route("/matlev/ekspor")
    @peran()
    def matlev_ekspor():
        bidang = request.args.get("bidang", "K3")
        if bidang not in PLAN:
            abort(400)
        periode = request.args.get("periode", PERIODE[bidang][0])
        unit = request.args.get("unit", "")
        berbobot = bidang == "Lingkungan"
        wb = Workbook()
        ws = wb.active

        if unit == AKUMULASI_VALUE:
            allowed_units = units_kinerja()
            ws.title = f"Akumulasi {bidang}"
            ws.append(["AKUMULASI KINERJA MATURITY LEVEL PLN"])
            ws.append(["Bidang", bidang])
            ws.append(["Periode", periode])
            ws.append(["Unit Induk", "UID ACEH"])
            ws.append([])
            ws.append((["#", "Action Plan", "Bobot"] if berbobot else ["#", "Action Plan"]) + allowed_units + ["Rata-rata"])

            data_unit = []
            for u in allowed_units:
                vals = {
                    r["nomor"]: f"{r['level']:g}"
                    for r in db().execute(
                        "SELECT nomor, level FROM matlev_nilai WHERE bidang=? AND periode=? AND tahun=0 AND unit=?",
                        (bidang, periode, u),
                    )
                }
                sec_s, fin_s = hitung_skor(bidang, vals)
                data_unit.append((vals, sec_s, fin_s))

            for sec_no, judul, anak in PLAN[bidang]:
                sv = [float(s[sec_no]) if s[sec_no] != "-" else "" for _, s, _ in data_unit]
                sn = [x for x in sv if isinstance(x, float)]
                ws.append(([sec_no, judul, ""] if berbobot else [sec_no, judul]) + sv + [round(sum(sn) / len(sn), 2) if sn else ""])
                for nomor, kegiatan, bobot in anak:
                    rv = [float(v[nomor]) if nomor in v else "" for v, _, _ in data_unit]
                    rn = [x for x in rv if isinstance(x, float)]
                    ws.append(([nomor, kegiatan, bobot] if berbobot else [nomor, kegiatan]) + rv + [round(sum(rn) / len(rn), 2) if rn else ""])

            fv = [float(f) if f != "-" else "" for _, _, f in data_unit]
            fn = [x for x in fv if isinstance(x, float)]
            ws.append([])
            ws.append((["", "Nilai Akhir", ""] if berbobot else ["", "Nilai Akhir"]) + fv + [round(sum(fn) / len(fn), 2) if fn else ""])
            nama_file = f"Kinerja_Matlev_{bidang}_Akumulasi.xlsx"
        else:
            allowed_units = units_kinerja()
            if g.user["role"] == "admin":
                unit = parent_dari(g.user["unit"]) or g.user["unit"]
            if unit not in allowed_units:
                abort(400)
            ws.title = f"Matlev {bidang}"
            vals = {
                r["nomor"]: f"{r['level']:g}"
                for r in db().execute(
                    "SELECT nomor, level FROM matlev_nilai WHERE bidang=? AND periode=? AND tahun=0 AND unit=?",
                    (bidang, periode, unit),
                )
            }
            sec_s, fin_s = hitung_skor(bidang, vals)
            ws.append(["KINERJA MATURITY LEVEL PLN"])
            ws.append(["Bidang", bidang])
            ws.append(["Periode", periode])
            ws.append(["Unit Induk", "UID ACEH"])
            ws.append(["Unit", unit])
            ws.append([])
            ws.append(["#", "Action Plan", "Bobot", "Level"] if berbobot else ["#", "Action Plan", "Level"])
            for sec_no, judul, anak in PLAN[bidang]:
                ws.append([sec_no, judul, "", sec_s[sec_no]] if berbobot else [sec_no, judul, sec_s[sec_no]])
                for nomor, kegiatan, bobot in anak:
                    lv = float(vals[nomor]) if nomor in vals else ""
                    ws.append([nomor, kegiatan, bobot, lv] if berbobot else [nomor, kegiatan, lv])
            ws.append([])
            ws.append(["", "Nilai Akhir", "", fin_s] if berbobot else ["", "Nilai Akhir", fin_s])
            nama_file = f"Kinerja_Matlev_{bidang}_{unit.replace(' ', '_')}.xlsx"

        buf = BytesIO()
        wb.save(buf)
        buf.seek(0)
        return send_file(
            buf,
            as_attachment=True,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            download_name=nama_file,
        )

def jumlah(db, unit_diizinkan_user):
    allowed = [u for u in unit_diizinkan_user(g.user) if u.lower() not in MATLEV_EXCLUDED]
    if not allowed:
        return 0
    placeholders = ",".join("?" * len(allowed))
    sql = f"SELECT DISTINCT bidang, periode, tahun, unit FROM matlev_nilai WHERE unit IN ({placeholders})"
    return len(db().execute(sql, allowed).fetchall())
