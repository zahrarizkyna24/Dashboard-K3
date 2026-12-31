{% extends "base.html" %}
{% block isi %}
<style>
  .kp-head { margin-bottom: 18px; }
  .kp-head h1 { margin: 0 0 4px; }
  .kp-head p { margin: 0; color: #54657d; font-size: .92rem; }

  .kp-top { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 18px; align-items: start; }
  @media (max-width: 960px) { .kp-top { grid-template-columns: 1fr; } }

  .kp-card { background: #fff; border: 1px solid #d9e2ec; border-radius: 12px; padding: 16px; }
  .kp-card-title { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 14px; flex-wrap: wrap; }
  .kp-card-title h2 { margin: 0; font-size: 1.02rem; color: #0f2744; }

  .kp-tabs { display: inline-flex; border: 1px solid #cbd5e1; border-radius: 8px; overflow: hidden; background: #f8fafc; }
  .kp-tab { margin: 0 !important; padding: 6px 12px !important; border: 0 !important; border-radius: 0 !important; background: transparent !important; color: #334155 !important; font-weight: 600; font-size: .82rem; cursor: pointer; min-height: 0 !important; width: auto !important; }
  .kp-tab.aktif { background: #0066b3 !important; color: #fff !important; }

  .kp-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  [hidden], .kp-grid[hidden], .kp-block[hidden] { display: none !important; }
  .kp-full { grid-column: 1 / -1; }

  .kp-field { display: flex; flex-direction: column; gap: 4px; }
  .kp-field label { font-size: .82rem; font-weight: 600; color: #334155; }
  .kp-field input, .kp-field select { width: 100%; box-sizing: border-box; margin: 0 !important; }

  .kp-row { display: flex; gap: 8px; align-items: center; }
  .kp-row input { flex: 1; }
  .kp-row button { white-space: nowrap; margin: 0 !important; }

  .pw-wrap { position: relative; width: 100%; }
  .pw-wrap input { width: 100%; padding-right: 40px !important; box-sizing: border-box; margin: 0 !important; }
  .pw-eye {
    position: absolute !important;
    right: 5px !important;
    top: 50% !important;
    transform: translateY(-50%) !important;
    width: 30px !important;
    height: 30px !important;
    min-height: 0 !important;
    padding: 0 !important;
    margin: 0 !important;
    border: 0 !important;
    border-radius: 6px !important;
    background: transparent !important;
    color: #475569 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    cursor: pointer !important;
    box-shadow: none !important;
  }
  .pw-eye:hover { background: #e2e8f0 !important; color: #0f172a !important; }

  .kp-box { margin-top: 12px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 10px 12px; }
  .kp-box-head { font-size: .8rem; font-weight: 600; color: #475569; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .kp-chips { display: flex; flex-wrap: wrap; gap: 6px; }
  .kp-chip { display: inline-flex; align-items: center; gap: 6px; background: #e0f2fe; color: #0c4a6e; border: 1px solid #bae6fd; border-radius: 999px; padding: 3px 10px; font-size: .78rem; font-weight: 500; }
  .kp-chip.master { background: #fef3c7; color: #92400e; border-color: #fde68a; }
  .kp-chip.verif { background: #ede9fe; color: #5b21b6; border-color: #ddd6fe; }
  .kp-chip-del { margin: 0 !important; padding: 0 4px !important; border: 0 !important; background: transparent !important; color: #b91c1c !important; font-weight: 700; font-size: .95rem; line-height: 1; cursor: pointer; min-height: 0 !important; width: auto !important; box-shadow: none !important; }
  .kp-chip-del:hover { color: #7f1d1d !important; }
  .kp-empty { font-size: .8rem; color: #64748b; }
  .kp-warn { margin-top: 6px; font-size: .8rem; font-weight: 600; color: #b45309; }

  .kp-list-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin: 20px 0 8px; flex-wrap: wrap; }
  .kp-list-head h2 { margin: 0; font-size: 1.05rem; color: #0f2744; }
  .kp-search { display: flex; gap: 8px; margin-bottom: 12px; }
  .kp-search input { flex: 1; margin: 0 !important; }
  .kp-search button { margin: 0 !important; }
  .kp-note { font-size: .8rem; color: #64748b; margin: 0 0 10px; }

  .kp-table-wrap { background: #fff; border: 1px solid #d9e2ec; border-radius: 12px; overflow-x: auto; }
  .kp-table { width: 100%; border-collapse: collapse; min-width: 720px; }
  .kp-table th, .kp-table td { padding: 10px 12px; border-bottom: 1px solid #e2e8f0; text-align: left; vertical-align: middle; font-size: .88rem; }
  .kp-table th { background: #f8fafc; font-weight: 700; color: #334155; }
  .kp-table tr:last-child td { border-bottom: 0; }
  .kp-role { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: .75rem; font-weight: 700; text-transform: uppercase; }
  .kp-role.master { background: #fef3c7; color: #92400e; }
  .kp-role.verifikator { background: #ede9fe; color: #5b21b6; }
  .kp-role.admin { background: #dbeafe; color: #1e40af; }
  .kp-actions { display: flex; gap: 6px; align-items: center; }
  .kp-actions button { margin: 0 !important; white-space: nowrap; }
  .btn-danger { background: #dc2626 !important; color: #fff !important; }
  .btn-danger:hover { background: #b91c1c !important; }
</style>

<div class="kp-head">
  <h1>Kelola Pengguna &amp; Unit</h1>
  <p>Tambah atau hapus Unit Pelaksana dan Sub Unit (ULP) di bawah <strong>{{ UNIT_INDUK_DEFAULT }}</strong>. Semua perubahan langsung berlaku di seluruh dropdown akun.</p>
</div>

<div class="kp-top">
  <!-- KARTU 1: TAMBAH / HAPUS UNIT & SUB UNIT -->
  <div class="kp-card">
    <div class="kp-card-title">
      <h2>Tambah / Hapus Unit &amp; Sub Unit</h2>
      <div class="kp-tabs" role="tablist">
        <button type="button" class="kp-tab aktif" data-tab="sub">Sub Unit (ULP)</button>
        <button type="button" class="kp-tab" data-tab="unit">Unit Baru</button>
      </div>
    </div>

    <!-- Form Sub Unit -->
    <div class="kp-block" id="panelSub">
      <form method="post" class="kp-grid">
        <input type="hidden" name="csrf" value="{{ session.csrf }}">
        <input type="hidden" name="aksi" value="sub_baru">
        <div class="kp-field">
          <label>Unit Induk</label>
          <input type="text" value="{{ UNIT_INDUK_DEFAULT }}" disabled>
        </div>
        <div class="kp-field">
          <label for="parentUnit">Unit Pelaksana Induk</label>
          <select name="parent_unit" id="parentUnit" required>
            {% for u in HIERARKI.keys() %}
              <option value="{{ u }}">{{ u }}</option>
            {% endfor %}
          </select>
        </div>
        <div class="kp-field kp-full">
          <label for="namaSub">Nama Sub Unit / ULP Baru</label>
          <div class="kp-row">
            <input type="text" name="nama_sub" id="namaSub" placeholder="Mis. ULP KUTA ALAM atau PLTD ..." required>
            <button type="submit">+ Tambah Sub Unit</button>
          </div>
          <div class="kp-warn" id="warnSub" hidden></div>
        </div>
      </form>

      <div class="kp-box">
        <div class="kp-box-head">
          <span>Sub Unit terdaftar di <strong id="labelParentSub"></strong></span>
          <span id="countSub">0</span>
        </div>
        <div class="kp-chips" id="listSub"></div>
      </div>
    </div>

    <!-- Form Unit Baru -->
    <div class="kp-block" id="panelUnit" hidden>
      <form method="post" class="kp-grid">
        <input type="hidden" name="csrf" value="{{ session.csrf }}">
        <input type="hidden" name="aksi" value="unit_baru">
        <div class="kp-field kp-full">
          <label>Unit Induk</label>
          <input type="text" value="{{ UNIT_INDUK_DEFAULT }}" disabled>
        </div>
        <div class="kp-field kp-full">
          <label for="namaUnit">Nama Unit Pelaksana Baru</label>
          <div class="kp-row">
            <input type="text" name="nama_unit" id="namaUnit" placeholder="Mis. UP3 Bireuen" required>
            <button type="submit">+ Tambah Unit</button>
          </div>
          <div class="kp-warn" id="warnUnit" hidden></div>
        </div>
      </form>

      <div class="kp-box">
        <div class="kp-box-head">
          <span>Unit Pelaksana terdaftar</span>
          <span id="countUnit">0</span>
        </div>
        <div class="kp-chips" id="listUnit"></div>
      </div>
    </div>
  </div>

  <!-- KARTU 2: TAMBAH AKUN BARU -->
  <div class="kp-card">
    <div class="kp-card-title">
      <h2>Tambah Akun Baru</h2>
    </div>

    <form method="post" class="kp-grid">
      <input type="hidden" name="csrf" value="{{ session.csrf }}">
      <input type="hidden" name="aksi" value="tambah">
      <div class="kp-field">
        <label for="akunUsername">Username</label>
        <input type="text" name="username" id="akunUsername" placeholder="mis. ulp_sabang" autocomplete="off" required>
      </div>
      <div class="kp-field">
        <label for="akunPassword">Password (min. 8 karakter)</label>
        <div class="pw-wrap">
          <input type="password" name="password" id="akunPassword" minlength="8" autocomplete="new-password" required>
          <button type="button" class="pw-eye" aria-label="Lihat password" data-toggle-pw="akunPassword"></button>
        </div>
      </div>
      <div class="kp-field">
        <label for="akunRole">Peran</label>
        <select name="role" id="akunRole">
          <option value="admin">Admin Unit / ULP</option>
          <option value="verifikator">Verifikator</option>
        </select>
      </div>
      <div class="kp-field" id="wrapAkunUnit">
        <label for="akunUnit">Unit &amp; Sub Unit (untuk Admin)</label>
        <select name="unit" id="akunUnit">
          <option value="">Pilih unit / ULP</option>
          <option value="{{ UID_UNIT }}">{{ UID_UNIT }}</option>
          {% for induk, subs in HIERARKI.items() %}
            <optgroup label="{{ induk }}">
              <option value="{{ induk }}">{{ induk }}</option>
              {% for s in subs %}
                <option value="{{ s }}">{{ s }}</option>
              {% endfor %}
            </optgroup>
          {% endfor %}
        </select>
      </div>
      <div class="kp-field kp-full">
        <div class="kp-warn" id="warnAkun" hidden></div>
        <div style="display:flex;justify-content:flex-end;margin-top:4px">
          <button type="submit">+ Tambah akun</button>
        </div>
      </div>
    </form>

    <div class="kp-box">
      <div class="kp-box-head">
        <span id="labelAkunTerdaftar">Akun yang sudah terdaftar</span>
        <span id="countAkun">0</span>
      </div>
      <div class="kp-chips" id="listAkun"></div>
    </div>
  </div>
</div>

<!-- FORM TERSEMBUNYI UNTUK HAPUS UNIT / SUB UNIT -->
<form method="post" id="formHapusUnit" hidden>
  <input type="hidden" name="csrf" value="{{ session.csrf }}">
  <input type="hidden" name="aksi" value="hapus_unit">
  <input type="hidden" name="target_unit" id="targetHapusUnit">
</form>
<form method="post" id="formHapusSub" hidden>
  <input type="hidden" name="csrf" value="{{ session.csrf }}">
  <input type="hidden" name="aksi" value="hapus_sub">
  <input type="hidden" name="target_sub" id="targetHapusSub">
</form>

<!-- DAFTAR AKUN -->
<div class="kp-list-head">
  <h2>Daftar Akun</h2>
  <span class="kp-empty">{{ daftar|length }} akun ditemukan</span>
</div>
<form class="kp-search" method="get">
  <input type="search" name="q" value="{{ q or '' }}" placeholder="Cari username, unit (UP3/UP2D/UP2K), atau ULP...">
  <button type="submit">Cari</button>
</form>
<p class="kp-note">Password lama tersimpan terenkripsi sehingga tidak dapat ditampilkan. Untuk mengubahnya, isi kolom <strong>Password baru</strong> lalu klik <strong>Simpan</strong>.</p>

<div class="kp-table-wrap">
  <table class="kp-table">
    <thead>
      <tr>
        <th>Username</th>
        <th>Peran</th>
        <th>Unit / Sub Unit</th>
        <th>Password baru (opsional)</th>
        <th>Aksi</th>
      </tr>
    </thead>
    <tbody>
      {% for a in daftar %}
      {% set fid = "f-akun-" ~ loop.index %}
      <tr>
        <td><strong>{{ a['username'] }}</strong></td>
        <td><span class="kp-role {{ a['role'] }}">{{ a['role'] }}</span></td>
        <td>
          {% if a['role'] == 'admin' %}
            <span class="kp-chip">{{ a['unit'] }}</span>
            <input type="hidden" name="unit" form="{{ fid }}" value="{{ a['unit'] }}">
          {% else %}
            <span class="kp-empty">Semua unit</span>
          {% endif %}
        </td>
        <td>
          <div class="pw-wrap" style="min-width:180px">
            <input type="password" name="password" form="{{ fid }}" id="pw-{{ loop.index }}" placeholder="Kosongkan jika tetap" minlength="8" autocomplete="new-password">
            <button type="button" class="pw-eye" aria-label="Lihat password" data-toggle-pw="pw-{{ loop.index }}"></button>
          </div>
        </td>
        <td>
          <form method="post" id="{{ fid }}" class="kp-actions">
            <input type="hidden" name="csrf" value="{{ session.csrf }}">
            <input type="hidden" name="username" value="{{ a['username'] }}">
            <button type="submit" name="aksi" value="simpan">Simpan</button>
            {% if a['role'] != 'master' %}
              <button type="submit" name="aksi" value="hapus" class="btn-danger" data-hapus-akun="{{ a['username'] }}">Hapus</button>
            {% endif %}
          </form>
        </td>
      </tr>
      {% else %}
      <tr>
        <td colspan="5" style="text-align:center;color:#64748b;padding:24px">Tidak ada akun yang cocok.</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</div>

<script>
(function () {
  const HIERARKI = {{ HIERARKI | tojson }};
  const SEMUA_AKUN = {{ semua_akun | tojson }} || [];

  const SVG_EYE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>';
  const SVG_EYE_OFF = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/><path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/><path d="M14.12 14.12a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg>';

 const tabs = document.querySelectorAll(".kp-tab");
  const panelSub = document.getElementById("panelSub");
  const panelUnit = document.getElementById("panelUnit");

  function aktifkanTab(nama) {
    const isSub = nama !== "unit";
    tabs.forEach(b => b.classList.toggle("aktif", (b.dataset.tab === "sub") === isSub));
    panelSub.hidden = !isSub;
    panelUnit.hidden = isSub;
    sessionStorage.setItem("kp_tab", isSub ? "sub" : "unit");
  }

  tabs.forEach(btn => {
    btn.addEventListener("click", () => aktifkanTab(btn.dataset.tab));
  });
  aktifkanTab(sessionStorage.getItem("kp_tab") || "sub");

  // Toggle mata password (SVG mata / mata dicoret, posisi tetap)
  document.querySelectorAll("[data-toggle-pw]").forEach(btn => {
    btn.innerHTML = SVG_EYE;
    btn.addEventListener("click", () => {
      const inp = document.getElementById(btn.dataset.togglePw);
      if (!inp) return;
      const show = inp.type === "password";
      inp.type = show ? "text" : "password";
      btn.innerHTML = show ? SVG_EYE_OFF : SVG_EYE;
    });
  });

  // Konfirmasi hapus akun
  document.querySelectorAll("[data-hapus-akun]").forEach(btn => {
    btn.addEventListener("click", (e) => {
      if (!confirm('Hapus akun "' + btn.dataset.hapusAkun + '"?')) {
        e.preventDefault();
      }
    });
  });

  // Daftar Sub Unit terdaftar (semua bisa dihapus jika belum dipakai)
  const parentUnit = document.getElementById("parentUnit");
  const listSub = document.getElementById("listSub");
  const countSub = document.getElementById("countSub");
  const labelParentSub = document.getElementById("labelParentSub");
  const namaSub = document.getElementById("namaSub");
  const warnSub = document.getElementById("warnSub");

  function renderSubs() {
    const induk = parentUnit.value;
    const subs = HIERARKI[induk] || [];
    labelParentSub.textContent = induk;
    countSub.textContent = subs.length;
    listSub.innerHTML = "";
    if (!subs.length) {
      listSub.innerHTML = '<span class="kp-empty">Belum ada sub unit terdaftar.</span>';
      return;
    }
    subs.forEach(nama => {
      const chip = document.createElement("span");
      chip.className = "kp-chip";
      chip.textContent = nama;
      const del = document.createElement("button");
      del.type = "button";
      del.className = "kp-chip-del";
      del.title = "Hapus " + nama;
      del.textContent = "×";
      del.addEventListener("click", () => {
        if (confirm('Hapus sub unit "' + nama + '" dari semua dropdown?')) {
          document.getElementById("targetHapusSub").value = nama;
          document.getElementById("formHapusSub").submit();
        }
      });
      chip.appendChild(del);
      listSub.appendChild(chip);
    });
  }

  function cekSubDuplikat() {
    const val = namaSub.value.trim().toLowerCase();
    const semua = Object.keys(HIERARKI).concat(...Object.values(HIERARKI)).map(x => x.toLowerCase());
    if (val && semua.includes(val)) {
      warnSub.textContent = "Nama tersebut sudah terdaftar.";
      warnSub.hidden = false;
    } else {
      warnSub.hidden = true;
    }
  }
  const savedParent = sessionStorage.getItem("kp_parent");
  if (savedParent && Array.from(parentUnit.options).some(o => o.value === savedParent)) {
    parentUnit.value = savedParent;
  }
  parentUnit.addEventListener("change", () => {
    sessionStorage.setItem("kp_parent", parentUnit.value);
    renderSubs();
  });
  namaSub.addEventListener("input", cekSubDuplikat);
  renderSubs();
  
  parentUnit.addEventListener("change", renderSubs);
  namaSub.addEventListener("input", cekSubDuplikat);
  renderSubs();

  // Daftar Unit Pelaksana terdaftar (semua bisa dihapus jika kosong & belum dipakai)
  const listUnit = document.getElementById("listUnit");
  const countUnit = document.getElementById("countUnit");
  const namaUnit = document.getElementById("namaUnit");
  const warnUnit = document.getElementById("warnUnit");

  function renderUnits() {
    const units = Object.keys(HIERARKI);
    countUnit.textContent = units.length;
    listUnit.innerHTML = "";
    units.forEach(nama => {
      const chip = document.createElement("span");
      chip.className = "kp-chip";
      chip.textContent = nama;
      const del = document.createElement("button");
      del.type = "button";
      del.className = "kp-chip-del";
      del.title = "Hapus " + nama;
      del.textContent = "×";
      del.addEventListener("click", () => {
        if (confirm('Hapus unit "' + nama + '" dari semua dropdown?')) {
          document.getElementById("targetHapusUnit").value = nama;
          document.getElementById("formHapusUnit").submit();
        }
      });
      chip.appendChild(del);
      listUnit.appendChild(chip);
    });
  }
  namaUnit.addEventListener("input", () => {
    const val = namaUnit.value.trim().toLowerCase();
    const units = Object.keys(HIERARKI).map(x => x.toLowerCase());
    if (val && units.includes(val)) {
      warnUnit.textContent = "Unit tersebut sudah terdaftar.";
      warnUnit.hidden = false;
    } else {
      warnUnit.hidden = true;
    }
  });
  renderUnits();

  // Daftar akun terdaftar (per unit / semua)
  const akunRole = document.getElementById("akunRole");
  const akunUnit = document.getElementById("akunUnit");
  const wrapAkunUnit = document.getElementById("wrapAkunUnit");
  const akunUsername = document.getElementById("akunUsername");
  const warnAkun = document.getElementById("warnAkun");
  const listAkun = document.getElementById("listAkun");
  const countAkun = document.getElementById("countAkun");
  const labelAkunTerdaftar = document.getElementById("labelAkunTerdaftar");

  function renderAkunBox() {
    const isAdmin = akunRole.value === "admin";
    wrapAkunUnit.hidden = !isAdmin;
    const selectedUnit = isAdmin ? akunUnit.value.trim() : "";

    let filtered = SEMUA_AKUN;
    if (isAdmin && selectedUnit) {
      filtered = SEMUA_AKUN.filter(a => (a.unit || "").toLowerCase() === selectedUnit.toLowerCase());
      labelAkunTerdaftar.textContent = "Akun terdaftar di " + selectedUnit;
    } else if (!isAdmin) {
      filtered = SEMUA_AKUN.filter(a => a.role === "verifikator" || a.role === "master");
      labelAkunTerdaftar.textContent = "Akun Verifikator & Master terdaftar";
    } else {
      labelAkunTerdaftar.textContent = "Semua akun yang sudah terdaftar";
    }

    countAkun.textContent = filtered.length;
    listAkun.innerHTML = "";
    if (!filtered.length) {
      listAkun.innerHTML = '<span class="kp-empty">Belum ada akun terdaftar untuk pilihan ini.</span>';
    } else {
      filtered.forEach(a => {
        const chip = document.createElement("span");
        chip.className = "kp-chip" + (a.role === "master" ? " master" : (a.role === "verifikator" ? " verif" : ""));
        chip.textContent = a.username + (a.unit ? " (" + a.unit + ")" : " (" + a.role + ")");
        listAkun.appendChild(chip);
      });
    }

    const u = akunUsername.value.trim().toLowerCase();
    const dupeUser = u && SEMUA_AKUN.some(a => a.username.toLowerCase() === u);
    const dupeUnit = isAdmin && selectedUnit && filtered.length > 0;
    if (dupeUser) {
      warnAkun.textContent = "Username sudah dipakai akun lain.";
      warnAkun.hidden = false;
    } else if (dupeUnit) {
      warnAkun.textContent = "Catatan: Unit ini sudah memiliki " + filtered.length + " akun terdaftar.";
      warnAkun.hidden = false;
    } else {
      warnAkun.hidden = true;
    }
  }

  akunRole.addEventListener("change", renderAkunBox);
  akunUnit.addEventListener("change", renderAkunBox);
  akunUsername.addEventListener("input", renderAkunBox);
  renderAkunBox();
})();
</script>
{% endblock %}
