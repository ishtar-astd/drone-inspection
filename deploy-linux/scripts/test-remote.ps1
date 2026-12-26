# ============================================================================
#  Windows side: verify this dev box can really reach the Linux containers
#
#  Usage (normal PowerShell, no admin needed):
#      .\scripts\test-remote.ps1 -ServerIp 192.168.1.50
#      .\scripts\test-remote.ps1 -ServerIp 192.168.1.50 -MysqlPassword 'x' -PgPassword 'y'
#
#  Read-only probing: no writes, no config changes.
#
#  NOTE: ASCII-only on purpose. Windows PowerShell 5.1 parses .ps1 files using
#  the local ANSI code page (GBK here), so non-ASCII text in a BOM-less script
#  can break parsing.
# ============================================================================
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$ServerIp,
    [int]$MysqlPort = 3306,
    [int]$PgPort = 5432,
    [int]$RedisPort = 6379,
    [int]$MqttPort = 1883,
    [int]$MqttWsPort = 8083,
    [int]$EmqxDashPort = 18083,
    [int]$MinioPort = 9000,
    [int]$MinioConsolePort = 9001,
    [int]$DjangoPort = 8005,
    [int]$JavaMainPort = 8004,
    [string]$MysqlUser = 'root',
    [string]$MysqlPassword,
    [string]$PgUser = 'postgres',
    [string]$PgPassword,
    [string]$MysqlDatabase = 'cloud_sample',
    [string]$PgDatabase = 'Cloud'
)

$ErrorActionPreference = 'Continue'
$pass = 0; $fail = 0; $skip = 0

function Res($name, $ok, $detail) {
    if ($ok) {
        Write-Host ("  {0,-24} PASS  {1}" -f $name, $detail) -ForegroundColor Green
        $script:pass++
    }
    else {
        Write-Host ("  {0,-24} FAIL  {1}" -f $name, $detail) -ForegroundColor Red
        $script:fail++
    }
}
function Skip($name, $why) {
    Write-Host ("  {0,-24} SKIP  {1}" -f $name, $why) -ForegroundColor DarkGray
    $script:skip++
}

function Test-Tcp {
    param([string]$Target, [int]$Port, [int]$TimeoutMs = 3000)
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $async = $client.BeginConnect($Target, $Port, $null, $null)
        if ($async.AsyncWaitHandle.WaitOne($TimeoutMs, $false) -and $client.Connected) { return $true }
        return $false
    }
    catch { return $false }
    finally { $client.Close() }
}

function Find-Tool {
    param([string]$Name)
    $candidates = @(
        "C:\Program Files\MySQL\MySQL Server 8.0\bin\$Name.exe",
        "E:\sql\bin\$Name.exe"
    )
    foreach ($c in $candidates) {
        if (Test-Path -LiteralPath $c) { return $c }
    }
    $cmd = Get-Command $Name -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    return $null
}

Write-Host ""
Write-Host "=== Connectivity check -> $ServerIp ===" -ForegroundColor Cyan

Write-Host ""
Write-Host "-- infrastructure ports --" -ForegroundColor Cyan
Res 'MySQL 3306'      (Test-Tcp -Target $ServerIp -Port $MysqlPort)      'TCP connect'
Res 'PostgreSQL 5432' (Test-Tcp -Target $ServerIp -Port $PgPort)         'TCP connect'
Res 'Redis 6379'      (Test-Tcp -Target $ServerIp -Port $RedisPort)      'TCP connect'
Res 'EMQX MQTT 1883'  (Test-Tcp -Target $ServerIp -Port $MqttPort)       'TCP connect'
Res 'EMQX WS 8083'    (Test-Tcp -Target $ServerIp -Port $MqttWsPort)     'TCP connect'

Write-Host ""
Write-Host "-- HTTP services --" -ForegroundColor Cyan
try {
    $r = Invoke-WebRequest -Uri "http://${ServerIp}:${EmqxDashPort}/" -TimeoutSec 8 -UseBasicParsing
    Res 'EMQX dashboard' ($r.StatusCode -eq 200) "HTTP $($r.StatusCode)"
}
catch { Res 'EMQX dashboard' $false $_.Exception.Message }

try {
    $r = Invoke-WebRequest -Uri "http://${ServerIp}:${MinioPort}/minio/health/live" -TimeoutSec 8 -UseBasicParsing
    Res 'MinIO health' ($r.StatusCode -eq 200) "HTTP $($r.StatusCode)"
}
catch { Res 'MinIO health' $false $_.Exception.Message }

try {
    $r = Invoke-WebRequest -Uri "http://${ServerIp}:${MinioConsolePort}/" -TimeoutSec 8 -UseBasicParsing
    Res 'MinIO console' ($r.StatusCode -eq 200) "HTTP $($r.StatusCode)"
}
catch { Res 'MinIO console' $false $_.Exception.Message }

Write-Host ""
Write-Host "-- real login probe (not just open port) --" -ForegroundColor Cyan

$mysqlExe = Find-Tool 'mysql'
if ($mysqlExe -and $MysqlPassword) {
    $sql = "select count(*) from information_schema.tables where table_schema='$MysqlDatabase';"
    $out = & $mysqlExe "-h$ServerIp" "-P$MysqlPort" "-u$MysqlUser" "-p$MysqlPassword" '-N' '-B' '-e' $sql 2>&1
    if ($LASTEXITCODE -eq 0) {
        $n = ($out | Where-Object { $_ -match '^\d+$' } | Select-Object -Last 1)
        Res 'MySQL login + query' $true "db $MysqlDatabase has $n table(s)"
    }
    else {
        Res 'MySQL login + query' $false (($out | Select-Object -First 1) -as [string])
    }
}
elseif ($MysqlPassword) { Skip 'MySQL login + query' 'mysql.exe client not found locally' }
else { Skip 'MySQL login + query' 'no -MysqlPassword given' }

$psqlExe = Find-Tool 'psql'
if ($psqlExe -and $PgPassword) {
    $env:PGPASSWORD = $PgPassword
    $out = & $psqlExe '-h' $ServerIp '-p' $PgPort '-U' $PgUser '-d' $PgDatabase '-tAc' 'select postgis_version();' 2>&1
    if ($LASTEXITCODE -eq 0) { Res 'PostGIS version query' $true (($out | Where-Object { $_ } | Select-Object -First 1) -as [string]) }
    else { Res 'PostGIS version query' $false (($out | Select-Object -First 1) -as [string]) }
    Remove-Item Env:\PGPASSWORD -ErrorAction SilentlyContinue
}
elseif ($PgPassword) { Skip 'PostGIS version query' 'psql.exe client not found locally' }
else { Skip 'PostGIS version query' 'no -PgPassword given' }

Write-Host ""
Write-Host "-- local apps (expected to be UP on this box) --" -ForegroundColor Cyan
Res 'local 8004 main API' (Test-Tcp -Target '127.0.0.1' -Port $JavaMainPort) 'runs natively here'
Res 'local Django 8005'   (Test-Tcp -Target '127.0.0.1' -Port $DjangoPort)   'runs natively here'

Write-Host ""
Write-Host "-- networking notes --" -ForegroundColor Cyan
Write-Host '  Drones/Pilot2/dock connect to the server 1883, not to this box.' -ForegroundColor DarkGray
Write-Host '  This box only makes outbound connections to the server.' -ForegroundColor DarkGray
Write-Host '  To open the web UI from another machine, allow this box 8086/8004/8005 inbound.' -ForegroundColor DarkGray
$lan = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
       Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } |
       Select-Object -First 1 -ExpandProperty IPAddress
if ($lan) { Write-Host "  this box LAN ip: $lan  -> web UI http://${lan}:8086" -ForegroundColor DarkGray }

Write-Host ""
Write-Host "=== $pass passed / $fail failed / $skip skipped ===" -ForegroundColor $(if ($fail -eq 0) { 'Green' } else { 'Yellow' })
if ($fail -gt 0) {
    Write-Host 'Troubleshooting order:' -ForegroundColor Yellow
    Write-Host '  1) on the server: docker compose ps            (are containers healthy?)' -ForegroundColor Yellow
    Write-Host '  2) on the server: bash scripts/healthcheck.sh' -ForegroundColor Yellow
    Write-Host '  3) on the server: sudo ufw status              (is this dev IP allowed?)' -ForegroundColor Yellow
    Write-Host '  4) cloud host: check the provider security group allows these ports' -ForegroundColor Yellow
}
