(() => {
  const qs = (s, r = document) => r.querySelector(s);
  const qsa = (s, r = document) => [...r.querySelectorAll(s)];

  // 1. Sidebar dropdown toggle
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('.nav-toggle');
    if (!btn) return;
    const id = btn.getAttribute('aria-controls');
    const sub = id ? document.getElementById(id) : btn.closest('.nav-grup')?.querySelector('.nav-sub');
    if (!sub) return;
    const buka = btn.getAttribute('aria-expanded') === 'true';
    btn.setAttribute('aria-expanded', String(!buka));
    sub.classList.toggle('tertutup', buka);
  });

  // 2. Auto-submit select filter
  document.addEventListener('change', (e) => {
    const el = e.target;
    if (el && el.matches('select.auto-submit')) el.form?.submit();
  });

  // 3. Unit -> Sub Unit cascade (tanpa Jinja di JS)
  const inpUnit = document.getElementById('inpUnit');
  const inpSub = document.getElementById('inpSubUnit');
  if (inpUnit && inpSub && inpUnit.dataset.hierarki) {
    let H = {};
    try { H = JSON.parse(inpUnit.dataset.hierarki); } catch { H = {}; }
    const initSub = inpUnit.dataset.initSub || '';
    const isiSub = (pilih) => {
      inpSub.replaceChildren(new Option('- (Tingkat Unit)', ''));
      const list = H[inpUnit.value] || [];
      list.forEach((s) => {
        const o = new Option(s, s);
        if (pilih && pilih.toLowerCase() === s.toLowerCase()) o.selected = true;
        inpSub.add(o);
      });
    };
    isiSub(initSub);
    inpUnit.addEventListener('change', () => isiSub(''));
  }

  // 4. HSSE: pilih sub bab dulu
  const kriteria = qs('select[name="kriteria"]');
  if (kriteria) {
    const grup = qsa('optgroup', kriteria);
    const asal = kriteria.selectedOptions[0]?.parentElement;
    const nilai = kriteria.value;
    const sub = document.createElement('select');
    sub.required = true;
    sub.add(new Option('Pilih', ''));
    grup.forEach((g) => sub.add(new Option(g.label, g.label)));
    const label = document.createElement('label');
    label.append('Sub Bab', sub);
    kriteria.closest('label')?.before(label);
    const tampil = () => {
      grup.forEach((g) => g.remove());
      grup.filter((g) => g.label === sub.value).forEach((g) => kriteria.append(g));
      kriteria.disabled = !sub.value;
    };
    if (asal && asal.tagName === 'OPTGROUP') sub.value = asal.label;
    tampil();
    kriteria.value = nilai;
    sub.addEventListener('change', () => { tampil(); kriteria.value = ''; });
  }

  // 5. Serkom: jenis mengikuti bidang
  const jenisSerkom = qs('select[name="jenis"]');
  const bidangSerkom = qs('select[name="bidang"]');
  if (jenisSerkom && bidangSerkom && qs('optgroup', jenisSerkom)) {
    const kelompok = qsa('optgroup', jenisSerkom);
    const terpilih = jenisSerkom.value;
    const atur = () => {
      kelompok.forEach((k) => k.remove());
      kelompok.filter((k) => k.label === bidangSerkom.value).forEach((k) => jenisSerkom.append(k));
      jenisSerkom.disabled = !bidangSerkom.value;
      jenisSerkom.value = '';
    };
    atur();
    if ([...jenisSerkom.options].some((o) => o.value === terpilih)) jenisSerkom.value = terpilih;
    bidangSerkom.addEventListener('change', atur);
  }

  // 6. Auto tanggal berakhir (+3 thn Serkom, +2 thn Riksa, tetap bisa diedit)
  const tglTerbit = qs('input[name="tgl_terbit"]');
  const tglBerakhir = qs('input[name="tgl_berakhir"]');
  if (tglTerbit && tglBerakhir) {
    const tambahTahun = location.pathname.includes('serkom') ? 3 : (location.pathname.includes('riksa') ? 2 : 0);
    if (tambahTahun > 0) {
      tglTerbit.addEventListener('change', () => {
        if (!tglTerbit.value) return;
        const [y, m, d] = tglTerbit.value.split('-').map(Number);
        if (!y || !m || !d) return;
        const hasil = new Date(Date.UTC(y + tambahTahun, m - 1, d));
        if (hasil.getUTCMonth() !== m - 1) hasil.setUTCDate(0);
        const mm = String(hasil.getUTCMonth() + 1).padStart(2, '0');
        const dd = String(hasil.getUTCDate()).padStart(2, '0');
        tglBerakhir.value = hasil.getUTCFullYear() + '-' + mm + '-' + dd;
      });
    }
  }

  // 7. Riksa uji: pemilih tahun
  const tahun = qs('input[name="tahun"]');
  if (tahun && location.pathname.includes('riksa')) {
    Object.assign(tahun, { type: 'text', inputMode: 'none', autocomplete: 'off', placeholder: 'Pilih tahun' });
    const kotak = document.createElement('div');
    kotak.className = 'kal';
    kotak.hidden = true;
    tahun.parentElement.style.position = 'relative';
    tahun.after(kotak);
    let mulai;
    const buatTombol = (teks, aksi) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = teks;
      b.addEventListener('click', aksi);
      return b;
    };
    const gambar = () => {
      const atas = document.createElement('div');
      atas.className = 'kal-atas';
      atas.append(buatTombol('‹', () => { mulai -= 12; gambar(); }), mulai + ' – ' + (mulai + 11), buatTombol('›', () => { mulai += 12; gambar(); }));
      kotak.replaceChildren(atas);
      for (let t = mulai; t < mulai + 12; t++) {
        const b = buatTombol(String(t), () => { tahun.value = String(t); kotak.hidden = true; });
        if (t === Number(tahun.value)) b.className = 'dipilih';
        kotak.append(b);
      }
    };
    tahun.addEventListener('click', () => {
      const t = Number(tahun.value) || new Date().getFullYear();
      mulai = t - (t % 12);
      gambar();
      kotak.hidden = false;
    });
    tahun.addEventListener('keydown', (e) => {
      if (e.key === 'Tab') return;
      e.preventDefault();
      if (e.key === 'Enter') tahun.click();
      if (e.key === 'Escape') kotak.hidden = true;
    });
    kotak.addEventListener('click', (e) => { e.preventDefault(); e.stopPropagation(); });
    document.addEventListener('click', (e) => { if (e.target !== tahun) kotak.hidden = true; });
  }

  // 8. Serkom: buka/tutup riwayat & isi form update file baru
  document.addEventListener('click', (e) => {
    const tgl = e.target.closest('.btn-grup-toggle');
    if (tgl) {
      const el = document.getElementById(tgl.dataset.target || '');
      if (el) el.hidden = !el.hidden;
      return;
    }
    const upd = e.target.closest('.btn-perbarui-serkom');
    if (upd) {
      const d = upd.dataset;
      const f = document.getElementById('formTambah');
      if (!f) return;
      if (f.nama) f.nama.value = d.nama || '';
      if (f.nip) f.nip.value = d.nip || '';
      if (f.bidang) { f.bidang.value = d.bidang || ''; f.bidang.dispatchEvent(new Event('change')); }
      setTimeout(() => { if (f.jenis) f.jenis.value = d.jenis || ''; }, 30);
      if (f.unit && !f.unit.disabled) { f.unit.value = d.unit || ''; f.unit.dispatchEvent(new Event('change')); }
      setTimeout(() => { if (f.sub_unit && !f.sub_unit.disabled) f.sub_unit.value = d.subUnit || ''; }, 30);
      document.getElementById('panelTambah')?.scrollIntoView({ behavior: 'smooth' });
    }
  });

  // 9. Filter & live search tanpa reload
  let searchTimer = null;
  const swapBagian = async (url, gantiSearch = false) => {
    const teks = await (await fetch(url, { credentials: 'same-origin' })).text();
    const baru = new DOMParser().parseFromString(teks, 'text/html');
    const targetList = gantiSearch ? ['.filter', 'form.search', '.scroll'] : ['.scroll'];
    for (const sel of targetList) {
      const cur = qs(sel);
      const nxt = qs(sel, baru);
      if (cur && nxt) cur.replaceWith(nxt);
    }
    history.replaceState(null, '', url);
  };

  document.addEventListener('click', async (e) => {
    const a = e.target.closest('.filter a');
    if (!a) return;
    e.preventDefault();
    try { await swapBagian(a.href, true); } catch { location.href = a.href; }
  });

  document.addEventListener('input', (e) => {
    const inp = e.target;
    if (!inp.matches('form.search input[name="q"]')) return;
    const form = inp.form;
    if (!form) return;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(async () => {
      const base = form.getAttribute('action') || location.pathname;
      const url = base + '?' + new URLSearchParams(new FormData(form)).toString();
      try { await swapBagian(url, false); } catch {}
    }, 320);
  });

  document.addEventListener('submit', async (e) => {
    const form = e.target;
    if (!form.matches('form.search')) return;
    if (e.submitter && e.submitter.hasAttribute('formaction')) return;
    e.preventDefault();
    const base = form.getAttribute('action') || location.pathname;
    const url = base + '?' + new URLSearchParams(new FormData(form)).toString();
    try { await swapBagian(url, false); } catch { form.submit(); }
  });

  // 10. Pelaporan Matlev: tombol ikon pensil untuk ganti file
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('.btn-edit-file');
    if (!btn) return;
    const form = btn.closest('form');
    const input = form ? qs('input[type="file"]', form) : null;
    if (input) input.click();
  });

  document.addEventListener('change', (e) => {
    const inp = e.target;
    if (!inp.matches('input[type="file"]')) return;
    const form = inp.closest('form');
    const warn = form ? qs('.file-warn', form) : null;
    if (warn && inp.files?.length) warn.hidden = true;
    if (inp.classList.contains('file-hidden') && inp.files?.length && form) {
      bukaAksiModal(form, {
        judul: 'Ganti file laporan?',
        pesan: 'File "' + inp.files[0].name + '" akan diunggah menggantikan file sebelumnya.',
        ya: 'Ya, Unggah',
        jenis: 'simpan'
      }, null);
    }
  });

  // 11. Spinner tombol minimalis
  const setSpinner = (btn) => {
    if (!btn || btn.dataset.loading === '1') return;
    btn.dataset.loading = '1';
    btn.disabled = true;
    const sp = document.createElement('span');
    sp.className = 'btn-spin';
    sp.setAttribute('aria-hidden', 'true');
    btn.prepend(sp);
  };

  // 12. Validasi file wajib inline
  const cekFileWajib = (form) => {
    if (form.dataset.wajib !== '1') return true;
    const inp = qs('input[type="file"]', form);
    if (!inp || (inp.files && inp.files.length > 0)) return true;
    let warn = qs('.file-warn', form);
    if (!warn) {
      warn = document.createElement('small');
      warn.className = 'file-warn';
      warn.textContent = 'Pilih file dokumen terlebih dahulu.';
      inp.after(warn);
    }
    warn.hidden = false;
    inp.focus();
    return false;
  };

  // 13. Pop-up konfirmasi universal (#aksiModal)
  const aksiModal = document.getElementById('aksiModal');
  const aIkon = document.getElementById('aksiIkon');
  const aJudul = document.getElementById('aksiJudul');
  const aPesan = document.getElementById('aksiPesan');
  const aBatal = document.getElementById('aksiBatal');
  const aYa = document.getElementById('aksiYa');
  let aksiForm = null, aksiSubmitter = null;

  const tutupAksi = () => {
    if (aksiModal) aksiModal.hidden = true;
    aksiForm = null;
    aksiSubmitter = null;
  };

  function bukaAksiModal(form, cfg, submitter) {
    if (!aksiModal) { form.submit(); return; }
    aksiForm = form;
    aksiSubmitter = submitter || null;
    const isHapus = cfg.jenis === 'hapus';
    aIkon.className = 'modal-ikon ' + (isHapus ? 'tolak' : 'terima');
    aIkon.innerHTML = isHapus
      ? '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 9v4m0 4h.01M10.3 3.9 2.6 17.2a2 2 0 0 0 1.7 3h15.4a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/></svg>'
      : '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>';
    aJudul.textContent = cfg.judul || 'Konfirmasi tindakan?';
    aPesan.textContent = cfg.pesan || 'Pastikan data yang Anda masukkan sudah benar.';
    aYa.className = isHapus ? 'tolak' : 'terima';
    aYa.textContent = cfg.ya || 'Ya, Lanjutkan';
    aYa.disabled = false;
    delete aYa.dataset.loading;
    aksiModal.hidden = false;
  }

  if (aksiModal) {
    aBatal.addEventListener('click', () => {
      if (aksiForm) {
        const hid = qs('input.file-hidden', aksiForm);
        if (hid) hid.value = '';
      }
      tutupAksi();
    });
    aksiModal.addEventListener('click', (e) => { if (e.target === aksiModal) aBatal.click(); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !aksiModal.hidden) aBatal.click(); });
    aYa.addEventListener('click', () => {
      if (!aksiForm) return;
      const f = aksiForm;
      const s = aksiSubmitter;
      setSpinner(aYa);
      if (s && s.name) {
        const h = document.createElement('input');
        h.type = 'hidden';
        h.name = s.name;
        h.value = s.value;
        f.append(h);
      }
      if (s) setSpinner(s);
      f.dataset.skipKonfirm = '1';
      f.submit();
    });
  }

  document.addEventListener('submit', (e) => {
    const form = e.target;
    if (form.matches('form.search') || form.dataset.skipKonfirm === '1') return;
    if (!cekFileWajib(form)) { e.preventDefault(); return; }
    if (form.dataset.konfirmJudul) {
      e.preventDefault();
      bukaAksiModal(form, {
        judul: form.dataset.konfirmJudul,
        pesan: form.dataset.konfirmPesan,
        ya: form.dataset.konfirmYa,
        jenis: form.dataset.konfirmJenis
      }, e.submitter || null);
    } else if (e.submitter) {
      setSpinner(e.submitter);
    }
  });

  // 14. Pop-up konfirmasi Terima / Tolak (#konfirmModal)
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

    document.addEventListener('click', (e) => {
      const btn = e.target.closest('.status form button.terima, .status form button.tolak');
      if (!btn) return;
      e.preventDefault();
      targetForm = btn.closest('form');
      targetStatus = btn.value;
      const isTerima = targetStatus === 'Diterima';
      const namaDok = targetForm.dataset.nama || 'ini';
      mIkon.className = 'modal-ikon ' + (isTerima ? 'terima' : 'tolak');
      mIkon.innerHTML = isTerima
        ? '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>'
        : '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 9v4m0 4h.01M10.3 3.9 2.6 17.2a2 2 0 0 0 1.7 3h15.4a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/></svg>';
      mJudul.textContent = isTerima ? 'Terima dokumen ini?' : 'Tolak dokumen ini?';
      mPesan.textContent = isTerima
        ? 'Dokumen "' + namaDok + '" akan ditandai sebagai Diterima.'
        : 'Dokumen "' + namaDok + '" akan ditandai sebagai Ditolak. Mohon tuliskan alasannya.';
      mWrap.hidden = isTerima;
      mErr.hidden = true;
      mAlasan.value = qs('input[name="alasan"]', targetForm)?.value || '';
      mYa.className = isTerima ? 'terima' : 'tolak';
      mYa.textContent = isTerima ? 'Ya, Terima' : 'Ya, Tolak';
      mYa.disabled = false;
      delete mYa.dataset.loading;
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
      const inputAlasan = qs('input[name="alasan"]', targetForm);
      if (inputAlasan) inputAlasan.value = mAlasan.value.trim();
      const hidden = document.createElement('input');
      hidden.type = 'hidden';
      hidden.name = 'status';
      hidden.value = targetStatus;
      targetForm.append(hidden);
      setSpinner(mYa);
      targetForm.dataset.skipKonfirm = '1';
      targetForm.submit();
    });

    mBatal.addEventListener('click', tutup);
    modal.addEventListener('click', (e) => { if (e.target === modal) tutup(); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !modal.hidden) tutup(); });
  }

  // 15. Kinerja Matlev: auto-save diam-diam (tanpa pop-up) & update skor langsung
  const formMatlev = document.getElementById('formMatlev');
  if (formMatlev) {
    const levelRe = /^([0-4](\.[0-9]+)?|5(\.0+)?)$/;
    let saveTimer = null;
    const validNilai = (raw) => {
      const s = raw.trim().replace(',', '.');
      return s === '' || levelRe.test(s);
    };
    const simpanDiam = async () => {
      const inputs = qsa('input[name^="level_"]', formMatlev);
      if (inputs.some((el) => !validNilai(el.value))) return;
      try {
        const res = await fetch(location.href, {
          method: 'POST',
          body: new FormData(formMatlev),
          credentials: 'same-origin'
        });
        if (!res.ok) return;
        const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
        const curInduk = qsa('tr.induk td.lv', formMatlev);
        const newInduk = qsa('#formMatlev tr.induk td.lv', doc);
        curInduk.forEach((td, i) => { if (newInduk[i]) td.textContent = newInduk[i].textContent; });
        const curAkhir = qs('tr.akhir td.lv', formMatlev);
        const newAkhir = qs('#formMatlev tr.akhir td.lv', doc);
        if (curAkhir && newAkhir) curAkhir.textContent = newAkhir.textContent;
        const curSum = qsa('.mtv-sum strong');
        const newSum = qsa('.mtv-sum strong', doc);
        curSum.forEach((el, i) => { if (newSum[i]) el.textContent = newSum[i].textContent; });
      } catch {}
    };
    formMatlev.addEventListener('input', (e) => {
      if (!e.target.matches('input[name^="level_"]')) return;
      clearTimeout(saveTimer);
      saveTimer = setTimeout(simpanDiam, 450);
    });
    formMatlev.addEventListener('blur', (e) => {
      if (!e.target.matches('input[name^="level_"]')) return;
      clearTimeout(saveTimer);
      simpanDiam();
    }, true);
    formMatlev.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && e.target.matches('input[name^="level_"]')) {
        e.preventDefault();
        e.target.blur();
      }
    });
  }
})();
