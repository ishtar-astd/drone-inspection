<#
    Drone inspection platform - one-key start / stop (Windows PowerShell)

    Usage:
        .\start-all.ps1          Start all four services, each in its own console window
        .\start-all.ps1 -Stop    Stop whatever is listening on 8004 / 6789 / 8005 / 8086

    Services:
        8004  new-cloud-back-new    DJI Cloud API sample backend (Spring Boot 2.7)
        6789  postgre-back-master   area / waypoint backend      (Spring Boot 3.2 + PostGIS)
        8005  DJI_yolo              detection + media library    (Django 6 + Daphne)
        8086  pilot-cloud-master-v2 main frontend               (Vue 3 + Vite 5)

    Console windows must stay open; closing one stops that service.
#>
[CmdletBinding()]
param([switch]$Stop)

$root   = $PSScriptRoot
$python = 'E:\anaconda3\python.exe'
# Detection service has no login. Set DJANGO_BIND only on a trusted network.
$djangoBind = if ($env:DJANGO_BIND) { $env:DJANGO_BIND } else { '127.0.0.1' }
$ports  = @(8004, 6789, 8005, 8086)

function Test-Port([int]$Port) {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $async = $client.BeginConnect('127.0.0.1', $Port, $null, $null)
        if ($async.AsyncWaitHandle.WaitOne(800, $false) -and $client.Connected) { return $true }
        return $false
    } catch {
        return $false
    } finally {
        $client.Close()
    }
}

function Test-LoginBackend {
    # Probe Spring directly. Vite handles OPTIONS itself even if 8004 is down.
    $request = [System.Net.HttpWebRequest]::Create('http://127.0.0.1:8004/manage/api/v1/login')
    $request.Method = 'OPTIONS'
    $request.Proxy = $null
    $request.AllowAutoRedirect = $false
    $request.Timeout = 2000
    $response = $null
    try {
        $response = $request.GetResponse()
        return ([int]$response.StatusCode -eq 200 -and $response.Headers['Access-Control-Allow-Methods'] -match '\bPOST\b')
    } catch {
        return $false
    } finally {
        if ($response) { $response.Close() }
    }
}

function Get-PortOwner([int]$Port) {
    $owners = @()
    foreach ($line in (netstat -ano | Select-String -SimpleMatch 'LISTENING')) {
        $parts = @($line.ToString().Trim() -split '\s+')
        if ($parts.Count -lt 5) { continue }
        $localPort = 0
        if (-not [int]::TryParse(($parts[1] -split ':')[-1], [ref]$localPort)) { continue }
        if ($localPort -eq $Port) {
            $procId = 0
            if ([int]::TryParse($parts[-1], [ref]$procId) -and $procId -gt 0) { $owners += $procId }
        }
    }
    return ($owners | Sort-Object -Unique)
}

if ($Stop) {
    Write-Host '=== stopping services ===' -ForegroundColor Cyan
    $any = $false
    foreach ($port in $ports) {
        foreach ($procId in (Get-PortOwner $port)) {
            try {
                Stop-Process -Id $procId -Force -ErrorAction Stop
                Write-Host ("  port {0}: stopped PID {1}" -f $port, $procId) -ForegroundColor Yellow
                $any = $true
            } catch {
                Write-Host ("  port {0}: could not stop PID {1} - {2}" -f $port, $procId, $_.Exception.Message) -ForegroundColor Red
            }
        }
    }
    if (-not $any) { Write-Host '  nothing was listening on those ports.' -ForegroundColor DarkGray }
    exit 0
}

Write-Host '=== preflight ===' -ForegroundColor Cyan
if (Test-Port 8086) {
    Write-Host '  Port 8086 is already in use. Close the existing frontend and run this launcher again.' -ForegroundColor Red
    exit 1
}
foreach ($svc in @('MySQL80', 'Redis', 'postgresql-x64-18')) {
    $s = Get-Service -Name $svc -ErrorAction SilentlyContinue
    if ($null -eq $s) {
        Write-Host ("  service {0}: NOT FOUND" -f $svc) -ForegroundColor Red
    } elseif ($s.Status -ne 'Running') {
        Write-Host ("  service {0}: {1}  (start it as admin: Start-Service {0})" -f $svc, $s.Status) -ForegroundColor Yellow
    } else {
        Write-Host ("  service {0}: Running" -f $svc) -ForegroundColor Green
    }
}
foreach ($port in $ports) {
    if (Test-Port $port) { Write-Host ("  port {0}: already in use - run '.\start-all.ps1 -Stop' first if it is stale" -f $port) -ForegroundColor Yellow }
}

$apps = @(
    [pscustomobject]@{ Title = 'be-8004-dji-cloud-api'; Dir = (Join-Path $root 'new-cloud-back-new'); Cmd = '.\mvnw.cmd -pl sample org.springframework.boot:spring-boot-maven-plugin:2.7.12:run' },
    [pscustomobject]@{ Title = 'be-6789-postgres';      Dir = (Join-Path $root 'postgre-back-master'); Cmd = '.\mvnw.cmd spring-boot:run' },
    [pscustomobject]@{ Title = 'be-8005-django-yolo';   Dir = (Join-Path $root 'DJI_yolo');            Cmd = ('"{0}" manage.py runserver {1}:8005' -f $python, $djangoBind) },
    [pscustomobject]@{ Title = 'fe-8086-pilot-cloud-v2'; Dir = (Join-Path $root 'pilot-cloud-master-v2'); Cmd = 'npm.cmd run dev'; NeedsLogin = $true }
)

Write-Host ''
Write-Host '=== launching ===' -ForegroundColor Cyan
foreach ($app in $apps) {
    if (-not (Test-Path -LiteralPath $app.Dir)) {
        Write-Host ("  missing directory: {0}" -f $app.Dir) -ForegroundColor Red
        continue
    }
    if ($app.NeedsLogin) {
        Write-Host '  Waiting for the login backend on 8004 before opening the browser...' -ForegroundColor Cyan
        $deadline = (Get-Date).AddSeconds(180)
        while (-not (Test-LoginBackend)) {
            if ((Get-Date) -ge $deadline) {
                Write-Host '  Login service still unavailable. Check the 8004 console and MySQL. The login page will keep checking.' -ForegroundColor Yellow
                break
            }
            Start-Sleep -Seconds 2
        }
    }
    Write-Host ("  {0}  ->  {1}" -f $app.Title, $app.Dir) -ForegroundColor Green
    Start-Process -FilePath 'cmd.exe' -ArgumentList ('/k title ' + $app.Title + ' & ' + $app.Cmd) -WorkingDirectory $app.Dir
    Start-Sleep -Seconds 2
}

Write-Host ''
Write-Host '=== checking services ===' -ForegroundColor Cyan
$deadline = (Get-Date).AddSeconds(60)
do {
    $up = @($ports | Where-Object { Test-Port $_ })
    if ($up.Count -eq $ports.Count) { break }
    Start-Sleep -Seconds 5
} while ((Get-Date) -lt $deadline)

foreach ($port in $ports) {
    $state = if (Test-Port $port) { 'UP' } else { 'not up yet' }
    Write-Host ("  {0}: {1}" -f $port, $state)
}

Write-Host ''
if ((Test-Port 8086) -and (Test-LoginBackend)) {
    Write-Host 'Frontend : http://127.0.0.1:8086 (login backend ready)' -ForegroundColor Green
} else {
    Write-Host 'Check the 8004 and 8086 consoles. Login is not ready yet.' -ForegroundColor Yellow
}
Write-Host 'Login    : Use the accounts configured in your local database.'
Write-Host 'Health   : http://127.0.0.1:6789/uavRouter/getArea  |  http://127.0.0.1:8005/api4/date-folders/' -ForegroundColor DarkGray
Write-Host 'MQTT/EMQX and MinIO are NOT installed on this machine - see section 9 of the run guide.' -ForegroundColor Yellow
