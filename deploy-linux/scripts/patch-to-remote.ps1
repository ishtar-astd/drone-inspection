# ============================================================================
#  Windows side: repoint the three apps from localhost to the Linux server
#
#  Run in a normal (non-admin) Windows PowerShell:
#      cd "E:\drone inspection\deploy-linux"
#      .\scripts\patch-to-remote.ps1 -ServerIp 192.168.1.50 -DryRun   # preview
#      .\scripts\patch-to-remote.ps1 -ServerIp 192.168.1.50           # apply
#      .\scripts\patch-to-remote.ps1 -Revert                          # restore
#
#  Files touched (all under E:\drone inspection):
#      new-cloud-back-new\sample\src\main\resources\application.yml
#          -> MySQL / Redis / MQTT / MinIO endpoint / RTMP
#      postgre-back-master\src\main\resources\application.properties
#          -> PostgreSQL host
#      DJI_yolo\DJI_yolo\settings.py
#          -> MySQL host, CSRF_TRUSTED_ORIGINS
#      pilot-cloud-master\src\api\detectedForCampus\axios.ts
#      pilot-cloud-master\src\api\detectedForCampus\detectedAPI.ts
#          -> Django address hard-coded to the old machine 172.22.133.133
#
#  NOT touched: pilot-cloud-master\vite.config.ts. The Java/Django/Vite apps
#  still run on this Windows box, so ipConfig.ip stays 127.0.0.1 and the
#  Vite proxy keeps pointing at the local 8004 / 6789.
#
#  NOTE: this file is deliberately ASCII-only. Windows PowerShell 5.1 reads
#  .ps1 files using the local ANSI code page (GBK on this machine), so a
#  UTF-8 without BOM script containing Chinese text fails to parse.
# ============================================================================
[CmdletBinding(DefaultParameterSetName = 'Patch')]
param(
    [Parameter(Mandatory = $true, ParameterSetName = 'Patch')]
    [string]$ServerIp,

    [Parameter(ParameterSetName = 'Patch')]
    [int]$DjangoPort = 8005,

    [Parameter(ParameterSetName = 'Patch')]
    [switch]$DryRun,

    [Parameter(Mandatory = $true, ParameterSetName = 'Revert')]
    [switch]$Revert
)

$ErrorActionPreference = 'Stop'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'

# Locate the project root (the folder holding start-all.ps1) by walking up from
# this script. This works whether the scripts sit in <root>\scripts\ or in a
# nested <root>\deploy-linux\scripts\.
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

function Write-Head($t) { Write-Host "`n=== $t ===" -ForegroundColor Cyan }
function Write-Ok($t)   { Write-Host "  [OK]   $t" -ForegroundColor Green }
function Write-Chg($t)  { Write-Host "  [CHG]  $t" -ForegroundColor Yellow }
function Write-Skip($t) { Write-Host "  [SKIP] $t" -ForegroundColor DarkGray }
function Write-Bad($t)  { Write-Host "  [FAIL] $t" -ForegroundColor Red }

# ------------------------------------------------------------------ revert
if ($Revert) {
    Write-Head 'Restore from backups'
    $n = 0
    Get-ChildItem -Path $root -Recurse -File -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match '\.bak-\d{8}-\d{6}$' } |
        ForEach-Object {
            $target = $_.FullName -replace '\.bak-\d{8}-\d{6}$', ''
            Copy-Item -LiteralPath $_.FullName -Destination $target -Force
            Write-Ok ("restored " + $target.Substring($root.Length + 1))
            $n++
        }
    if ($n -eq 0) { Write-Skip 'no backup files found' } else { Write-Ok "$n file(s) restored" }
    exit 0
}

# --------------------------------------------------------------- preflight
if ($ServerIp -notmatch '^\d{1,3}(\.\d{1,3}){3}$' -and $ServerIp -notmatch '^[a-zA-Z0-9.-]+$') {
    throw "bad ServerIp: $ServerIp"
}
if ($ServerIp -eq '127.0.0.1' -or $ServerIp -eq 'localhost') {
    throw "ServerIp is $ServerIp - that is still this machine, nothing to repoint"
}
if (-not $root) {
    throw "cannot locate the project root (no start-all.ps1 in the parent folders of $PSScriptRoot)"
}

if (Get-NetTCPConnection -LocalPort 8004 -State Listen -ErrorAction SilentlyContinue) {
    Write-Host "  [WARN] port 8004 is in use - stop the apps first: .\start-all.ps1 -Stop" -ForegroundColor Yellow
}

Write-Head "Target server $ServerIp (DryRun=$DryRun)"
Write-Host "  project root: $root"

# ------------------------------------------------------------------- plan
# Global = $true  -> RegexOptions.Multiline ('^' matches at line starts)
# Global = $false -> plain match, first occurrence only
$plan = @(
    @{
        File = 'new-cloud-back-new\sample\src\main\resources\application.yml'
        Rules = @(
            @{ Name = 'MySQL url';       Pattern = 'jdbc:mysql://[^/:]+:3306'; Replace = "jdbc:mysql://${ServerIp}:3306"; Global = $true }
            @{ Name = 'Redis host';      Pattern = '(?m)^  redis:\r?\n    host: *\S+'; Replace = "  redis:`r`n    host: $ServerIp"; Global = $true }
            @{ Name = 'MQTT host BASIC'; Pattern = '(?s)(BASIC:.*?host: *)\S+'; Replace = "`${1}$ServerIp"; Global = $true }
            @{ Name = 'MQTT host DRC';   Pattern = '(?s)(DRC:.*?host: *)\S+';   Replace = "`${1}$ServerIp"; Global = $true }
            @{ Name = 'MinIO endpoint';  Pattern = '(?m)^( *)endpoint: *https?://\S+'; Replace = "`${1}endpoint: http://${ServerIp}:9000"; Global = $true }
            @{ Name = 'RTMP url';        Pattern = 'rtmp://[^/]+:1935'; Replace = "rtmp://${ServerIp}:1935"; Global = $true }
        )
    },
    @{
        File = 'postgre-back-master\src\main\resources\application.properties'
        Rules = @(
            @{ Name = 'PostgreSQL url'; Pattern = 'jdbc:postgresql://[^/:]+:5432'; Replace = "jdbc:postgresql://${ServerIp}:5432"; Global = $true }
        )
    },
    @{
        File = 'DJI_yolo\DJI_yolo\settings.py'
        Rules = @(
            @{ Name = 'MySQL HOST';      Pattern = "(?m)^(\s*'HOST':\s*')[^']*(')"; Replace = "`${1}$ServerIp`${2}"; Global = $true }
            @{ Name = 'CSRF whitelist';  Pattern = "(?m)^(\s*'http://127\.0\.0\.1:8086',)"; Replace = "`${1}`r`n    'http://${ServerIp}:8086',"; Global = $false }
        )
    },
    @{
        File = 'pilot-cloud-master\src\api\detectedForCampus\axios.ts'
        Rules = @(
            @{ Name = 'Django baseURL'; Pattern = 'https?://[^"'']+:\d+'; Replace = "http://${ServerIp}:${DjangoPort}"; Global = $true }
        )
    },
    @{
        File = 'pilot-cloud-master\src\api\detectedForCampus\detectedAPI.ts'
        Rules = @(
            @{ Name = 'Django url'; Pattern = 'https?://[^"'']+:\d+'; Replace = "http://${ServerIp}:${DjangoPort}"; Global = $true }
        )
    }
)

# ------------------------------------------------------------------- apply
$totalChanged = 0
foreach ($entry in $plan) {
    $path = Join-Path $root $entry.File
    Write-Head $entry.File

    if (-not (Test-Path -LiteralPath $path)) { Write-Bad 'file not found, skipped'; continue }

    $original = Get-Content -LiteralPath $path -Raw -Encoding UTF8
    $updated  = $original

    foreach ($rule in $entry.Rules) {
        $opts = [System.Text.RegularExpressions.RegexOptions]::None
        if ($rule.Global) { $opts = [System.Text.RegularExpressions.RegexOptions]::Multiline }
        $rx = New-Object System.Text.RegularExpressions.Regex($rule.Pattern, $opts)

        $hits = $rx.Matches($updated)
        if ($hits.Count -eq 0) { Write-Skip "$($rule.Name): no match (already correct?)"; continue }

        $replaced = $rx.Replace($updated, $rule.Replace)
        if ($replaced -eq $updated) { Write-Skip "$($rule.Name): already points at $ServerIp"; continue }

        $updated = $replaced
        Write-Chg "$($rule.Name): $($hits.Count) occurrence(s)"
    }

    if ($updated -eq $original) { Write-Skip 'no change'; continue }

    if ($DryRun) {
        Write-Host '  --- preview (only the real changes) ---' -ForegroundColor DarkCyan
        $a = @($original -split "`r?`n")
        $b = @($updated  -split "`r?`n")

        # Line diff via LCS: walks both sides and prints only lines that really
        # differ. Comparing line-by-line by index would show a cascade of false
        # changes whenever a rule inserts or removes a line.
        # On very large files (>2500 lines) fall back to a bounded window scan.
        $la = $a.Count; $lb = $b.Count
        $i = 0; $j = 0; $shown = 0

        if ($la -le 2500 -and $lb -le 2500) {
            # 2D indexing through GetValue/SetValue: PowerShell mis-parses $dp[$i,$j].
            $dp = New-Object 'int[,]' ($la + 1), ($lb + 1)
            for ($x = $la - 1; $x -ge 0; $x--) {
                for ($y = $lb - 1; $y -ge 0; $y--) {
                    if ($a[$x] -ceq $b[$y]) { $v = $dp.GetValue($x + 1, $y + 1) + 1 }
                    else {
                        $p = $dp.GetValue($x + 1, $y)
                        $q = $dp.GetValue($x, $y + 1)
                        $v = if ($p -ge $q) { $p } else { $q }
                    }
                    $dp.SetValue($v, $x, $y)
                }
            }
            while ($i -lt $la -and $j -lt $lb) {
                if ($a[$i] -ceq $b[$j]) { $i++; $j++ }
                elseif ($dp.GetValue($i + 1, $j) -ge $dp.GetValue($i, $j + 1)) {
                    Write-Host ("    - {0}" -f $a[$i].TrimEnd()) -ForegroundColor Red
                    $i++; $shown++
                }
                else {
                    Write-Host ("    + {0}" -f $b[$j].TrimEnd()) -ForegroundColor Green
                    $j++; $shown++
                }
            }
        }
        else {
            Write-Host '    (file too large for an exact diff - common prefix/suffix shown)' -ForegroundColor DarkGray
            $p = 0
            while ($p -lt $la -and $p -lt $lb -and $a[$p] -ceq $b[$p]) { $p++ }
            for ($k = $p; $k -lt [Math]::Min($la, $p + 20); $k++) { Write-Host ("    - {0}" -f $a[$k].TrimEnd()) -ForegroundColor Red; $shown++ }
            for ($k = $p; $k -lt [Math]::Min($lb, $p + 20); $k++) { Write-Host ("    + {0}" -f $b[$k].TrimEnd()) -ForegroundColor Green; $shown++ }
            $i = $la; $j = $lb
        }
        while ($i -lt $la) { Write-Host ("    - {0}" -f $a[$i].TrimEnd()) -ForegroundColor Red; $i++; $shown++ }
        while ($j -lt $lb) { Write-Host ("    + {0}" -f $b[$j].TrimEnd()) -ForegroundColor Green; $j++; $shown++ }
        if ($shown -eq 0) { Write-Host '    (no textual difference?)' -ForegroundColor DarkGray }
        $totalChanged++
    }
    else {
        $backup = "$path.bak-$stamp"
        Copy-Item -LiteralPath $path -Destination $backup -Force
        Set-Content -LiteralPath $path -Value $updated -Encoding UTF8 -NoNewline
        Write-Ok "patched, backup: $(Split-Path -Leaf $backup)"
        $totalChanged++
    }
}

# ------------------------------------------------------------------ result
Write-Head 'Result'
if ($DryRun) {
    Write-Host "  preview only: $totalChanged file(s) would change. Re-run without -DryRun to apply." -ForegroundColor Yellow
}
else {
    Write-Host "  $totalChanged file(s) patched." -ForegroundColor Green
    Write-Host '  next steps:' -ForegroundColor Cyan
    Write-Host '    1) .\start-all.ps1 -Stop   then   .\start-all.ps1'
    Write-Host "    2) verify: powershell -ExecutionPolicy Bypass -File .\scripts\test-remote.ps1 -ServerIp $ServerIp"
    Write-Host '    3) rollback: .\scripts\patch-to-remote.ps1 -Revert'
}
