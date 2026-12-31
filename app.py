import os, sqlite3, secrets, uuid, io, csv, zipfile
from datetime import date, timedelta
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, abort, send_from_directory, send_file, g
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import drive, matlev

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "database.db")
UPLOAD = os.path.join(BASE, "uploads")
EXT = {"pdf", "jpg", "jpeg", "png", "doc", "docx", "xls", "xlsx"}
UNIT_INDUK_DEFAULT = "UID ACEH"
UID_UNIT = "UID Aceh"
MATLEV = ["K3", "KAM", "Lingkungan"]

AKUN_AWAL = [
    ("master", "MasterK3#2026", "master", None),
    ("verifikator", "CekK3#2026", "verifikator", None),
    ("admin", "AdminK3#2026", "admin", UID_UNIT),
]

# Hierarki awal UID ACEH
HIERARKI_AWAL = {
    "UP2D Aceh": [],
    "UP2K Aceh": [],
    "UP3 Banda Aceh": [
        "ULP SABANG", "ULP SYIAH KUALA", "ULP LAMBARO",
        "ULP Merduati", "ULP KEUDEBING", "ULP JANTHO",
    ],
    "UP3 Langsa": [
        "ULP KUALA SIMPANG", "ULP PEURELAK", "ULP IDI",
        "ULP KUTA CANE", "ULP LANGSA", "ULP BLANGKEJEUREN",
    ],
    "UP3 Lhokseumawe": [
        "ULP KRUENG GEUKUH", "ULP MATANG GLP DUA", "ULP LHOKSUKON",
        "PLTD AYANGAN", "ULP PANTON LABU", "ULP TAKENGON",
        "ULP GANDAPURA", "ULP GEUDONG", "ULP JANARATA",
        "ULP BIREUN", "ULP SAMALANGA", "ULP LHOKSEUMAWE",
    ],
    "UP3 Meulaboh": [
        "XPLTD SENEUBOK", "ULP TEUNOM", "ULP JEURAM",
        "ULP MEULABOH", "ULP CALANG", "ULP SINABANG",
    ],
    "UP3 Sigli": [
        "ULP SIGLI", "ULP BEREUNUN", "ULP MEREUDE",
    ],
    "UP3 Subulussalam": [
        "ULP TAPAK TUAN", "ULP BLANGPIDIE", "ULP RIMO",
        "ULP SINGKIL", "ULP SUBULUSSALAM", "ULP LABUHAN HAJI",
        "ULP KOTA FAJAR",
    ],
}

HIERARKI = {k: list(v) for k, v in HIERARKI_AWAL.items()}
UNIT = []

def segarkan_daftar_unit():
    UNIT.clear()
    UNIT.append(UID_UNIT)
    for induk, subs in HIERARKI.items():
        UNIT.append(induk)
        for s in subs:
            UNIT.append(s)

segarkan_daftar_unit()

def parent_dari(nama):
    if not nama or nama.lower() == UID_UNIT.lower():
        return None
    for induk, subs in HIERARKI.items():
        if any(s.lower() == nama.lower() for s in subs):
            return induk
    return None

def is_sub_unit(nama):
    return parent_dari(nama) is not None

def pecah_unit(nama):
    if not nama:
        return (UID_UNIT, "")
    p = parent_dari(nama)
    if p:
        return (p, nama)
    return (nama, "")

def unit_induk_list():
    return [UID_UNIT] + list(HIERARKI.keys())

def unit_diizinkan_user(u):
    if not u or u["role"] != "admin" or not u["unit"]:
        return list(UNIT)
    if u["unit"].lower() == UID_UNIT.lower():
        return list(UNIT)
    if is_sub_unit(u["unit"]):
        return [u["unit"]]
    return [u["unit"]] + list(HIERARKI.get(u["unit"], []))

def boleh_edit_modul(u, m):
    if not u:
        return False
    if u["role"] == "master":
        return True
    if u["role"] == "admin":
        if is_sub_unit(u["unit"]):
            return m == "serkom"
        return True
    return False

BIDANG = ["K3", "Keamanan", "Lingkungan"]
KRITERIA = {
    "HSSE Control Center": [
        "Ruangan Control Center minimal 3 x 3 meter", 'TV Wall ≥ 65"', "Laptop / PC",
        "Radio HT / POC", "Data Center / Cloud / Lainnya", "Operator HCC minimal per shift",
    ],
    "Infrastruktur": [
        'TV Wall Mirroring UP3 / Control Center UP3 ≥ 65"', "1 CCTV tiap ULP",
        "4 CCTV HARSUS & YANDAL tiap ULP", "5 CCTV HARSUS, YANDAL & KHS tiap ULP",
        "Operator CC UP3 minimal per shift jika ada control center",
    ],
    "Perangkat Pendukung CCTV": [
        "Kamera CCTV min Full HD 1080p, IP66, Outdoor, IR, 4G / Wi-Fi / LAN",
        "Power Supply min 24 jam & Solar Panel (lokasi tanpa listrik PLN)",
        "Koneksi jaringan redundansi (min 2 ISP, Firewall)",
    ],
    "Operasional & Pelaporan": [
        "Logsheet harian pengawasan CCTV", "Input temuan UA/UC ke INSPEKTA",
        "Pelaksanaan Stop Work Authority (SWA) atas temuan bahaya",
        "Evaluasi & pelaporan berkala kesiapan HSSE Control Center",
    ],
}
JENIS_SERKOM = {
    "K3": ["P3K", "Damkar D", "Ahli K3 Umum", "Auditor SMK3", "BNSP Operator K3", "AK3 Listrik"],
    "Keamanan": ["Auditor SMP", "Gada Utama"],
    "Lingkungan": ["PPPU", "PPPA", "POPAL", "POPU", "PLB3", "PLNB3", "POIPPU", "Auditor Energi"],
}

# Modul dokumen (tanpa status Terima/Tolak)
MODUL = {
    "serkom": ("Sertifikat Kompetensi", [
        ("unit", "Unit / Sub Unit", "unit_pisah", None),
        ("bidang", "Bidang", "select", BIDANG),
        ("nama", "Nama", "text", None),
        ("nip", "NIP", "text", None),
        ("jenis", "Jenis Serkom", "group", JENIS_SERKOM),
        ("no_sertifikat", "Nomor Sertifikat", "text", None),
        ("no_registrasi", "Nomor Registrasi", "text", None),
        ("tgl_terbit", "Tanggal Terbit", "date", None),
        ("tgl_berakhir", "Tanggal Berakhir", "date", None),
    ]),
    "riksa": ("Riksa Uji", [
        ("unit", "Unit / Sub Unit", "unit_pisah", None),
        ("tahun", "Tahun Riksa", "number", None),
        ("jenis", "Jenis Peralatan", "select", [
            "Instalasi Penyalur Petir", "Instalasi Listrik", "Instalasi Hydrant",
            "Instalasi Fire Alarm Protection", "Pemeriksaan dan Pengujian Mobil Crane",
            "Pemeriksaan dan Pengujian Forklift",
            "Pemeriksaan dan Pengujian Genset/Motor Diesel", "Lainnya",
        ]),
        ("lokasi", "Lokasi", "text", None),
        ("tgl_terbit", "Tanggal Terbit", "date", None),
        ("tgl_berakhir", "Tanggal Berakhir", "date", None),
        ("keterangan", "Keterangan", "select", ["Memenuhi", "Tidak Memenuhi"]),
        ("no_laporan", "No Laporan", "text", None),
    ]),
    "hsse": ("HSSE Control Center", [
        ("unit", "Unit / Sub Unit", "unit_pisah", None),
        ("kriteria", "Kriteria", "group", KRITERIA),
        ("jumlah", "Jumlah", "number", None),
        ("satuan", "Satuan", "select", ["LOT", "BH", "SET", "%", "DOKUMEN", "ORANG"]),
        ("kategori", "Kategori Level", "select", ["Sesuai Standar", "Belum Sesuai"]),
    ]),
}

# Dipakai drive.py agar Pelaporan Matlev ikut tersinkron ke Google Drive
MODUL_DRIVE = {**MODUL, "pelaporan_matlev": ("Pelaporan Matlev", [])}

app = Flask(__name__)
key_file = os.path.join(BASE, "secret.key")
if not os.path.exists(key_file):
    with open(key_file, "w") as f:
        f.write(secrets.token_hex(32))
with open(key_file) as f:
    app.secret_key = f.read()
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB, timeout=30)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close(_):
    if "db" in g:
        g.db.close()

def kolom_baru(con, tabel, *kolom):
    ada = [c[1] for c in con.execute(f"PRAGMA table_info({tabel})")]
    for nama in kolom:
        if nama.split()[0] not in ada:
            con.execute(f"ALTER TABLE {tabel} ADD COLUMN {nama}")

def muat_hierarki(con):
    HIERARKI.clear()
    for k, v in HIERARKI_AWAL.items():
        HIERARKI[k] = list(v)
    for row in con.execute("SELECT nama, parent FROM unit_tambahan ORDER BY rowid"):
        nama = (row["nama"] or "").strip()
        parent = (row["parent"] or "").strip()
        if not nama:
            continue
        if not parent:
            if nama not in HIERARKI and nama.lower() != UID_UNIT.lower():
                HIERARKI[nama] = []
        else:
            HIERARKI.setdefault(parent, [])
            if all(s.lower() != nama.lower() for s in HIERARKI[parent]):
                HIERARKI[parent].append(nama)
    segarkan_daftar_unit()

def init_db():
    os.makedirs(UPLOAD, exist_ok=True)
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, password TEXT, role TEXT, unit TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS setelan(kunci TEXT PRIMARY KEY, nilai TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS unit_tambahan(nama TEXT PRIMARY KEY, parent TEXT)")
    kolom_baru(con, "users", "unit TEXT")
    kolom_baru(con, "unit_tambahan", "parent TEXT")
    con.execute("DELETE FROM users WHERE role='viewer'")
    con.execute("UPDATE users SET unit=? WHERE role='admin' AND unit IS NULL", (UID_UNIT,))
    for u, p, r, unit in AKUN_AWAL:
        if not con.execute("SELECT 1 FROM users WHERE role=?", (r,)).fetchone():
            con.execute("INSERT OR IGNORE INTO users VALUES(?,?,?,?)", (u, generate_password_hash(p), r, unit))

    for name, (_, fields) in MODUL.items():
        cols = ",".join(f"{f[0]} TEXT" for f in fields)
        con.execute(
            f"CREATE TABLE IF NOT EXISTS {name}("
            f"id INTEGER PRIMARY KEY, {cols}, unit_induk TEXT DEFAULT '{UNIT_INDUK_DEFAULT}', "
            f"file TEXT, nama_file TEXT, drive_id TEXT, dibuat TEXT DEFAULT CURRENT_TIMESTAMP)"
        )
        kolom_baru(con, name, f"unit_induk TEXT DEFAULT '{UNIT_INDUK_DEFAULT}'", "drive_id TEXT")

    kolom_baru(con, "riksa", "lokasi TEXT")

    con.execute(f"""
        CREATE TABLE IF NOT EXISTS pelaporan_matlev(
            id INTEGER PRIMARY KEY,
            bidang TEXT NOT NULL,
            periode TEXT NOT NULL,
            unit_induk TEXT DEFAULT '{UNIT_INDUK_DEFAULT}',
            unit TEXT NOT NULL,
            nomor TEXT NOT NULL,
            kegiatan TEXT,
            file TEXT,
            nama_file TEXT,
            status TEXT DEFAULT 'Menunggu',
            alasan TEXT DEFAULT '',
            pemeriksa TEXT DEFAULT '',
            drive_id TEXT,
            dibuat TEXT DEFAULT CURRENT_TIMESTAMP,
            diperbarui TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    muat_hierarki(con)
    con.commit()
    con.close()

def peran(*boleh):
    def pasang(f):
        @wraps(f)
        def wrap(*a, **k):
            if not g.user:
                return redirect(url_for("login"))
            if boleh and g.user["role"] not in boleh:
                abort(403)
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
    return {
        "MODUL": MODUL,
        "UNIT": UNIT,
        "HIERARKI": HIERARKI,
        "UID_UNIT": UID_UNIT,
        "UNIT_INDUK_DEFAULT": UNIT_INDUK_DEFAULT,
        "UNIT_INDUK_LIST": unit_induk_list(),
        "MATLEV": MATLEV,
        "BIDANG_SERKOM": BIDANG,
        "user": g.user,
        "pecah_unit": pecah_unit,
        "parent_dari": parent_dari,
        "is_sub_unit": is_sub_unit,
        "boleh_edit_modul": boleh_edit_modul,
    }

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

def sudah_diperbarui(m):
    """Menandai dokumen lama yang sudah punya pengganti dengan tgl_berakhir lebih baru."""
    kunci = {"serkom": ["nip", "bidang", "jenis"], "riksa": ["unit", "jenis", "lokasi"]}.get(m)
    if not kunci:
        return set()
    sama = " AND ".join(f"LOWER(TRIM(COALESCE(b.{k},'')))=LOWER(TRIM(COALESCE(a.{k},'')))" for k in kunci)
    sql = f"SELECT a.id FROM {m} a WHERE EXISTS (SELECT 1 FROM {m} b WHERE {sama} AND b.tgl_berakhir > a.tgl_berakhir)"
    return {r["id"] for r in db().execute(sql)}

def cari(m, q="", unit_filter="", sub_filter="", bidang_filter="", masa=""):
    fields = MODUL[m][1]
    where, args = ["1=1"], []
    if g.user["role"] == "admin":
        allowed = unit_diizinkan_user(g.user)
        placeholders = ",".join("?" * len(allowed))
        where.append(f"unit IN ({placeholders})")
        args.extend(allowed)
    if sub_filter:
        where.append("LOWER(unit)=LOWER(?)")
        args.append(sub_filter)
    elif unit_filter:
        subs = HIERARKI.get(unit_filter, [])
        targets = [unit_filter] + subs
        placeholders = ",".join("?" * len(targets))
        where.append(f"unit IN ({placeholders})")
        args.extend(targets)
    if bidang_filter and m == "serkom":
        where.append("LOWER(bidang)=LOWER(?)")
        args.append(bidang_filter)
    if q:
        col_names = [f[0] for f in fields] + ["nama_file"]
        where.append("(" + " OR ".join(f"COALESCE({c},'') LIKE ?" for c in col_names) + ")")
        args.extend([f"%{q}%"] * len(col_names))
    rows = db().execute(f"SELECT * FROM {m} WHERE {' AND '.join(where)} ORDER BY id DESC", args).fetchall()
    if masa and any(f[0] == "tgl_berakhir" for f in fields):
        lama = sudah_diperbarui(m)
        today = date.today().isoformat()
        soon = (date.today() + timedelta(days=90)).isoformat()
        if masa == "segera":
            rows = [r for r in rows if r["id"] not in lama and today <= (r["tgl_berakhir"] or "") <= soon]
        elif masa == "kedaluwarsa":
            rows = [r for r in rows if r["id"] not in lama and (r["tgl_berakhir"] or "") < today]
        elif masa == "diperbarui":
            rows = [r for r in rows if r["id"] in lama]
    return rows

def kelompokkan_serkom(rows):
    """Kelompokkan Serkom satu baris per nama agar file lama & pembaruan tetap tersimpan bersama."""
    grup = {}
    urutan = []
    for r in rows:
        kunci = (r["nip"] or "").strip().lower() or (r["nama"] or "").strip().lower()
        if kunci not in grup:
            u_induk, u_sub = pecah_unit(r["unit"])
            grup[kunci] = {
                "kunci": kunci,
                "nama": r["nama"],
                "nip": r["nip"],
                "unit_induk": r["unit_induk"] or UNIT_INDUK_DEFAULT,
                "unit": u_induk,
                "sub_unit": u_sub,
                "items": [],
            }
            urutan.append(grup[kunci])
        grup[kunci]["items"].append(r)
    return urutan

def ambil(m, i):
    if m not in MODUL:
        abort(404)
    r = db().execute(f"SELECT * FROM {m} WHERE id=?", (i,)).fetchone() or abort(404)
    if g.user["role"] == "admin" and r["unit"] not in unit_diizinkan_user(g.user):
        abort(403)
    return r

def baca_isian(m, wajib_file):
    fields = MODUL[m][1]
    v = {}
    for f in fields:
        nama_kol = f[0]
        if nama_kol == "unit":
            unit_pilih = request.form.get("unit", "").strip()
            sub_pilih = request.form.get("sub_unit", "").strip()
            target = sub_pilih or unit_pilih
            if g.user["role"] == "admin":
                allowed = unit_diizinkan_user(g.user)
                if is_sub_unit(g.user["unit"]):
                    target = g.user["unit"]
                elif target not in allowed:
                    target = g.user["unit"]
            v["unit"] = target
        else:
            v[nama_kol] = request.form.get(nama_kol, "").strip()

    v["unit_induk"] = UNIT_INDUK_DEFAULT
    up = request.files.get("dokumen")
    ada = bool(up and up.filename)
    ext = up.filename.rsplit(".", 1)[-1].lower() if ada else ""

    salah = None
    wajib_cek = [k for k in v if k not in ("unit_induk", "no_registrasi")]
    if not all(v[k] for k in wajib_cek) or (wajib_file and not ada) or (ada and ext not in EXT):
        salah = "Lengkapi semua isian dan pilih dokumen PDF, gambar, Word, atau Excel."
    elif v.get("tgl_berakhir") and v["tgl_berakhir"] < v["tgl_terbit"]:
        salah = "Tanggal berakhir tidak boleh sebelum tanggal terbit."
    elif m == "serkom" and v["jenis"] not in JENIS_SERKOM.get(v["bidang"], []):
        salah = "Jenis Serkom tidak sesuai dengan bidang."

    if salah:
        flash(salah)
        return None
    if ada:
        v["file"] = f"{uuid.uuid4().hex}.{ext}"
        v["nama_file"] = secure_filename(up.filename) or f"dokumen.{ext}"
        up.save(os.path.join(UPLOAD, v["file"]))
    return v

@app.route("/")
@peran()
def home():
    allowed = unit_diizinkan_user(g.user)
    placeholders = ",".join("?" * len(allowed))
    pelaporan_total = db().execute(
        f"SELECT COUNT(*) FROM pelaporan_matlev WHERE unit IN ({placeholders})", allowed
    ).fetchone()[0]
    pelaporan_menunggu = db().execute(
        f"SELECT COUNT(*) FROM pelaporan_matlev WHERE status='Menunggu' AND unit IN ({placeholders})", allowed
    ).fetchone()[0]
    total = {
        "serkom": len(cari("serkom")),
        "riksa": len(cari("riksa")),
        "matlev": matlev.jumlah(db, unit_diizinkan_user),
        "hsse": len(cari("hsse")),
        "pelaporan_matlev": pelaporan_total,
    }
    return render_template("home.html", total=total, pelaporan_menunggu=pelaporan_menunggu)

@app.route("/<m>", methods=["GET", "POST"])
@peran()
def modul(m):
    if m not in MODUL:
        abort(404)
    title, fields = MODUL[m]
    if request.method == "POST":
        if not boleh_edit_modul(g.user, m):
            abort(403)
        v = baca_isian(m, True)
        if v:
            db().execute(f"INSERT INTO {m}({','.join(v)}) VALUES({','.join('?' * len(v))})", list(v.values()))
            db().commit()
            flash("Dokumen berhasil disimpan.")
            drive.sinkron_latar()
            return redirect(url_for("modul", m=m))

    q = request.args.get("q", "").strip()
    unit_f = request.args.get("unit", "").strip()
    sub_f = request.args.get("sub_unit", "").strip()
    bidang_f = request.args.get("bidang", "").strip()
    masa = request.args.get("masa", "").strip()

    rows = cari(m, q, unit_f, sub_f, bidang_f, masa)
    grup_serkom = kelompokkan_serkom(rows) if m == "serkom" else []
    sub_opsi = HIERARKI.get(unit_f, []) if unit_f else []
    if g.user["role"] == "admin" and not is_sub_unit(g.user["unit"]):
        unit_f_default = g.user["unit"]
        sub_opsi = HIERARKI.get(unit_f_default, []) if g.user["unit"] != UID_UNIT else []

    return render_template(
        "modul.html",
        m=m, title=title, fields=fields,
        rows=rows, grup_serkom=grup_serkom,
        q=q, unit=unit_f, sub_unit=sub_f, sub_opsi=sub_opsi,
        bidang=bidang_f, masa=masa,
        lama=sudah_diperbarui(m),
        today=date.today().isoformat(),
        soon=(date.today() + timedelta(days=90)).isoformat(),
    )

@app.route("/ubah/<m>/<int:i>", methods=["GET", "POST"])
@peran("master", "admin")
def ubah(m, i):
    if m not in MODUL or not boleh_edit_modul(g.user, m):
        abort(403)
    r = ambil(m, i)
    if request.method == "POST":
        if "hapus" in request.form:
            if g.user["role"] != "master":
                abort(403)
            db().execute(f"DELETE FROM {m} WHERE id=?", (i,))
            db().commit()
            flash("Data dihapus.")
            return redirect(url_for("modul", m=m))
        v = baca_isian(m, False)
        if not v:
            return redirect(request.url)
        if "file" in v:
            v["drive_id"] = None
        db().execute(f"UPDATE {m} SET {','.join(k + '=?' for k in v)} WHERE id=?", list(v.values()) + [i])
        db().commit()
        drive.sinkron_latar()
        flash("Perubahan disimpan.")
        return redirect(url_for("modul", m=m))
    return render_template("ubah.html", m=m, title=MODUL[m][0], fields=MODUL[m][1], r=r)

@app.route("/dokumen/<m>/<int:i>")
@peran()
def dokumen(m, i):
    r = ambil(m, i)
    lihat = "lihat" in request.args and r["file"].rsplit(".", 1)[-1].lower() in ("pdf", "jpg", "jpeg", "png")
    return send_from_directory(UPLOAD, r["file"], as_attachment=not lihat, download_name=r["nama_file"])

@app.route("/ekspor/<m>")
@peran()
def ekspor(m):
    if m not in MODUL:
        abort(404)
    fields = MODUL[m][1]
    a = request.args
    rows = cari(
        m,
        a.get("q", "").strip(),
        a.get("unit", "").strip(),
        a.get("sub_unit", "").strip(),
        a.get("bidang", "").strip(),
        a.get("masa", "").strip(),
    )
    if not rows:
        flash("Tidak ada data untuk diekspor.")
        return redirect(url_for("modul", m=m))
    aman = lambda t: "'" + str(t) if str(t or "").startswith(("=", "+", "-", "@")) else str(t or "")
    teks = io.StringIO()
    w = csv.writer(teks, delimiter=";")
    headers = ["Unit Induk", "Unit", "Sub Unit"] + [f[1] for f in fields if f[0] != "unit"] + ["File"]
    w.writerow(headers)
    hasil = io.BytesIO()
    with zipfile.ZipFile(hasil, "w", zipfile.ZIP_DEFLATED) as z:
        for r in rows:
            u_induk, u_sub = pecah_unit(r["unit"])
            nama = f"{r['id']}_" + os.path.basename(r["nama_file"] or "dokumen")
            p = os.path.join(UPLOAD, r["file"])
            if os.path.exists(p):
                z.write(p, "dokumen/" + nama)
            else:
                nama = "FILE TIDAK DITEMUKAN"
            row_vals = [aman(r["unit_induk"] or UNIT_INDUK_DEFAULT), aman(u_induk), aman(u_sub)]
            row_vals += [aman(r[f[0]]) for f in fields if f[0] != "unit"] + [nama]
            w.writerow(row_vals)
        z.writestr("rekap.csv", teks.getvalue().encode("utf-8-sig"))
    hasil.seek(0)
    return send_file(hasil, as_attachment=True, mimetype="application/zip", download_name=f"{m}_{date.today()}.zip")

# ======================== PELAPORAN MATLEV (WITH VERIFIKASI) ========================
def resolve_pelaporan_unit(requested):
    allowed_parents = unit_induk_list()
    if g.user["role"] == "admin":
        p = parent_dari(g.user["unit"])
        return p or g.user["unit"] or UID_UNIT
    return requested if requested in allowed_parents else allowed_parents[0]

@app.route("/pelaporan-matlev", methods=["GET", "POST"])
@peran()
def pelaporan_matlev():
    bidang = request.args.get("bidang", "")
    if bidang not in matlev.PLAN:
        return render_template("pelaporan_matlev.html", bidang="", title="Pelaporan Matlev")
    periode = request.args.get("periode", "")
    if periode not in matlev.PERIODE[bidang]:
        periode = matlev.PERIODE[bidang][0]
    unit = resolve_pelaporan_unit(request.args.get("unit", ""))
    boleh_upload = g.user["role"] == "master" or (g.user["role"] == "admin" and not is_sub_unit(g.user["unit"]))

    if request.method == "POST":
        if not boleh_upload:
            abort(403)
        nomor = request.form.get("nomor", "").strip()
        kegiatan = ""
        for _, _, anak in matlev.PLAN[bidang]:
            for n, k, _ in anak:
                if n == nomor:
                    kegiatan = k
        if not kegiatan:
            flash("Nomor action plan tidak valid.")
            return redirect(request.url)

        lama_rec = db().execute(
            "SELECT * FROM pelaporan_matlev WHERE bidang=? AND periode=? AND unit=? AND nomor=? ORDER BY id DESC LIMIT 1",
            (bidang, periode, unit, nomor),
        ).fetchone()
        if lama_rec and lama_rec["status"] == "Diterima" and g.user["role"] != "master":
            flash("Laporan yang sudah diterima tidak dapat diubah.")
            return redirect(request.url)

        up = request.files.get("dokumen")
        if not up or not up.filename:
            flash("Pilih file laporan terlebih dahulu.")
            return redirect(request.url)
        ext = up.filename.rsplit(".", 1)[-1].lower()
        if ext not in EXT:
            flash("Format file tidak didukung.")
            return redirect(request.url)
        file_id = f"{uuid.uuid4().hex}.{ext}"
        nama_file = secure_filename(up.filename) or f"laporan.{ext}"
        up.save(os.path.join(UPLOAD, file_id))

        if lama_rec:
            db().execute(
                "UPDATE pelaporan_matlev SET file=?, nama_file=?, status='Menunggu', alasan='', pemeriksa='', drive_id=NULL, diperbarui=CURRENT_TIMESTAMP WHERE id=?",
                (file_id, nama_file, lama_rec["id"]),
            )
            flash("Laporan diperbarui, menunggu verifikasi ulang.")
        else:
            db().execute(
                "INSERT INTO pelaporan_matlev(bidang, periode, unit_induk, unit, nomor, kegiatan, file, nama_file, status) VALUES(?,?,?,?,?,?,?,?, 'Menunggu')",
                (bidang, periode, UNIT_INDUK_DEFAULT, unit, nomor, kegiatan, file_id, nama_file),
            )
            flash("Laporan berhasil diunggah, menunggu verifikasi.")
        db().commit()
        drive.sinkron_latar()
        return redirect(url_for("pelaporan_matlev", bidang=bidang, periode=periode, unit=unit))

    rows = db().execute(
        "SELECT * FROM pelaporan_matlev WHERE bidang=? AND periode=? AND unit=? ORDER BY id DESC",
        (bidang, periode, unit),
    ).fetchall()
    by_nomor = {}
    for r in rows:
        by_nomor.setdefault(r["nomor"], r)

    total_item = sum(len(anak) for _, _, anak in matlev.PLAN[bidang])
    counts = {
        "total": total_item,
        "diunggah": len(by_nomor),
        "diterima": sum(1 for r in by_nomor.values() if r["status"] == "Diterima"),
        "menunggu": sum(1 for r in by_nomor.values() if r["status"] == "Menunggu"),
        "ditolak": sum(1 for r in by_nomor.values() if r["status"] == "Ditolak"),
    }
    return render_template(
        "pelaporan_matlev.html",
        bidang=bidang, title=f"Pelaporan Matlev {bidang}",
        plan=matlev.PLAN[bidang], daftar_periode=matlev.PERIODE[bidang],
        periode=periode, unit=unit, unit_opsi=unit_induk_list(),
        by_nomor=by_nomor, boleh_upload=boleh_upload, counts=counts,
    )

@app.post("/pelaporan-matlev/periksa/<int:i>")
@peran("verifikator", "master")
def pelaporan_periksa(i):
    r = db().execute("SELECT * FROM pelaporan_matlev WHERE id=?", (i,)).fetchone() or abort(404)
    if r["status"] == "Diterima":
        flash("Laporan yang sudah diterima tidak dapat diubah statusnya.")
        return redirect(request.referrer or url_for("pelaporan_matlev"))
    status = request.form.get("status", "")
    alasan = request.form.get("alasan", "").strip()
    if status not in ("Diterima", "Ditolak") or (status == "Ditolak" and not alasan):
        flash("Untuk menolak laporan, alasan wajib diisi.")
    else:
        db().execute(
            "UPDATE pelaporan_matlev SET status=?, alasan=?, pemeriksa=?, diperbarui=CURRENT_TIMESTAMP WHERE id=?",
            (status, alasan if status == "Ditolak" else "", g.user["username"], i),
        )
        db().commit()
        flash(f"Laporan {status.lower()}.")
    return redirect(request.referrer or url_for("pelaporan_matlev"))

@app.route("/pelaporan-matlev/dokumen/<int:i>")
@peran()
def pelaporan_dokumen(i):
    r = db().execute("SELECT * FROM pelaporan_matlev WHERE id=?", (i,)).fetchone() or abort(404)
    if g.user["role"] == "admin":
        own_parent = parent_dari(g.user["unit"]) or g.user["unit"]
        if r["unit"] != own_parent:
            abort(403)
    lihat = "lihat" in request.args and r["file"].rsplit(".", 1)[-1].lower() in ("pdf", "jpg", "jpeg", "png")
    return send_from_directory(UPLOAD, r["file"], as_attachment=not lihat, download_name=r["nama_file"])

@app.route("/pelaporan-matlev/ekspor")
@peran()
def pelaporan_ekspor():
    bidang = request.args.get("bidang", "K3")
    if bidang not in matlev.PLAN:
        abort(400)
    periode = request.args.get("periode", matlev.PERIODE[bidang][0])
    unit = resolve_pelaporan_unit(request.args.get("unit", ""))
    rows = db().execute(
        "SELECT * FROM pelaporan_matlev WHERE bidang=? AND periode=? AND unit=? ORDER BY nomor",
        (bidang, periode, unit),
    ).fetchall()
    aman = lambda t: "'" + str(t) if str(t or "").startswith(("=", "+", "-", "@")) else str(t or "")
    out = io.StringIO()
    w = csv.writer(out, delimiter=";")
    w.writerow(["Unit Induk", "Unit", "Nomor", "Action Plan", "Status", "Alasan", "Pemeriksa", "File"])
    for r in rows:
        w.writerow([aman(UNIT_INDUK_DEFAULT), aman(r["unit"]), r["nomor"], aman(r["kegiatan"]), r["status"], aman(r["alasan"]), r["pemeriksa"], aman(r["nama_file"])])
    buf = io.BytesIO(out.getvalue().encode("utf-8-sig"))
    return send_file(buf, as_attachment=True, mimetype="text/csv", download_name=f"Pelaporan_Matlev_{bidang}_{unit.replace(' ', '_')}.csv")

# ======================== KELOLA PENGGUNA ========================
@app.route("/pengguna", methods=["GET", "POST"])
@peran("master")
def pengguna():
    if request.method == "POST":
        f = request.form
        aksi = f.get("aksi")
        nama = f.get("username", "").strip().lower()
        sandi = f.get("password", "")
        role = f.get("role")
        unit = f.get("unit") or None

        if aksi == "unit_baru":
            baru = " ".join(f.get("nama_unit", "").split())
            if not baru or any(c in baru for c in "/\\") or baru.lower() in [u.lower() for u in unit_induk_list()]:
                flash("Nama unit kosong, sudah ada, atau memakai garis miring.")
            else:
                db().execute("INSERT INTO unit_tambahan(nama, parent) VALUES(?, NULL)", (baru,))
                db().commit()
                muat_hierarki(db())
                flash(f"Unit {baru} berhasil ditambahkan.")
        elif aksi == "sub_baru":
            induk = f.get("parent_unit", "").strip()
            baru = " ".join(f.get("nama_sub", "").split())
            if induk not in HIERARKI or not baru or any(c in baru for c in "/\\") or baru.lower() in [u.lower() for u in UNIT]:
                flash("Pilih unit induk yang valid dan isi nama ULP/sub unit yang belum ada.")
            else:
                db().execute("INSERT INTO unit_tambahan(nama, parent) VALUES(?, ?)", (baru, induk))
                db().commit()
                muat_hierarki(db())
                flash(f"{baru} ditambahkan di bawah {induk}.")
        elif aksi == "hapus_unit":
            target = f.get("target_unit", "").strip()
            ada_di_tambahan = db().execute(
                "SELECT 1 FROM unit_tambahan WHERE LOWER(nama)=LOWER(?) AND (parent IS NULL OR parent='')", (target,)
            ).fetchone()
            if not ada_di_tambahan:
                flash("Hanya unit tambahan yang dapat dihapus.")
            elif HIERARKI.get(target):
                flash(f"Unit {target} masih punya sub unit. Hapus sub unit terlebih dahulu.")
            elif db().execute("SELECT 1 FROM users WHERE LOWER(unit)=LOWER(?)", (target,)).fetchone():
                flash(f"Unit {target} masih dipakai oleh akun.")
            else:
                db().execute("DELETE FROM unit_tambahan WHERE LOWER(nama)=LOWER(?)", (target,))
                db().commit()
                muat_hierarki(db())
                flash(f"Unit {target} dihapus.")
        elif aksi == "hapus_sub":
            target = f.get("target_sub", "").strip()
            ada_di_tambahan = db().execute(
                "SELECT 1 FROM unit_tambahan WHERE LOWER(nama)=LOWER(?) AND parent IS NOT NULL AND parent!=''", (target,)
            ).fetchone()
            if not ada_di_tambahan:
                flash("Hanya sub unit tambahan yang dapat dihapus.")
            elif db().execute("SELECT 1 FROM users WHERE LOWER(unit)=LOWER(?)", (target,)).fetchone():
                flash(f"Sub unit {target} masih dipakai oleh akun.")
            else:
                db().execute("DELETE FROM unit_tambahan WHERE LOWER(nama)=LOWER(?)", (target,))
                db().commit()
                muat_hierarki(db())
                flash(f"Sub unit {target} dihapus.")
        elif aksi == "hapus":
            db().execute("DELETE FROM users WHERE username=? AND role!='master'", (nama,))
            db().commit()
            flash("Akun dihapus.")
        elif sandi and len(sandi) < 8:
            flash("Password minimal 8 karakter.")
        elif aksi == "tambah":
            if not nama or not sandi or role not in ("admin", "verifikator") or (role == "admin" and unit not in UNIT):
                flash("Lengkapi isian. Admin wajib memilih unit atau ULP.")
            elif db().execute("SELECT 1 FROM users WHERE username=?", (nama,)).fetchone():
                flash("Username sudah dipakai.")
            else:
                db().execute(
                    "INSERT INTO users VALUES(?,?,?,?)",
                    (nama, generate_password_hash(sandi), role, unit if role == "admin" else None),
                )
                db().commit()
                flash("Akun ditambahkan.")
        elif aksi == "simpan":
            if unit in UNIT:
                db().execute("UPDATE users SET unit=? WHERE username=? AND role='admin'", (unit, nama))
            if sandi:
                db().execute("UPDATE users SET password=? WHERE username=?", (generate_password_hash(sandi), nama))
            db().commit()
            flash("Akun diperbarui.")
        return redirect(url_for("pengguna"))

    q = request.args.get("q", "").strip().lower()
    semua_rows = db().execute("SELECT * FROM users ORDER BY role, username").fetchall()
    semua_akun = [{"username": r["username"], "role": r["role"], "unit": r["unit"] or ""} for r in semua_rows]
    if q:
        daftar = []
        for a in semua_rows:
            u_induk, u_sub = pecah_unit(a["unit"] or "")
            if q in a["username"].lower() or q in (a["unit"] or "").lower() or q in u_induk.lower() or q in u_sub.lower():
                daftar.append(a)
    else:
        daftar = semua_rows
    unit_tambahan_list = [r["nama"] for r in db().execute("SELECT nama FROM unit_tambahan")]
    return render_template(
        "pengguna.html",
        daftar=daftar,
        semua_akun=semua_akun,
        unit_tambahan_list=unit_tambahan_list,
        q=q,
    )
init_db()
drive.pasang(app, DB, UPLOAD, MODUL_DRIVE, db, peran)
matlev.pasang(app, db, peran, unit_induk_list, parent_dari, is_sub_unit)

if __name__ == "__main__":
    app.run(debug=True)

