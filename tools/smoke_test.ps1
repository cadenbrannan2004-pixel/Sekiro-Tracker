$ErrorActionPreference = "Stop"
$name, $version = uv run --locked python -c "from sekiro_tracker.updater import ASSET_NAME, VERSION; print(ASSET_NAME); print(VERSION)"
$exe = (Resolve-Path "dist\$name").Path
$process = [IO.Path]::GetFileNameWithoutExtension($name)
if (Get-Process $process -ErrorAction SilentlyContinue) { throw "Close $process before running this test" }

$appData = $env:APPDATA
$env:APPDATA = (New-Item -ItemType Directory (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid()))).FullName

function Get-AppState {
    $running = @(Get-Process $process -ErrorAction SilentlyContinue)
    if (-not $running) { throw "$name is not running" }
    $titles = @($running.MainWindowTitle | Where-Object { $_ })
    if ($titles | Where-Object { $_ -ne "Sekiro Tracker" }) { throw "Unexpected window: $titles" }
    $listening = @(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object OwningProcess -In $running.Id)
    [pscustomobject]@{ Window = $titles.Count -gt 0; Port = $listening.LocalPort | Select-Object -First 1 }
}

try {
    Start-Process $exe
    Start-Sleep 2
    $deadline = (Get-Date).AddSeconds(60)
    do {
        Start-Sleep 1
        $state = Get-AppState
    } until (($state.Window -and $state.Port) -or (Get-Date) -gt $deadline)
    if (-not $state.Port) { throw "$name did not start its page" }
    if (-not $state.Window) { throw "$name did not open its window" }

    $url = "http://127.0.0.1:$($state.Port)"
    foreach ($file in "app.js", "links.js", "material_text.js", "style.css", "DeathKanji.ico") {
        Invoke-WebRequest "$url/$file" -UseBasicParsing -TimeoutSec 15 | Out-Null
    }
    $licenses = (Invoke-WebRequest "$url/licenses.txt" -UseBasicParsing -TimeoutSec 15).Content
    foreach ($text in "Sekiro-Save-Editor", "Microsoft Distributable Code", "pywebview", "OpenSSL") {
        if ($licenses -notmatch $text) { throw "The licenses page has nothing about $text" }
    }
    $page = (Invoke-WebRequest $url -UseBasicParsing -TimeoutSec 15).Content
    if ($page -notmatch "<title>Sekiro Tracker</title>") { throw "Unexpected page" }
    $built = (Invoke-RestMethod "$url/api/update" -TimeoutSec 15).current
    if ($built -ne $version) { throw "Built version $built does not match $version" }

    Start-Sleep 10
    if (-not (Get-AppState).Window) { throw "$name closed its window" }

    Add-Type -AssemblyName System.Windows.Forms, System.Drawing
    $screen = [Windows.Forms.Screen]::PrimaryScreen.Bounds
    $image = New-Object Drawing.Bitmap $screen.Width, $screen.Height
    [Drawing.Graphics]::FromImage($image).CopyFromScreen($screen.Location, [Drawing.Point]::Empty, $screen.Size)
    $image.Save((Join-Path (Get-Location) "dist\smoke-test.png"))
    Write-Host "smoke test ok: $name $version, $((Get-Item $exe).Length) bytes, window open, page served"
} finally {
    Get-Process $process -ErrorAction SilentlyContinue | Stop-Process -Force
    $env:APPDATA = $appData
}
