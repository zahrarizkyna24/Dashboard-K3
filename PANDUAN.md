# Pasang
1. Backup folder proyek, salin file ini ke dalamnya (Replace).
2. `python -m pip install -r requirements.txt`, lalu `python app.py` untuk mencoba.

# Google Drive (sekali saja, di console.cloud.google.com)
1. Buat project, lalu aktifkan **Google Drive API**.
2. Google Auth Platform: isi nama aplikasi. Audience: **Internal** (akun Workspace kantor) atau **External** (Gmail).
3. Data Access: tambahkan scope `.../auth/drive.file`.
4. External: klik **Publish app** sampai statusnya **In production**.
5. Clients: buat **OAuth client ID** jenis **Web application**. Authorized redirect URI:
   `http://127.0.0.1:5000/drive/callback` (lokal) dan `https://domainmu/drive/callback` (hosting).
6. Salin `google.contoh.json` menjadi `google.json`, isi client_id, client_secret, base_url.
7. Login sebagai master > Google Drive > Hubungkan.

# Hosting (VPS Ubuntu, punya domain)
1. Salin proyek ke `/opt/k3` (tanpa `venv`). Ubah `base_url` menjadi `https://domainmu`.
2. `cd /opt/k3 && python3 -m venv venv && venv/bin/pip install -r requirements.txt`
3. Buat `/etc/systemd/system/k3.service`:

       [Unit]
       After=network-online.target
       [Service]
       WorkingDirectory=/opt/k3
       ExecStart=/opt/k3/venv/bin/python server.py
       Restart=always
       [Install]
       WantedBy=multi-user.target

4. `sudo systemctl enable --now k3`
5. HTTPS: pasang Caddy, isi `/etc/caddy/Caddyfile` di bawah ini, lalu `sudo systemctl reload caddy`:

       domainmu {
           reverse_proxy 127.0.0.1:5000
       }

# Wajib
- Ganti semua password awal di Kelola Pengguna.
- Jangan bagikan `google.json`, `secret.key`, `database.db`.
- Folder `backup/` ada di server yang sama: unduh salinannya berkala.
