
$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$DataDir = ".\blissDLX_data"
$DistDir = ".\dist\blissDLX"
$DistDataDir = "$DistDir\blissDLX_data"

$RequiredFiles = @(
    "yt-dlp.exe",
    "ffmpeg.exe",
    "ffprobe.exe",
    "deno.exe",
    "assets\logo.png"
)

# Check dependencies before building
foreach ($File in $RequiredFiles) {
    if (-not (Test-Path "$DataDir\$File" -PathType Leaf)) {
        throw "Missing dependency: $File"
    }
}

# Build
Write-Host "Building blissDLX..." -ForegroundColor Cyan

python -m PyInstaller --clean --noconfirm blissDLX.spec

if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller build failed."
}

Write-Host "Copying dependencies..." -ForegroundColor Cyan

foreach ($File in $RequiredFiles) {
    $Destination = Join-Path $DistDataDir $File

    New-Item -ItemType Directory `
        -Path (Split-Path $Destination) -Force | Out-Null

    Copy-Item "$DataDir\$File" $Destination -Force
}
Write-Host "Copying licences..." -ForegroundColor Cyan

Copy-Item "$DataDir\licenses" `
    -Destination $DistDataDir -Recurse -Force
Write-Host "Build completed successfully!" -ForegroundColor Green
Write-Host "Output: $DistDir"
