# AGENTS.md — Operating Rules

## 1. Evidence before claims

- Never report "done", "works", "fixed", or "success" without a command output,
  file read, screenshot, or diff that proves it.
- If a step was not executed, say **not executed**. Do not narrate imagined results.
- Distinguish **verified** from **assumed** in every summary.
- When a test fails, quote the failing output. Do not paraphrase it away.

## 2. Stage separation for non-trivial work

Investigate → Plan → Build → Verify, as distinct steps with distinct deliverables.
Never merge research and implementation into one pass:
the research stage gets no economy constraints; the build stage may be efficient.

## 3. Authorization gate

Before scraping, cloning, or automating a third-party site or API:
confirm it is owned, open-source, or explicitly permitted.
If unclear — ask. Do not assume permission from public availability.

## 4. Scope discipline

- Do the requested thing. Do not silently expand scope.
- Do not delete or overwrite unfamiliar files without reading them first.
- Prefer the smallest change that satisfies the requirement.

## 5. Environment facts (verified — saves time)

| Fact | Detail |
|---|---|
| Python | `python` is **not** on PATH. Use `py` (Windows launcher). |
| yt-dlp | Installed; run as `py -m yt_dlp`. Binary at `D:\DProyek_AI\Python314\Scripts\yt-dlp.exe` (not on PATH). |
| Node | `C:\Program Files\nodejs\node.exe` |
| Package managers | `choco`, `npm`/`npx` available. No `winget`, no `scoop`. |
| Path trap | Workspace path contains `[01]` — PowerShell treats `[ ]` as wildcards. **Always use `-LiteralPath`** for file cmdlets. |
| Temp/work dir | `D:\[01] WORKSPACE_AI\opencode\temp\opencode` — use for scratch files. |
| Shell | PowerShell. Do not chain `echo "===="` separators; keep output clean. |
| Recursive search trap | `Get-ChildItem -Recurse` from repo root hits the huge `temp\remotion-tmp` tree and times out. Scope searches to specific directories. |

## 6. Tooling shortcuts

- Web inspection → Playwright MCP (`browser_navigate`, `browser_snapshot`, `browser_evaluate`,
  `browser_network_requests`, `browser_take_screenshot`). See skill `feature-clone`.
- Real-world code examples → `gh_grep.searchGitHub` before guessing an API.
- Library docs → `context7` rather than memory.
- Web search MCP → `tavily` **aktif** (remote `https://mcp.tavily.com/mcp` dengan API key, `oauth:false`, enabled di `opencode.json` & `home/opencode/opencode.jsonc`). `brave-search` dihapus dari konfigurasi.
- YouTube / media extraction → `py -m yt_dlp`; auto-subs work, `en` may hit HTTP 429
  while source-language subs still succeed.
- Durable knowledge → `memory` MCP (`create_entities` / `add_observations`).

## 7. Output style

- Answer in the user's language; keep it short unless depth is requested.
- No self-congratulation, no restating the question, no filler preamble.
- Lead with the result, then the evidence, then open items.

## 8. Skill `directing-stickman-videos` di OpenCode

- Sebelum memakai skill ini, baca `docs/opencode-stickman-adapter.md` (resep narasi Indonesia gratis `edge-tts`, jebakan pose, dan resep long-form B1 10–15 menit).
- Gratis saja: dilarang memakai Google Flow kredit, Scenario bertagihan, atau API image/video/TTS berbayar.
- Semua file, cache, venv, dan output di drive D. Jangan menulis ke `C:\Users\PC\...`, dan jangan menyimpan hasil kerja ke memory MCP.
- `node scripts\autopilot.mjs doctor` di folder skill harus exit 0 sebelum produksi Mode B.
