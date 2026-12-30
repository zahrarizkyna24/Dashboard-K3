// HSSE: pilih sub bab dulu
const kriteria = document.querySelector('select[name="kriteria"]');
if (kriteria) {
  const grup = [...kriteria.querySelectorAll('optgroup')];
  const asal = kriteria.selectedOptions[0].parentElement;
  const nilai = kriteria.value;
  const sub = document.createElement('select');
  sub.required = true;
  sub.add(new Option('Pilih', ''));
  grup.forEach(g => sub.add(new Option(g.label, g.label)));
  const label = document.createElement('label');
  label.append('Sub Bab', sub);
  kriteria.closest('label').before(label);
  const tampil = () => {
    grup.forEach(g => g.remove());
    grup.filter(g => g.label === sub.value).forEach(g => kriteria.append(g));
    kriteria.disabled = !sub.value;
  };
  if (asal.tagName === 'OPTGROUP') sub.value = asal.label;
  tampil();
  kriteria.value = nilai;
  sub.onchange = () => { tampil(); kriteria.value = ''; };
}
// Riksa uji: pemilih tahun
const tahun = document.querySelector('input[name="tahun"]');
if (tahun && location.pathname.includes('riksa')) {
  Object.assign(tahun, {type: 'text', inputMode: 'none', autocomplete: 'off', placeholder: 'Pilih tahun'});
  const kotak = document.createElement('div');
  kotak.className = 'kal';
  kotak.hidden = true;
  tahun.parentElement.style.position = 'relative';
  tahun.after(kotak);
  let mulai;
  const tombol = (teks, aksi) => Object.assign(document.createElement('button'), {type: 'button', textContent: teks, onclick: aksi});
  const gambar = () => {
    const atas = document.createElement('div');
    atas.className = 'kal-atas';
    atas.append(tombol('‹', () => { mulai -= 12; gambar(); }), mulai + ' – ' + (mulai + 11), tombol('›', () => { mulai += 12; gambar(); }));
    kotak.replaceChildren(atas);
    for (let t = mulai; t < mulai + 12; t++) {
      const b = tombol(t, () => { tahun.value = t; kotak.hidden = true; });
      if (t === Number(tahun.value)) b.className = 'dipilih';
      kotak.append(b);
    }
  };
  tahun.onclick = () => {
    const t = Number(tahun.value) || new Date().getFullYear();
    mulai = t - (t % 12);
    gambar();
    kotak.hidden = false;
  };
  tahun.onkeydown = e => {
    if (e.key === 'Tab') return;
    e.preventDefault();
    if (e.key === 'Enter') tahun.onclick();
    if (e.key === 'Escape') kotak.hidden = true;
  };
  kotak.onclick = e => { e.preventDefault(); e.stopPropagation(); };
  document.addEventListener('click', e => { if (e.target !== tahun) kotak.hidden = true; });
}
// Filter: ganti tabel tanpa memuat ulang halaman
document.addEventListener('click', async e => {
  const a = e.target.closest('.filter a');
  if (!a) return;
  e.preventDefault();
  try {
    const teks = await (await fetch(a.href)).text();
    const baru = new DOMParser().parseFromString(teks, 'text/html');
    const bagian = ['.filter', 'form.search', '.scroll'];
    if (!bagian.every(s => baru.querySelector(s))) throw new Error('halaman lain');
    const utama = document.querySelector('main');
    utama.style.minHeight = utama.offsetHeight + 'px';
    bagian.forEach(s => document.querySelector(s).replaceWith(baru.querySelector(s)));
    history.replaceState(null, '', a.href);
  } catch {
    location.href = a.href;
  }
});
// Serkom: jenis mengikuti bidang
const jenisSerkom = document.querySelector('select[name="jenis"]');
const bidangSerkom = document.querySelector('select[name="bidang"]');
if (jenisSerkom && bidangSerkom && jenisSerkom.querySelector('optgroup')) {
  const kelompok = [...jenisSerkom.querySelectorAll('optgroup')];
  const terpilih = jenisSerkom.value;
  const atur = () => {
    kelompok.forEach(k => k.remove());
    kelompok.filter(k => k.label === bidangSerkom.value).forEach(k => jenisSerkom.append(k));
    jenisSerkom.disabled = !bidangSerkom.value;
    jenisSerkom.value = '';
  };
  atur();
  if ([...jenisSerkom.options].some(o => o.value === terpilih)) jenisSerkom.value = terpilih;
  bidangSerkom.addEventListener('change', atur);
}
// Pop-up konfirmasi Terima / Tolak
const modal = document.getElementById('konfirmModal');
if (modal) {
  const mIkon = document.getElementById('modalIkon');
  const mJudul = document.getElementById('modalJudul');
  const mPesan = document.getElementById('modalPesan');
  const mWrap = document.getElementById('modalAlasanWrap');
  const mAlasan = document.getElementById('modalAlasan');
  const mErr = document.getElementById('modalErr');
  const mBatal = document.getElementById('modalBatal');
  const mYa = document.getElementById('modalYa');
  let targetForm = null, targetStatus = '';
  const tutup = () => { modal.hidden = true; targetForm = null; mErr.hidden = true; };

  document.addEventListener('click', e => {
    const btn = e.target.closest('.status form button.terima, .status form button.tolak');
    if (!btn) return;
    e.preventDefault();
    targetForm = btn.closest('form');
    targetStatus = btn.value;
    const isTerima = targetStatus === 'Diterima';
    const namaDok = targetForm.dataset.nama || 'ini';
    mIkon.className = 'modal-ikon ' + (isTerima ? 'terima' : 'tolak');
    mIkon.innerHTML = isTerima
      ? '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>'
      : '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 9v4m0 4h.01M10.3 3.9 2.6 17.2a2 2 0 0 0 1.7 3h15.4a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/></svg>';
    mJudul.textContent = isTerima ? 'Terima dokumen ini?' : 'Tolak dokumen ini?';
    mPesan.textContent = isTerima
      ? `Dokumen "${namaDok}" akan ditandai sebagai Diterima.`
      : `Dokumen "${namaDok}" akan ditandai sebagai Ditolak. Mohon tuliskan alasannya.`;
    mWrap.hidden = isTerima;
    mErr.hidden = true;
    mAlasan.value = targetForm.querySelector('input[name="alasan"]')?.value || '';
    mYa.className = isTerima ? 'terima' : 'tolak';
    mYa.textContent = isTerima ? 'Ya, Terima' : 'Ya, Tolak';
    modal.hidden = false;
    if (!isTerima) mAlasan.focus();
  });

  mYa.addEventListener('click', () => {
    if (!targetForm) return;
    if (targetStatus === 'Ditolak' && !mAlasan.value.trim()) {
      mErr.hidden = false;
      mAlasan.focus();
      return;
    }
    const inputAlasan = targetForm.querySelector('input[name="alasan"]');
    if (inputAlasan) inputAlasan.value = mAlasan.value.trim();
    const hidden = document.createElement('input');
    hidden.type = 'hidden';
    hidden.name = 'status';
    hidden.value = targetStatus;
    targetForm.append(hidden);
    const f = targetForm;
    tutup();
    f.submit();
  });

  mBatal.addEventListener('click', tutup);
  modal.addEventListener('click', e => { if (e.target === modal) tutup(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !modal.hidden) tutup(); });
}
