# Adapter OpenCode untuk `directing-stickman-videos`

Tujuan: menjalankan skill ini di OpenCode **tanpa biaya** dan **tanpa menulis ke drive C**.
File ini adalah lapisan penunjuk; isi SKILL.md upstream tidak diubah.

## Aturan keras

1. **Gratis saja.** Jangan pakai Google Flow (kredit), Scenario (tagihan/`task_id`), API image/video berbayar, atau layanan TTS berbayar. Jangan minta login atau kredit kepada pengguna.
2. **D drive saja.** Semua proyek, output, `node_modules`, venv, cache, dan file sementara harus di bawah `D:\[01] WORKSPACE_AI\opencode\...`. Jangan menulis ke `C:\Users\PC\...`. Jangan menyimpan hasil kerja ke memory MCP.
3. **Buktikan dulu.** Jalankan `node scripts\autopilot.mjs doctor` di folder skill; harus exit 0 sebelum produksi Mode B.

Folder skill: `D:\[01] WORKSPACE_AI\opencode\skills\directing-stickman-videos`

## Pemetaan tool

| Kebutuhan skill | Pengganti di OpenCode (gratis) |
|---|---|
| Built-in browser / Google Flow | Playwright MCP: `browser_navigate`, `browser_snapshot`, `browser_evaluate`, `browser_take_screenshot`, `browser_network_requests`. Hanya untuk halaman yang sudah bisa diakses pengguna; jangan pernah menyentuh alur pembayaran atau menghabiskan kredit. |
| Gambar / aset | Gambar oleh kode lewat skrip skill (`@napi-rs/canvas`, `sharp`, Pillow). Jangan image generator berbayar. |
| Klip video | Renderer lokal skill (`autopilot-render.mjs`, skrip B*/A6). Jangan model video berbayar. |
| Narasi / SFX | Pustaka audio bawaan skill. Suara Indonesia pria yang terverifikasi: `edge-tts` voice `id-ID-ArdiNeural` (gratis, butuh jaringan, tanpa API key). Fallback offline: Windows SAPI `Microsoft David Desktop` (en-US). Jangan diam-diam mengganti voice yang sudah disetujui. |
| Eksekusi skrip | Shell OpenCode (PowerShell), `node` dan `py`. |

## Alur yang disarankan

- **Mode A · Model Engine**: hasilkan storyboard + prompt per adegan + panduan referensi/suara. Itu titik selesai yang sah — tidak wajib menyambung ke generator/video berbayar.
- **Mode B · Code Engine**: jalankan `node scripts\autopilot.mjs workflow --style Bn --ratio 16:9|9:16`, lalu ikuti worklist yang dikembalikan skill. Render dan QA lokal.
- **B8 saja** (opsional): buat venv di D dan pasang dependensi Python:

```powershell
$venv='D:\[01] WORKSPACE_AI\opencode\temp\opencode\venv-stickman-b8'
$skill='D:\[01] WORKSPACE_AI\opencode\skills\directing-stickman-videos'
py -m venv $venv
& "$venv\Scripts\python.exe" -m pip install -r "$skill\scripts\requirements-b8.txt"
```

Catatan: `requirements-b8.txt` diuji pada Python 3.9.6; PC ini memakai 3.14.3, jadi cek kompatibilitas wheel saat install (Pillow 11.3.0 / numpy 2.0.2 / scipy 1.13.1).

## Verifikasi

```powershell
$skill='D:\[01] WORKSPACE_AI\opencode\skills\directing-stickman-videos'
Set-Location -LiteralPath $skill
node scripts\autopilot.mjs doctor   # exit 0 = siap
```

Status terverifikasi: `node ✓ ffmpeg ✓ ffprobe ✓ canvas ✓ sharp ✓ fonts ✓ b4_hook_font ✓`, `doctor` exit 0. Render MP4 B1 nyata sudah berhasil dan lolos `accept-visual`. Alur Playwright untuk Google Flow **belum** diuji; jangan klaim otomasi browser berhasil sebelum ada bukti.

## Resep gratis bahasa Indonesia (terverifikasi 2026-12-02)

Pakai ini untuk video pendek B1 berbahasa Indonesia dengan suara pria alami.

1. **Pasang edge-tts di venv D** (sudah ada di `D:\[01] WORKSPACE_AI\opencode\temp\opencode\venv-stickman`):

```powershell
$venv='D:\[01] WORKSPACE_AI\opencode\temp\opencode\venv-stickman'
py -m venv $venv
$env:PIP_CACHE_DIR='D:\TEMP\pip-cache'
& "$venv\Scripts\python.exe" -m pip install edge-tts
& "$venv\Scripts\python.exe" -m edge_tts --list-voices | Select-String 'id-ID'
# id-ID-ArdiNeural = Male, id-ID-GadisNeural = Female
```

2. **Buat narasi + timing asli** — jangan mengarang waktu subtitle:

```powershell
$p='<PROJECT_DIR>'
& "$venv\Scripts\python.exe" -m edge_tts --voice id-ID-ArdiNeural --rate='+25%' `
  --text 'Satu ide. Lima detik. Semua gratis.' `
  --write-media "$p\narration_id.mp3" --write-subtitles "$p\words_id.vtt"
ffmpeg -y -i "$p\narration_id.mp3" -ar 22050 -ac 1 "$p\narration.wav"
```

`words_id.vtt` memberi waktu per frasa; tambahkan `voice.lead`/`tail` ke waktu subtitle. `+25%` membuat narasi ~4,44 dtk, sehingga total ~4,94 dtk dengan lead 0,15 + tail 0,35.

3. **Jebakan pose (penting):** jangan menumpuk `alpha: 0` dari pose lama dan `alpha: 0` pose baru pada waktu yang sama — itu menghasilkan **frame karakter kosong**. Pakai hard cut: pose lama `to: T`, pose baru `from: T` tanpa keys alpha. Verifikasi frame sebelum/sesudah setiap switch.

4. **Teks Indonesia:** periksa PNG hasil decode; pastikan tidak ada kotak glyph hilang. B1 memakai Caveat/Noto Sans; glyph dasar Indonesia didukung, tapi tetap buktikan dengan frame aktual.

5. **Gate yang bisa lolos gratis:** `doctor` → `validate` → `preview` → review independen → `approve` → `render` → review film → `accept-visual`. Review independen boleh agen (reviewer.id berbeda dari author_id). Capability `sample_target` hanya boleh bila semua check benar-benar `pass`; kalau ada keterbatasan nyata, pakai `limited` dan terima `best_effort_limited`.

6. **Gate yang tidak bisa dipalsukan:** `b-delivery-completeness` mensyaratkan deklarasi **human listening** dan plan SFX bersumber file. Agen tidak bisa mendengar; SFX prosedural bukan file. Jangan mengisi `true` tanpa bukti — laporkan gate ini sebagai pending, atau minta pengguna mendengarkan dan ganti SFX ke file CC0 lokal bila kwitansi lengkap diinginkan.

Contoh proyek kerja pendek: `D:\[01] WORKSPACE_AI\opencode\temp\opencode\stickman-5s\project.json` (B1, 16:9, narasi Indonesia, 3 shot, hard-cut pose). Hasil akhir: `D:\[01] WORKSPACE_AI\opencode\output\stickman-5s-preview.mp4`.

## Resep long-form B1 10–15 menit (terverifikasi 2026-12-02)

Contoh terverifikasi: “Jatuhnya Kekaisaran Romawi Barat”, 794,2 dtk, 27 shot, 527 caption, 1280×720, edge-tts `id-ID-ArdiNeural` rate +15%, render `EXIT 0`. Proyek: `D:\[01] WORKSPACE_AI\opencode\temp\opencode\stickman-histori-13m\`. Hasil: `D:\[01] WORKSPACE_AI\opencode\output\stickman-sejarah-romawi-barat-13m.mp4`.

### Alur
1. **Naskah**: target ~145 kata/menit; 13 menit ≈ 1.900 kata. Tulis fakta umum yang bisa dicek; hindari klaim viral.
2. **Narasi**: generate sekali dengan `edge_tts.Communicate(..., boundary='WordBoundary')` untuk dapat audio + timing kata asli. Rate `+0%` lebih natural tapi panjang; `+15%` mendekati 13 menit. Konversi ke WAV 22050 Hz mono untuk pipeline.
3. **Caption**: kelompokkan dari word boundaries; **satu baris**, aman ≤ 38 karakter. Jangan sisipkan `\n`. Pastikan tidak overlap.
4. **Shot**: pecah ~25–35 dtk/shot. Beri `id` layer unik di seluruh proyek (mis. `prop-s12`). Prop harus bergerak kontinu (key drift sampai mendekati akhir shot) atau validator B1 menolak: “principal picture inactive for over 2.5s; cuts and caption changes do not count as motion”.
5. **Pose**: hard cut `to`/`from` tanpa alpha-fade silang (hindari frame karakter kosong). Cut tidak dihitung sebagai motion.
6. **Audio**: ambience loop gain kecil nonzero, `end` < `shot end - 0.001`. SFX pakai file CC0 berlisensi (bukan procedural) bila ingin completeness gate. Pilih musik yang cocok mood; “Carefree” ceria kurang pas untuk sejarah tragis.
7. **Project**: sertakan `duration` = end shot terakhir. Setelah preview/evidence dibuat, **jangan ubah project**; perubahan membuat binding stale. Jika harus ubah, rebuild preview dan ulang review.
8. **Preview vs render**: `preview` bisa menghasilkan preview terbatas (contoh 20 dtk). `render` penuh butuh preview yang sudah di-approve. `approve` memakai project scoped ke `preview_seconds` dari report.
9. **Review**: untuk approve B1, isi `review-template.json` dengan binding dari template baru, observasi konkret ber-time/evidence_ids, dan jalankan `approve --visual-review ... --note ...`. Jangan fabrikasi human listening.

### Gotchas nyata yang ditemukan
- `Motion diagnostics require unique layer ids across the project` — duplikat id prop saat siklus.
- `B1 principal picture inactive for over 2.5s` — prop hanya bergerak 1,5 dtk lalu diam.
- `B captions allow at most one line` — caption terlalu panjang/wrap.
- `B1 requires a subtle continuous ambience bed...` — ambience end melebihi range.
- `Full production requires user-approved preview` — pakai `render` sebelum `approve`.
- `stale evidence, current video, project or plan binding` — project diubah setelah evidence.
- `each review check needs concrete timed observations` — baseline_comparisons butuh `observations[]`, bukan `detail` saja.

### Keterbatasan kualitas (jujur)
- B1 template 13 menit cenderung repetitif; tambah kartu bab/timeline/peta/tanggal besar untuk retensi.
- Audio 22050 Hz mono cukup untuk draft; bukan kualitas produksi final.
- Gate `b-delivery-completeness` tetap butuh konfirmasi pendengaran manusia.
