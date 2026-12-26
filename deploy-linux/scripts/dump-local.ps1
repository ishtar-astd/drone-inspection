# ============================================================================
#  Step 1 of the data migration - run this ON THE WINDOWS DEV BOX
#
#  Dumps MySQL (cloud_sample) and PostgreSQL (Cloud, with PostGIS) into ./migration
#  so they can be copied to the Linux server and imported.
#
#  Usage:
#      powershell -ExecutionPolicy Bypass -File .\scripts\dump-local.ps1
#      Set MYSQL_ROOT_PASSWORD and PG_PASSWORD before running locally.
#
#  Everything is read-only: it only writes .sql files into .\migration.
# ============================================================================
[CmdletBinding()]
param(
    [string]$MySqlDump  = 'C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqldump.exe',
    [string]$MySqlExe   = 'C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe',
    [string]$PgDump     = 'E:\sql\bin\pg_dump.exe',
    [string]$MySqlHost  = '127.0.0.1',
    [int]$MySqlPort     = 3306,
    [string]$MySqlUser  = 'root',
    [string]$MySqlPassword = $env:MYSQL_ROOT_PASSWORD,
    [string]$MySqlDatabase = 'cloud_sample',
    [string]$PgHost     = '127.0.0.1',
    [int]$PgPort        = 5432,
    [string]$PgUser     = 'postgres',
    [string]$PgPassword = $env:PG_PASSWORD,
    [string]$PgDatabase = 'Cloud'
)
$localFile = Join-Path $PSScriptRoot 'database.local.json'
if (Test-Path -LiteralPath $localFile) {
    $localDb = Get-Content -Raw -LiteralPath $localFile | ConvertFrom-Json
    if (!$MySqlPassword) { $MySqlPassword = $localDb.MySqlPassword }
    if (!$PgPassword) { $PgPassword = $localDb.PgPassword }
}
if (!$MySqlPassword -or !$PgPassword) { throw 'Configure MYSQL_ROOT_PASSWORD and PG_PASSWORD.' }


$ErrorActionPreference = 'Stop'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'

# Walk up to the folder that contains start-all.ps1 so the dumps always land in
# <project>\deploy-linux\migration regardless of where this script is launched from.
function Find-ProjectRoot {
    $d = $PSScriptRoot
    for ($i = 0; $i -lt 5 -and $d; $i++) {
        if (Test-Path -LiteralPath (Join-Path $d 'start-all.ps1')) { return $d }
        $parent = Split-Path -Parent $d
        if (-not $parent -or $parent -eq $d) { break }
        $d = $parent
    }
    return $null
}

$root = Find-ProjectRoot
if (-not $root) { throw "cannot locate project root from $PSScriptRoot" }

# prefer <root>\deploy-linux\migration when the deploy package is nested there
$deployDir = if (Test-Path -LiteralPath (Join-Path $root 'deploy-linux\docker-compose.yml')) {
    Join-Path $root 'deploy-linux'
} else {
    $root
}
$outDir = Join-Path $deployDir 'migration'
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

function Write-Head($t) { Write-Host "`n=== $t ===" -ForegroundColor Cyan }
function Write-Ok($t)   { Write-Host "  [OK]   $t" -ForegroundColor Green }
function Write-Bad($t)  { Write-Host "  [FAIL] $t" -ForegroundColor Red }

Write-Head 'MySQL dump (schema + data)'
if (-not (Test-Path -LiteralPath $MySqlDump)) { throw "mysqldump not found: $MySqlDump" }
$myOut = Join-Path $outDir "$MySqlDatabase-$stamp.sql"
$myErr = Join-Path $outDir "$MySqlDatabase-$stamp.err.txt"

# --single-transaction: consistent snapshot without locking; --routines/--events
# in case the DJI backend or Django stored anything there.
$myArgs = @(
    "--host=$MySqlHost", "--port=$MySqlPort", "--user=$MySqlUser",
    "--password=$MySqlPassword",
    '--single-transaction', '--routines', '--events', '--triggers',
    '--default-character-set=utf8mb4', '--set-gtid-purged=OFF',
    '--databases', $MySqlDatabase
)
$p = Start-Process -FilePath $MySqlDump -ArgumentList $myArgs -NoNewWindow -Wait -PassThru `
        -RedirectStandardOutput $myOut -RedirectStandardError $myErr
if ($p.ExitCode -ne 0) {
    Write-Bad "mysqldump exit code $($p.ExitCode); see $myErr"
    Get-Content -LiteralPath $myErr -ErrorAction SilentlyContinue | Select-Object -First 5 | ForEach-Object { "     $_" }
}
else {
    $mb = [math]::Round((Get-Item $myOut).Length / 1MB, 2)
    Write-Ok "wrote $myOut ($mb MB)"
    if ((Get-Item $myErr).Length -gt 0) { Write-Host '  (stderr notes:)' -ForegroundColor DarkGray; Get-Content $myErr | Select-Object -First 3 | ForEach-Object { "     $_" } }
    Remove-Item -LiteralPath $myErr -Force -ErrorAction SilentlyContinue
}

Write-Head 'PostgreSQL dump (schema + data, plain SQL)'
if (-not (Test-Path -LiteralPath $PgDump)) { throw "pg_dump not found: $PgDump" }
$pgOut = Join-Path $outDir "$PgDatabase-$stamp.sql"
$pgErr = Join-Path $outDir "$PgDatabase-$stamp.err.txt"

$env:PGPASSWORD = $PgPassword
try {
    # --no-owner/--no-privileges so it restores cleanly into the container's
    # postgres user; spatial_ref_sys rows are included, which is what we want.
    $pgArgs = @(
        "--host=$PgHost", "--port=$PgPort", "--username=$PgUser",
        '--no-owner', '--no-privileges', '--clean', '--if-exists',
        '--format=plain', "--file=$pgOut", $PgDatabase
    )
    $p2 = Start-Process -FilePath $PgDump -ArgumentList $pgArgs -NoNewWindow -Wait -PassThru `
            -RedirectStandardError $pgErr
    if ($p2.ExitCode -ne 0) {
        Write-Bad "pg_dump exit code $($p2.ExitCode)"
        Get-Content -LiteralPath $pgErr -ErrorAction SilentlyContinue | Select-Object -First 8 | ForEach-Object { "     $_" }
    }
    else {
        $mb = [math]::Round((Get-Item $pgOut).Length / 1MB, 2)
        Write-Ok "wrote $pgOut ($mb MB)"
        Remove-Item -LiteralPath $pgErr -Force -ErrorAction SilentlyContinue
    }
}
finally { Remove-Item Env:\PGPASSWORD -ErrorAction SilentlyContinue }

Write-Head 'What to carry to the server'
Write-Host "  dump directory: $outDir"
Get-ChildItem -LiteralPath $outDir -Filter *.sql | ForEach-Object { "    {0}  ({1} MB)" -f $_.Name, [math]::Round($_.Length / 1MB, 2) }
Write-Host ''
Write-Host '  Copy them over with scp (from this box):' -ForegroundColor Cyan
Write-Host '    scp "E:\drone inspection\deploy-linux\migration\*.sql" root@<SERVER_IP>:/opt/drone-inspection/migration/'
Write-Host '  then on the server:'
Write-Host '    bash scripts/restore-on-server.sh'
