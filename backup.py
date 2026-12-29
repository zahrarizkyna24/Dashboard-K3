import os, sqlite3, zipfile, time, glob
BASE = os.path.dirname(os.path.abspath(__file__))

def buat(simpan=7):
    tujuan = os.path.join(BASE, "backup")
    os.makedirs(tujuan, exist_ok=True)
    salinan = os.path.join(tujuan, "db.tmp")
    a, b = sqlite3.connect(os.path.join(BASE, "database.db")), sqlite3.connect(salinan)
    a.backup(b); a.close(); b.close()
    with zipfile.ZipFile(os.path.join(tujuan, f"backup-{time.strftime('%Y-%m-%d')}.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        z.write(salinan, "database.db")
        for f in glob.glob(os.path.join(BASE, "uploads", "*")):
            z.write(f, "uploads/" + os.path.basename(f))
    os.remove(salinan)
    for lama in sorted(glob.glob(os.path.join(tujuan, "*.zip")))[:-simpan]:
        os.remove(lama)

if __name__ == "__main__":
    buat(); print("Backup selesai.")
