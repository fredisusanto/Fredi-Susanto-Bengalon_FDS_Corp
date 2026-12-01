$ErrorActionPreference = 'Stop'

$root       = 'D:\[01] WORKSPACE_AI\opencode'
$newExe     = Join-Path $root 'bin\opencode.exe'
$newHome    = Join-Path $root 'home\opencode'
$oldInstall = 'D:\DProyek_AI\opencode_new'
$oldData    = 'D:\DProyek_AI\opencode'
$oldCache   = 'D:\.cache\opencode'
$oldState   = 'D:\.local\state\opencode'
$oldTmp     = 'D:\TEMP\tmp\opencode'
$oldBinPath = 'D:\DProyek_AI\opencode_new\bin'

Write-Host '=== FINALISASI MIGRASI OPENCODE ===' -ForegroundColor Cyan

if (-not (Test-Path -LiteralPath $newExe)) {
    Write-Host "GAGAL: install baru tidak ditemukan di $newExe" -ForegroundColor Red
    exit 1
}

$procs = Get-Process -Name opencode -ErrorAction SilentlyContinue
if ($procs) {
    Write-Host 'GAGAL: masih ada proses opencode berjalan. Tutup semua opencode dulu, lalu jalankan lagi.' -ForegroundColor Red
    $procs | Select-Object Id, Path | Format-Table -AutoSize
    exit 1
}

Write-Host '1/4 Menyimpan snapshot data v1 terakhir (DB/config) ke backup...' -ForegroundColor Yellow
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$dataBackup = "D:\[01] WORKSPACE_AI\opencode.backup-v1-data-$stamp"
New-Item -ItemType Directory -Path $dataBackup -Force | Out-Null
foreach ($f in @('opencode.db', 'opencode.db-wal', 'opencode.db-shm', 'auth.json', 'opencode.jsonc')) {
    $srcFile = Join-Path $oldData $f
    if (Test-Path -LiteralPath $srcFile) {
        try { Copy-Item -LiteralPath $srcFile -Destination $dataBackup -Force -ErrorAction Stop; Write-Host "   disimpan: $f" }
        catch { Write-Host "   GAGAL simpan: $f -> $($_.Exception.Message)" -ForegroundColor Red }
    }
}
Write-Host "   backup data v1: $dataBackup"

Write-Host '2/4 Menghapus install & data lama...' -ForegroundColor Yellow
foreach ($p in @($oldInstall, $oldData, $oldCache, $oldState, $oldTmp)) {
    if (Test-Path -LiteralPath $p) {
        try { Remove-Item -LiteralPath $p -Recurse -Force -ErrorAction Stop; Write-Host "   dihapus: $p" }
        catch { Write-Host "   GAGAL hapus: $p -> $($_.Exception.Message)" -ForegroundColor Red }
    }
}

Write-Host '3/4 Memperbarui PATH pengguna...' -ForegroundColor Yellow
$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
if ([string]::IsNullOrEmpty($userPath)) { $userPath = '' }
$seen = New-Object 'System.Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase)
$final = New-Object 'System.Collections.Generic.List[string]'
if ($seen.Add($root)) { [void]$final.Add($root) }
foreach ($p in ($userPath -split ';')) {
    if ([string]::IsNullOrWhiteSpace($p)) { continue }
    if ($p.TrimEnd('\') -ieq $oldBinPath.TrimEnd('\')) { continue }
    if ($seen.Add($p.TrimEnd('\'))) { [void]$final.Add($p) }
}
[Environment]::SetEnvironmentVariable('Path', ($final -join ';'), 'User')

Write-Host '4/4 Selesai.' -ForegroundColor Green
Write-Host ''
Write-Host "opencode tunggal sekarang di: $root" -ForegroundColor Green
Write-Host 'Tutup jendela ini, buka terminal BARU, lalu jalankan: opencode' -ForegroundColor Green
