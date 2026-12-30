import os, sqlite3, secrets, uuid, io, csv, zipfile
from datetime import date, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort, send_from_directory, send_file, g
from werkzeug.security import generate_password_hash, check_password_hash
import drive, matlev

BASE = os.path.dirname(os.path.abspath(__file__))
DB, UPLOAD = os.path.join(BASE, "database.db"), os.path.join(BASE, "uploads")
EXT = {"pdf", "jpg", "jpeg", "png", "doc", "docx", "xls", "xlsx"}
MATLEV = ["K3", "KAM", "Lingkungan"]
# akun awal: hanya dibuat kalau peran itu belum punya akun
AKUN_AWAL = [("master", "MasterK3#2026", "master", None), ("verifikator", "CekK3#2026", "verifikator", None),
             ("admin", "AdminK3#2026", "admin", "UID Aceh")]

UNIT = ["UID Aceh", "UP3 Banda Aceh", "UP3 Sigli", "UP3 Lhokseumawe", "UP3 Langsa",
        "UP3 Meulaboh", "UP3 Subulussalam", "UP2D Aceh", "UP2K Aceh"]
BIDANG = ["K3", "Keamanan", "Lingkungan"]
KRITERIA = {
  "HSSE Control Center": ["Ruangan Control Center minimal 3 x 3 meter", 'TV Wall ≥ 65"', "Laptop / PC",
    "Radio HT / POC", "Data Center / Cloud / Lainnya", "Operator HCC minimal per shift"],
  "Infrastruktur": ['TV Wall Mirroring UP3 / Control Center UP3 ≥ 65"', "1 CCTV tiap ULP",
    "4 CCTV HARSUS & YANDAL tiap ULP", "5 CCTV HARSUS, YANDAL & KHS tiap ULP",
    "Operator CC UP3 minimal per shift jika ada control center"],
  "Perangkat Pendukung CCTV": ["Kamera CCTV min Full HD 1080p, IP66, Outdoor, IR, 4G / Wi-Fi / LAN",
    "Power Supply min 24 jam & Solar Panel (lokasi tanpa listrik PLN)",
    "Koneksi jaringan redundansi (min 2 ISP, Firewall)"],
  "Operasional & Pelaporan": ["Logsheet harian pengawasan CCTV", "Input temuan UA/UC ke INSPEKTA",
    "Pelaksanaan Stop Work Authority (SWA) atas temuan bahaya",
    "Evaluasi & pelaporan berkala kesiapan HSSE Control Center"],
}
JENIS_SERKOM = {
  "K3": ["P3K", "Damkar D", "Ahli K3 Umum", "Auditor SMK3", "BNSP Operator K3", "AK3 Listrik"],
  "Keamanan": ["Auditor SMP", "Gada Utama"],
  "Lingkungan": ["PPPU", "PPPA", "POPAL", "POPU", "PLB3", "PLNB3", "POIPPU", "Auditor Energi"],
}
# (kolom, label, tipe, pilihan)
MODUL = {
 "serkom": ("Sertifikat Kompetensi", [
   ("unit","Unit","select",UNIT), ("bidang","Bidang","select",BIDANG),
   ("nama","Nama","text",None), ("nip","NIP","text",None), ("jenis","Jenis Serkom","group",JENIS_SERKOM),
   ("no_sertifikat","Nomor Sertifikat","text",None), ("no_registrasi","Nomor Registrasi","text",None),
   ("tgl_terbit","Tanggal Terbit","date",None), ("tgl_berakhir","Tanggal Berakhir","date",None)]),
 "riksa": ("Riksa Uji", [
   ("unit","Unit","select",UNIT), ("tahun","Tahun Riksa","number",None),
   ("jenis","Jenis Peralatan","select",["Instalasi Penyalur Petir","Instalasi Listrik","Instalasi Hydrant",
     "Instalasi Fire Alarm Protection","Pemeriksaan dan Pengujian Mobil Crane","Pemeriksaan dan Pengujian Forklift",
     "Pemeriksaan dan Pengujian Genset/Motor Diesel","Lainnya"]),
   ("tgl_terbit","Tanggal Terbit","date",None), ("tgl_berakhir","Tanggal Berakhir","date",None),
   ("keterangan","Keterangan","select",["Memenuhi","Tidak Memenuhi"]), ("no_laporan","No Laporan","text",None)]),
 "matlev": ("Kinerja Matlev", [
   ("bidang","Bidang","select",["K3","KAM","Lingkungan"]),
   ("periode","Periode","select",[
     "Semester 1 (2025)", "Semester 2 (2025)",
     "Semester 1 (2026)", "Semester 2 (2026)",
     "Semester 1 (2027)", "Semester 2 (2027)",
     "Triwulan 1 (2025)", "Triwulan 2 (2025)", "Triwulan 3 (2025)", "Triwulan 4 (2025)",
     "Triwulan 1 (2026)", "Triwulan 2 (2026)", "Triwulan 3 (2026)", "Triwulan 4 (2026)",
     "Triwulan 1 (2027)", "Triwulan 2 (2027)", "Triwulan 3 (2027)", "Triwulan 4 (2027)"
   ]),
   ("tahun","Tahun","number",None), ("unit","Unit","select",UNIT),
   ("nomor","Nomor Action Plan (mis. 1.1)","text",None), ("action_plan","Action Plan","text",None),
   ("level","Level","select",["1","2","3","4","5"])]),
 "hsse": ("HSSE Control Center", [
   ("unit","Unit","select",UNIT), ("kriteria","Kriteria","group",KRITERIA),
   ("jumlah","Jumlah","number",None), ("satuan","Satuan","select",["LOT","BH","SET","%","DOKUMEN","ORANG"]),
   ("kategori","Kategori Level","select",["Sesuai Standar","Belum Sesuai"])]),
}

app = Flask(__name__)
key_file = os.path.join(BASE, "secret.key")
if not os.path.exists(key_file):
    open(key_file, "w").write(secrets.token_hex(32))
app.secret_key = open(key_file).read()
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB, timeout=30)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close(_):
    if "db" in g: g.db.close()

def kolom_baru(con, tabel, *kolom):
    ada = [c[1] for c in con.execute(f"PRAGMA table_info({tabel})")]
    for nama in kolom:
        if nama.split()[0] not in ada:
            con.execute(f"ALTER TABLE {tabel} ADD COLUMN {nama}")

def init_db():
    os.makedirs(UPLOAD, exist_ok=True)
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, password TEXT, role TEXT)")
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("CREATE TABLE IF NOT EXISTS setelan(kunci TEXT PRIMARY KEY, nilai TEXT)")
    kolom_baru(con, "users", "unit TEXT")
    con.execute("DELETE FROM users WHERE role='viewer'")
    con.execute("UPDATE users SET unit='UID Aceh' WHERE role='admin' AND unit IS NULL")
    for u, p, r, unit in AKUN_AWAL:
        if not con.execute("SELECT 1 FROM users WHERE role=?", (r,)).fetchone():
            con.execute("INSERT OR IGNORE INTO users VALUES(?,?,?,?)", (u, generate_password_hash(p), r, unit))
    for name, (_, fields) in MODUL.items():
        cols = ",".join(f"{f[0]} TEXT" for f in fields)
        con.execute(f"CREATE TABLE IF NOT EXISTS {name}(id INTEGER PRIMARY KEY, {cols}, file TEXT, nama_file TEXT, dibuat TEXT DEFAULT CURRENT_TIMESTAMP)")
        kolom_baru(con, name, "status TEXT DEFAULT 'Menunggu'", "alasan TEXT", "pemeriksa TEXT", "drive_id TEXT")
    kolom_baru(con, "riksa", "lokasi TEXT")
    for tabel, kunci in [("serkom", ["nip", "bidang", "jenis"]), ("riksa", ["unit", "jenis", "lokasi"])]:
        isi = ", ".join(f"LOWER(TRIM({k}))" for k in kunci)
        con.execute(f"CREATE INDEX IF NOT EXISTS idx_{tabel} ON {tabel}({isi}, status, tgl_berakhir)")
    con.execute("CREATE TABLE IF NOT EXISTS unit_tambahan(nama TEXT PRIMARY KEY)")
    for (nama,) in con.execute("SELECT nama FROM unit_tambahan ORDER BY nama"):
        if nama not in UNIT: UNIT.append(nama)
    con.commit(); con.close()

def peran(*boleh):
    def pasang(f):
        @wraps(f)
        def wrap(*a, **k):
            if not g.user: return redirect(url_for("login"))
            if boleh and g.user["role"] not in boleh: abort(403)
            return f(*a, **k)
        return wrap
    return pasang

@app.before_request
def awal():
    g.user = db().execute("SELECT * FROM users WHERE username=?", (session.get("user"),)).fetchone()
    if request.method == "POST" and request.form.get("csrf") != session.get("csrf"):
        flash("Halaman sudah kedaluwarsa. Silakan coba sekali lagi.")
        return redirect(url_for("login"))

@app.context_processor
def inject():
    session.setdefault("csrf", secrets.token_hex(16))
    return {"MODUL": MODUL, "UNIT": UNIT, "MATLEV": MATLEV, "user": g.user}

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = db().execute("SELECT * FROM users WHERE username=?", (request.form["username"].strip().lower(),)).fetchone()
        if u and check_password_hash(u["password"], request.form["password"]):
            session.clear()
            session["user"] = u["username"]
            return redirect(url_for("home"))
        flash("Username atau password salah.")
    return render_template("login.html")

@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

def cari(m, q="", unit="", bidang="", masa=""):
    fields = MODUL[m][1]
    where, args = ["1=1"], []
    if g.user["role"] == "admin":
        unit = g.user["unit"]
        where.append("unit=?"); args.append(unit)
    elif unit:
        where.append("unit=?"); args.append(unit)
    if bidang and m == "matlev":
        where.append("bidang=?"); args.append(bidang)
    if q:
        where.append("(" + " OR ".join(f"{f[0]} LIKE ?" for f in fields) + " OR nama_file LIKE ? OR status LIKE ?)")
        args += [f"%{q}%"] * (len(fields) + 2)
    rows = db().execute(f"SELECT * FROM {m} WHERE {' AND '.join(where)} ORDER BY id DESC", args).fetchall()
    if masa and any(f[0] == "tgl_berakhir" for f in fields):
        lama = sudah_diperbarui(m)
        today = date.today().isoformat()
        soon = (date.today() + timedelta(days=90)).isoformat()
        if masa == "segera":
            rows = [r for r in rows if r["id"] not in lama and today <= r["tgl_berakhir"] <= soon]
        elif masa == "kedaluwarsa":
            rows = [r for r in rows if r["id"] not in lama and r["tgl_berakhir"] < today]
        elif masa == "diperbarui":
            rows = [r for r in rows if r["id"] in lama]
    return rows

def ambil(m, i):
    if m not in MODUL: abort(404)
    r = db().execute(f"SELECT * FROM {m} WHERE id=?", (i,)).fetchone() or abort(404)
    if g.user["role"] == "admin" and r["unit"] != g.user["unit"]: abort(403)
    return r

def sudah_diperbarui(m):
    """Hanya data pengganti yang sudah DITERIMA yang mematikan peringatan data lama."""
    kunci = {"serkom": ["nip", "bidang", "jenis"], "riksa": ["unit", "jenis", "lokasi"]}.get(m)
    if not kunci: return set()
    sama = " AND ".join(f"LOWER(TRIM(b.{k}))=LOWER(TRIM(a.{k}))" for k in kunci)
    sql = f"SELECT a.id FROM {m} a WHERE EXISTS (SELECT 1 FROM {m} b WHERE {sama} AND b.status='Diterima' AND b.tgl_berakhir > a.tgl_berakhir)"
    return {r["id"] for r in db().execute(sql)}

def baca_isian(m, wajib_file):
    fields = MODUL[m][1]
    v = {f[0]: request.form.get(f[0], "").strip() for f in fields}
    if g.user["role"] == "admin": v["unit"] = g.user["unit"]
    up = request.files.get("dokumen")
    ada = bool(up and up.filename)
    ext = up.filename.rsplit(".", 1)[-1].lower() if ada else ""
    salah = None
    if not all(v.values()) or (wajib_file and not ada) or (ada and ext not in EXT):
        salah = "Lengkapi semua isian dan pilih dokumen PDF, gambar, Word, atau Excel."
    elif v.get("tgl_berakhir") and v["tgl_berakhir"] < v["tgl_terbit"]:
        salah = "Tanggal berakhir tidak boleh sebelum tanggal terbit."
    elif m == "matlev" and (v["bidang"] == "KAM") != v["periode"].startswith("Triwulan"):
        salah = "KAM memakai triwulan; K3 dan Lingkungan memakai semester."
    if not salah and m == "serkom" and v["jenis"] not in JENIS_SERKOM.get(v["bidang"], []):
        salah = "Jenis Serkom tidak sesuai dengan bidang."
    if salah:
        flash(salah)
        return None
    if ada:
        v["file"], v["nama_file"] = f"{uuid.uuid4().hex}.{ext}", up.filename
        up.save(os.path.join(UPLOAD, v["file"]))
    return v

@app.route("/")
@peran()
def home():
    return render_template("home.html", total={m: matlev.jumlah(db) if m == "matlev" else len(cari(m)) for m in MODUL})

@app.route("/<m>", methods=["GET", "POST"])
@peran()
def modul(m):
    if m not in MODUL: abort(404)
    title, fields = MODUL[m]
    bidang = request.args.get("bidang", "")
    if bidang not in MATLEV or m != "matlev": bidang = ""
    if request.method == "POST":
        if g.user["role"] not in ("admin", "master"): abort(403)
        v = baca_isian(m, True)
        if v:
            db().execute(f"INSERT INTO {m}({','.join(v)}) VALUES({','.join('?' * len(v))})", list(v.values()))
            db().commit()
            flash("Dokumen tersimpan, menunggu pemeriksaan.")
            drive.sinkron_latar()
            return redirect(url_for("modul", m=m, bidang=bidang or None))
    q, unit = request.args.get("q", "").strip(), request.args.get("unit", "")
    masa = request.args.get("masa", "")
    return render_template("modul.html", masa=masa, m=m, title=f"{title} {bidang}".strip(), fields=fields, bidang=bidang,
                           rows=cari(m, q, unit, bidang, masa), q=q, unit=unit, lama=sudah_diperbarui(m),
                           today=date.today().isoformat(), soon=(date.today() + timedelta(days=90)).isoformat())

@app.post("/periksa/<m>/<int:i>")
@peran("verifikator", "master")
def periksa(m, i):
    r = ambil(m, i)
    if r["status"] == "Diterima":
        flash("Dokumen yang sudah diterima tidak dapat diubah statusnya.")
        return redirect(request.referrer or url_for("modul", m=m))
    status, alasan = request.form.get("status"), request.form.get("alasan", "").strip()
    if status not in ("Diterima", "Ditolak") or (status == "Ditolak" and not alasan):
        flash("Untuk menolak, alasan wajib diisi.")
    else:
        db().execute(f"UPDATE {m} SET status=?, alasan=?, pemeriksa=? WHERE id=?",
                     (status, alasan if status == "Ditolak" else "", g.user["username"], i))
        db().commit()
        flash(f"Dokumen {status.lower()}.")
    return redirect(request.referrer or url_for("modul", m=m))

@app.route("/ubah/<m>/<int:i>", methods=["GET", "POST"])
@peran("master", "admin")
def ubah(m, i):
    r = ambil(m, i)
    is_admin = g.user["role"] == "admin"
    if is_admin and r["status"] != "Ditolak":
        abort(403)
    if request.method == "POST":
        if "hapus" in request.form:
            if is_admin: abort(403)
            db().execute(f"DELETE FROM {m} WHERE id=?", (i,))
        else:
            v = baca_isian(m, False)
            if not v: return redirect(request.url)
            if "file" in v: v["drive_id"] = None
            if is_admin:
                v["status"], v["alasan"], v["pemeriksa"] = "Menunggu", "", ""
            db().execute(f"UPDATE {m} SET {','.join(k + '=?' for k in v)} WHERE id=?", list(v.values()) + [i])
        db().commit()
        drive.sinkron_latar()
        if "hapus" in request.form:
            flash("Data dihapus.")
        elif is_admin:
            flash("Perubahan disimpan, menunggu pemeriksaan ulang.")
        else:
            flash("Perubahan disimpan.")
        return redirect(url_for("modul", m=m))
    return render_template("ubah.html", m=m, title=MODUL[m][0], fields=MODUL[m][1], r=r)

@app.route("/pengguna", methods=["GET", "POST"])
@peran("master")
def pengguna():
    if request.method == "POST":
        f = request.form
        nama, sandi = f.get("username", "").strip().lower(), f.get("password", "")
        role, unit = f.get("role"), f.get("unit") or None
        aksi = f.get("aksi")
        if aksi == "unit":
            baru = " ".join(f.get("nama_unit", "").split())
            if not baru or any(c in baru for c in "/\\") or baru.lower() in [u.lower() for u in UNIT]:
                flash("Nama unit kosong, sudah ada, atau memakai garis miring.")
            else:
                db().execute("INSERT INTO unit_tambahan VALUES(?)", (baru,))
                UNIT.append(baru)
                flash(f"{baru} ditambahkan. Sekarang buat akun adminnya.")
        elif aksi == "hapus":
            db().execute("DELETE FROM users WHERE username=? AND role!='master'", (nama,))
        elif sandi and len(sandi) < 8:
            flash("Password minimal 8 karakter.")
        elif aksi == "tambah":
            if not nama or not sandi or role not in ("admin", "verifikator") or (role == "admin" and unit not in UNIT):
                flash("Lengkapi isian. Admin wajib punya unit.")
            elif db().execute("SELECT 1 FROM users WHERE username=?", (nama,)).fetchone():
                flash("Username sudah dipakai.")
            else:
                db().execute("INSERT INTO users VALUES(?,?,?,?)", (nama, generate_password_hash(sandi), role, unit if role == "admin" else None))
                flash("Akun ditambahkan.")
        elif aksi == "simpan":
            if unit in UNIT:
                db().execute("UPDATE users SET unit=? WHERE username=? AND role='admin'", (unit, nama))
            if sandi:
                db().execute("UPDATE users SET password=? WHERE username=?", (generate_password_hash(sandi), nama))
            flash("Akun diperbarui.")
        db().commit()
        return redirect(url_for("pengguna"))
    return render_template("pengguna.html", daftar=db().execute("SELECT * FROM users ORDER BY role, username").fetchall())

@app.route("/dokumen/<m>/<int:i>")
@peran()
def dokumen(m, i):
    r = ambil(m, i)
    lihat = "lihat" in request.args and r["file"].rsplit(".", 1)[-1] in ("pdf", "jpg", "jpeg", "png")
    return send_from_directory(UPLOAD, r["file"], as_attachment=not lihat, download_name=r["nama_file"])

@app.route("/ekspor/<m>")
@peran()
def ekspor(m):
    if m not in MODUL: abort(404)
    fields = MODUL[m][1]
    a = request.args
    rows = cari(m, a.get("q", "").strip(), a.get("unit", ""), a.get("bidang", ""), a.get("masa", ""))
    if not rows:
        flash("Tidak ada data untuk diekspor.")
        return redirect(url_for("modul", m=m))
    aman = lambda t: "'" + t if str(t).startswith(("=", "+", "-", "@")) else t
    teks = io.StringIO()
    w = csv.writer(teks, delimiter=";")
    w.writerow([f[1] for f in fields] + ["Status", "Alasan", "Pemeriksa", "File"])
    hasil = io.BytesIO()
    with zipfile.ZipFile(hasil, "w", zipfile.ZIP_DEFLATED) as z:
        for r in rows:
            nama = f"{r['id']}_" + r["nama_file"].replace("\\", "/").split("/")[-1]
            path = os.path.join(UPLOAD, r["file"])
            if os.path.exists(path): z.write(path, "dokumen/" + nama)
            else: nama = "FILE TIDAK DITEMUKAN"
            w.writerow([aman(r[f[0]]) for f in fields] + [r["status"], aman(r["alasan"]), r["pemeriksa"], nama])
        z.writestr("rekap.csv", teks.getvalue().encode("utf-8-sig"))
    hasil.seek(0)
    return send_file(hasil, as_attachment=True, mimetype="application/zip", download_name=f"{m}_{date.today()}.zip")

init_db()
drive.pasang(app, DB, UPLOAD, MODUL, db, peran)
matlev.pasang(app, db, peran, UNIT)
if __name__ == "__main__":
    app.run(debug=True)
