# Petunjuk untuk Krisna: redesign UI ARECA tool

Isi zip ini adalah bahan untuk merombak tampilan `areca-tool`. Logika, data, dan angka tidak berubah. Yang berubah cuma tampilannya, supaya layak dilihat juri.

## Isi zip

| File / folder | Isinya |
|---|---|
| `START_HERE.md` | Petunjuk ini |
| `PROMPT.md` | Prompt yang tinggal kamu paste ke Claude Code |
| `UI_BLUEPRINT.md` | Spesifikasi lengkap: token, layout, komponen, isi tiap tab, aturan chart, test, checklist |
| `screens/*.png` | Target visual: Pricing, Reserving, Reinsurance, Method (1440 px), Pricing di HP (390 px), komponen dan state |
| `mockups/*.html` | Layar yang sama dalam HTML statis. Buka di browser untuk lihat ukuran dan warna persisnya |
| `drop-in/tokens.css` | Pengganti `web/src/styles/tokens.css` |

## Langkah

1. **Update repo kamu dulu.**
   ```bash
   cd areca-tool
   git pull
   ```
2. **Copy folder ini ke repo** sebagai `docs/redesign/` (isi zip ditaruh langsung di situ, jadi ada `docs/redesign/UI_BLUEPRINT.md`, `docs/redesign/screens/`, dan seterusnya).
   ```bash
   mkdir -p docs/redesign
   unzip ~/Downloads/ARECA_ui_redesign.zip -d /tmp/areca_ui
   cp -r /tmp/areca_ui/ARECA_ui_redesign/* docs/redesign/
   git add docs/redesign && git commit -m "docs: UI redesign blueprint"
   ```
3. **Buka Claude Code di root repo** (`areca-tool/`), lalu paste seluruh isi `PROMPT.md`, terus enter.
   - Kalau Claude Code minta izin install package, izinkan hanya tiga package `@fontsource/ibm-plex-*`.
   - Kalau download browser Playwright diblokir, set `PW_CHROME_PATH` ke Chrome lokal (seperti sebelumnya).
4. **Biarkan dia jalan sampai selesai.** Dia commit tiap langkah (`ui: ...`), lalu push ke `main`. CI akan deploy ke GitHub Pages.
5. **Cek hasilnya sendiri** sebelum lapor:
   - Buka https://krisnaananta77-ops.github.io/areca-tool/ di jendela incognito.
   - Bandingkan tiap tab dengan `screens/*.png`.
   - Coba ganti *e* ke 25%. Premium harus jadi USD 43,680, dan di tab Reinsurance harus muncul "over appetite".
   - Buka di HP. Tidak boleh ada label yang terpotong.
6. **Kirim ke Yor:**
   - File `docs/redesign/REPORT_REDESIGN.md` (Claude Code yang bikin).
   - Folder `docs/redesign/screens-after/`.
   - Link live.

## Yang perlu kamu tanyakan ke Yor

- **Link PDF paper** (link file Google Drive, bukan folder). Ini untuk tombol "Read the paper". Kalau belum ada, tombolnya sementara bertuliskan "Paper and files ↗" ke folder Drive.

## Kalau ada masalah

- **Test unit atau pipeline gagal:** jangan diubah testnya. Artinya ada logika yang ikut berubah. Suruh Claude Code revert perubahan di file itu.
- **Angka beda dari paper** (penanda ✓ jadi Δ di setting default): sama, itu bug. Laporkan file dan angkanya.
- **Waktu mepet:** urutan prioritasnya Pricing → Reinsurance → Reserving → Method → HP. Content fixes no. 1 sampai 3 di blueprint section 9 wajib.
- **Butuh prompt lanjutan:** kirim isi `REPORT_REDESIGN.md` dan screenshot ke Yor. Kami siapkan satu prompt follow-up dari situ.
