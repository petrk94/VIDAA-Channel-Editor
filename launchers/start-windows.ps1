$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$Runtime = Join-Path $Root '.runtime'
$App = Join-Path $Root 'app.py'
$Version = '0.13.9'
$PythonVersion = '3.12'
$AppArgs = $args
function Test-Python($Exe, [string[]]$Prefix = @()) {
    try { & $Exe @Prefix -I -c 'import sys,sqlite3,http.server; sys.exit(sys.version_info < (3,10))' 2>$null | Out-Null; return ($LASTEXITCODE -eq 0) } catch { return $false }
}
try {
    if ($env:VIDAA_FORCE_PORTABLE -ne '1') {
        foreach ($Name in @('py.exe','python.exe','python3.exe')) {
            $Cmd = Get-Command $Name -ErrorAction SilentlyContinue
            if (-not $Cmd -or $Cmd.Source -like '*\WindowsApps\*') { continue }
            $Prefix = @(); if ($Name -eq 'py.exe') { $Prefix = @('-3') }
            if (Test-Python $Cmd.Source $Prefix) { & $Cmd.Source @Prefix $App @AppArgs; exit $LASTEXITCODE }
        }
    }
    New-Item -ItemType Directory -Path $Runtime -Force | Out-Null
    $env:UV_CACHE_DIR = Join-Path $Runtime 'cache'
    $env:UV_PYTHON_INSTALL_DIR = Join-Path $Runtime 'python'
    $env:UV_PYTHON_BIN_DIR = Join-Path $Runtime 'bin'
    $env:UV_NO_CONFIG='1'; $env:UV_PYTHON_INSTALL_BIN='0'; $env:UV_PYTHON_INSTALL_REGISTRY='0'; $env:UV_NO_VERIFY_HASHES='0'
    $Uv = Join-Path $Runtime 'uv.exe'
    if (-not (Test-Path $Uv)) {
        if ($env:VIDAA_OFFLINE -eq '1') { throw 'Offline mode: no usable Python or portable runtime found.' }
        $Arch = $env:PROCESSOR_ARCHITECTURE; if ($env:PROCESSOR_ARCHITEW6432) { $Arch = $env:PROCESSOR_ARCHITEW6432 }
        switch ($Arch) { 'AMD64' {$Target='x86_64-pc-windows-msvc'} 'ARM64' {$Target='aarch64-pc-windows-msvc'} default {throw "Unsupported architecture: $Arch"} }
        Write-Host 'First start: downloading private Python tools. / Erster Start: private Python-Laufzeit wird geladen.'
        $Tmp = Join-Path $Runtime ([Guid]::NewGuid().ToString()); New-Item -ItemType Directory $Tmp | Out-Null
        try {
            $Asset = "uv-$Target.zip"; $Base = "https://github.com/astral-sh/uv/releases/download/$Version"
            $Zip = Join-Path $Tmp $Asset; $HashFile = Join-Path $Tmp 'checksum'
            [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
            Invoke-WebRequest -UseBasicParsing "$Base/$Asset" -OutFile $Zip -TimeoutSec 300
            Invoke-WebRequest -UseBasicParsing "$Base/$Asset.sha256" -OutFile $HashFile -TimeoutSec 60
            $Expected = ((Get-Content $HashFile -Raw).Trim() -split '\s+')[0]
            if ($Expected -notmatch '^[0-9a-fA-F]{64}$' -or (Get-FileHash $Zip -Algorithm SHA256).Hash -ne $Expected) { throw 'Runtime checksum mismatch. No runtime executed.' }
            Expand-Archive -LiteralPath $Zip -DestinationPath $Tmp
            $Files = @(Get-ChildItem -LiteralPath $Tmp -Filter 'uv.exe' -Recurse -File)
            if ($Files.Count -ne 1) { throw 'Invalid runtime archive.' }
            Move-Item -LiteralPath $Files[0].FullName -Destination $Uv
        } finally { Remove-Item -LiteralPath $Tmp -Recurse -Force }
    }
    function Find-Python { $Saved=$ErrorActionPreference; $ErrorActionPreference='Continue'; try { $Path = & $Uv python find --no-project --managed-python --no-python-downloads --offline $PythonVersion 2>$null; if ($LASTEXITCODE -eq 0) { return ($Path | Select-Object -Last 1) } } finally { $ErrorActionPreference=$Saved } }
    $Python = Find-Python
    if (-not $Python -or -not (Test-Python $Python)) {
        if ($env:VIDAA_OFFLINE -eq '1') { throw 'Offline mode: private Python is not ready. Connect once or use a portable build.' }
        & $Uv python install --no-bin --no-registry $PythonVersion
        if ($LASTEXITCODE -ne 0) { throw 'Private Python download failed. Retry online or use a portable build.' }
        $Python = Find-Python
        if (-not $Python -or -not (Test-Python $Python)) { throw 'Private Python cannot load SQLite.' }
    }
    & $Python $App @AppArgs
    exit $LASTEXITCODE
} catch { Write-Host $_ -ForegroundColor Red; exit 1 }
