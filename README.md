# Fredi Susanto Bengalon FDS Corp

> **Pencipta / Creator:** Fredi susanto, Bengalon, Kutai Timur  
> Referensi ini sengaja dibuat agar tetap dapat dipakai, dikembangkan, dan di-fork oleh siapa pun — **dengan atribusi pencipta yang tidak hilang**.

Workspace AI/otomasi yang rapi, dokumentatif, dan lintas alat. Tidak terkunci pada satu aplikasi.

## Kompatibilitas

| Alat | Cara pakai |
|---|---|
| **OpenCode** | Buka folder ini sebagai workspace. `AGENTS.md` dan `opencode.json` sudah menjadi titik masuk. |
| **Hermes Agent** | Gunakan folder ini sebagai workspace. Muat `AGENTS.md` sebagai aturan kerja; rujuk `docs/` dan `scripts/`. |
| **Terminal / Agent lain** (Claude Code, Codex, Cursor, Aider, CLI) | Adaptasi `AGENTS.md` ke format aturan alat Anda (`CLAUDE.md`, `.cursorrules`, system prompt, dsb.), lalu gunakan `docs/` dan `scripts/` sebagai referensi. |

## Struktur repositori

```text
.
├── AGENTS.md                 # Aturan kerja, evidence, scope, environment
├── README.md                 # Dokumen ini
├── LICENSE                   # MIT + atribusi pencipta
├── opencode.json             # Konfigurasi OpenCode (sesuaikan lokal)
├── skills-lock.json          # Lock skill
├── assets/                   # Aset gambar kecil
├── config/                   # Konfigurasi pendukung
├── docs/                     # Dokumentasi & adapter
│   ├── opencode-stickman-adapter.md
│   ├── FACEBOOK_PLAN.md
│   └── daftar_100_tokoh.md
└── scripts/                  # Skrip bantu / utilitas
    ├── stickman_b1_longform_build.py
    ├── opencode.cmd
    ├── finish-migration.cmd
    └── finish-migration.ps1
```

> Folder runtime besar seperti `temp/`, `output/`, `skills/`, `node_modules/`, dan venv sengaja diabaikan oleh `.gitignore` agar repo tetap bersih.

## Sorotan

- **Adapter stickman video gratis/lokal** — `docs/opencode-stickman-adapter.md`: resep narasi Indonesia `edge-tts`, jebakan pose, dan long-form B1 10–15 menit (terverifikasi).
- **Builder long-form B1** — `scripts/stickman_b1_longform_build.py`: bangun `project.json` dari `words.json` + `narration.wav`.

## Atribusi (wajib dipertahankan)

**Pencipta:** Fredi susanto, Bengalon, Kutai Timur.

Jika Anda fork, memodifikasi, atau mendistribusikan karya turunan, tetap cantumkan atribusi ini di README/NOTICE/copyright agar referensi pencipta tidak hilang.

## Lisensi

MIT License — lihat [LICENSE](./LICENSE). Hak cipta © 2026 Fredi susanto, Bengalon, Kutai Timur.