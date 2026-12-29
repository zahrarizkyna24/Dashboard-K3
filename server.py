"""Dipakai saat hosting (bukan app.py)."""
import threading, time
from waitress import serve
from app import app
import drive, backup

def rutin():
    hari = None
    while True:
        try:
            drive.sinkron()
            if hari != time.strftime("%Y-%m-%d"):
                backup.buat()
                hari = time.strftime("%Y-%m-%d")
        except Exception as e:
            print("Tugas rutin gagal:", e)
        time.sleep(600)

threading.Thread(target=rutin, daemon=True).start()
serve(app, host="127.0.0.1", port=5000)
