"""Salinan dokumen ke Google Drive. Kunci aplikasi dibaca dari google.json."""
import os, json, secrets, sqlite3, threading
from urllib.parse import urlencode
import requests
from flask import request, redirect, session, flash, render_template

BASE = os.path.dirname(os.path.abspath(__file__))
SCOPE = "https://www.googleapis.com/auth/drive.file"  # hanya file buatan aplikasi ini
TOKEN = "https://oauth2.googleapis.com/token"
FILES = "https://www.googleapis.com/drive/v3/files"
kunci_sinkron = threading.Lock()
c = {}

def config():
    try:
        with open(os.path.join(BASE, "google.json"), encoding="utf-8") as f: return json.load(f)
    except (OSError, ValueError): return None

def buka():
    con = sqlite3.connect(c["db"], timeout=30)
    con.row_factory = sqlite3.Row
    return con

def baca(con, k):
    r = con.execute("SELECT nilai FROM setelan WHERE kunci=?", (k,)).fetchone()
    return r[0] if r else None

def tulis(con, k, v):
    con.execute("INSERT OR REPLACE INTO setelan VALUES(?,?)", (k, v))
    con.commit()

def minta_token(**data):
    g = config()
    r = requests.post(TOKEN, data={"client_id": g["client_id"], "client_secret": g["client_secret"], **data}, timeout=30)
    if r.json().get("error") == "invalid_grant":
        raise RuntimeError("Sambungan Google Drive dicabut. Klik Hubungkan lagi.")
    r.raise_for_status()
    return r.json()

def folder(con, h, nama, induk=None):
    k = f"folder:{induk}:{nama}"
    ada = baca(con, k)
    if ada:
        r = requests.get(f"{FILES}/{ada}?fields=trashed", headers=h, timeout=30)
        if r.ok and not r.json().get("trashed"): return ada
    meta = {"name": nama, "mimeType": "application/vnd.google-apps.folder"}
    if induk: meta["parents"] = [induk]
    r = requests.post(FILES, headers=h, json=meta, timeout=30)
    r.raise_for_status()
    tulis(con, k, r.json()["id"])
    return r.json()["id"]

def sinkron():
    """Unggah semua dokumen yang belum ada di Drive. Aman dipanggil berulang."""
    if not config() or not kunci_sinkron.acquire(blocking=False): return
    con = buka()
    try:
        token = baca(con, "refresh_token")
        if not token: return
        h = {"Authorization": "Bearer " + minta_token(grant_type="refresh_token", refresh_token=token)["access_token"]}
        utama = folder(con, h, "Monitoring K3")
        galat = ""
        for m, (judul, _) in c["modul"].items():
            for r in con.execute(f"SELECT id, unit, file, nama_file FROM {m} WHERE drive_id IS NULL").fetchall():
                try:
                    tujuan = folder(con, h, judul, folder(con, h, r["unit"], utama))
                    a = requests.post("https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable", headers=h,
                                      json={"name": f"{r['id']}_{r['nama_file']}", "parents": [tujuan]}, timeout=30)
                    a.raise_for_status()
                    with open(os.path.join(c["upload"], r["file"]), "rb") as f:
                        b = requests.put(a.headers["Location"], data=f, timeout=180)
                    b.raise_for_status()
                    con.execute(f"UPDATE {m} SET drive_id=? WHERE id=? AND file=?", (b.json()["id"], r["id"], r["file"]))
                    con.commit()
                except Exception as e:
                    galat = f"{r['nama_file']}: {e}"
        tulis(con, "galat", galat)
    except Exception as e:
        tulis(con, "galat", str(e))
    finally:
        con.close()
        kunci_sinkron.release()

def sinkron_latar():
    threading.Thread(target=sinkron, daemon=True).start()

def pasang(app, db_path, upload, modul, db, peran):
    c.update(db=db_path, upload=upload, modul=modul)
    g = config()
    app.config.update(SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=bool(g and g["base_url"].startswith("https")))
    alamat = lambda: config()["base_url"].rstrip("/") + "/drive/callback"

    @app.route("/drive", methods=["GET", "POST"])
    @peran("master")
    def drive_halaman():
        if request.method == "POST":
            if not config():
                flash("Konfigurasi Google Drive belum diatur oleh administrator.")
            elif request.form["aksi"] == "hubungkan":
                session["state"] = secrets.token_urlsafe(24)
                return redirect("https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({
                    "client_id": config()["client_id"], "redirect_uri": alamat(), "response_type": "code",
                    "scope": SCOPE, "access_type": "offline", "prompt": "consent", "state": session["state"]}))
            else:
                sinkron_latar()
                flash("Sinkronisasi dimulai. Muat ulang halaman ini sebentar lagi.")
            return redirect("/drive")
        con = db()
        belum = sum(con.execute(f"SELECT COUNT(*) FROM {m} WHERE drive_id IS NULL").fetchone()[0] for m in modul)
        return render_template("drive.html", terhubung=bool(baca(con, "refresh_token")), belum=belum, galat=baca(con, "galat"))

    @app.route("/drive/callback")
    @peran("master")
    def drive_callback():
        if not request.args.get("code") or request.args.get("state") != session.pop("state", None):
            flash("Sambungan dibatalkan.")
            return redirect("/drive")
        try:
            t = minta_token(grant_type="authorization_code", code=request.args["code"], redirect_uri=alamat())
            con = db()
            con.execute("DELETE FROM setelan")
            tulis(con, "refresh_token", t["refresh_token"])
            # akun bisa berbeda: unggah ulang semuanya
            for m in modul: con.execute(f"UPDATE {m} SET drive_id=NULL")
            con.commit()
            sinkron_latar()
            flash("Google Drive terhubung.")
        except Exception as e:
            flash(f"Gagal menghubungkan: {e}")
        return redirect("/drive")
