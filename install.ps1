<#
.SYNOPSIS
  One-Click Installer for Antigravity Video Skills (Public / Shareable Edition)
  Installs 19 video/content skills, 4 global rules, and Thai HarfBuzz text renderer
  into %USERPROFILE%\.gemini\config on any Windows machine.
#>
param(
    [switch]$SkipDeps
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SrcConfig = Join-Path $ScriptDir "config"
$DstConfig = Join-Path $env:USERPROFILE ".gemini\config"

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  Antigravity Video Skills - Public Edition Installer" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "Installing to: $DstConfig"
Write-Host ""

# 1. Create target directories
New-Item -ItemType Directory -Force -Path $DstConfig | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $DstConfig "skills") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $DstConfig "rules") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $DstConfig "shared") | Out-Null

# 2. Copy Skills, Rules, Shared
Write-Host "[1/4] Copying skills, rules, and Thai text renderer..." -ForegroundColor Yellow
Copy-Item -Path (Join-Path $SrcConfig "skills\*") -Destination (Join-Path $DstConfig "skills") -Recurse -Force
Copy-Item -Path (Join-Path $SrcConfig "rules\*") -Destination (Join-Path $DstConfig "rules") -Recurse -Force
Copy-Item -Path (Join-Path $SrcConfig "shared\thai_text.py") -Destination (Join-Path $DstConfig "shared\thai_text.py") -Force
Copy-Item -Path (Join-Path $SrcConfig "shared\gemini_tts.env.example") -Destination (Join-Path $DstConfig "shared\gemini_tts.env.example") -Force

$DstEnv = Join-Path $DstConfig "shared\gemini_tts.env"
if (-not (Test-Path $DstEnv)) {
    Copy-Item -Path (Join-Path $SrcConfig "shared\gemini_tts.env.example") -Destination $DstEnv -Force
    Write-Host "  -> Created $DstEnv (please add your own Google AI Studio API key)" -ForegroundColor Magenta
} else {
    Write-Host "  -> Existing gemini_tts.env preserved." -ForegroundColor Green
}

$DstGemini = Join-Path $DstConfig "GEMINI.md"
if (-not (Test-Path $DstGemini) -and (Test-Path (Join-Path $SrcConfig "GEMINI.md"))) {
    Copy-Item -Path (Join-Path $SrcConfig "GEMINI.md") -Destination $DstGemini -Force
}

# 3. Rewrite portable placeholders (%USERPROFILE%) to this machine's real user path
Write-Host "[2/4] Configuring local paths for $env:USERPROFILE ..." -ForegroundColor Yellow
$HomeWin = $env:USERPROFILE
$HomeEsc = $HomeWin.Replace("\", "\\")
$HomePosix = $HomeWin.Replace("\", "/")
$Exts = @(".md", ".py", ".json", ".txt", ".ps1", ".js", ".ts")

Get-ChildItem -Path $DstConfig -Recurse -File | Where-Object { $Exts -contains $_.Extension.ToLower() } | ForEach-Object {
    $raw = [System.IO.File]::ReadAllText($_.FullName, [System.Text.Encoding]::UTF8)
    $updated = $raw.Replace("%USERPROFILE_ESCAPED%", $HomeEsc).Replace("%USERPROFILE_POSIX%", $HomePosix).Replace("%USERPROFILE%", $HomeWin)
    if ($updated -ne $raw) {
        [System.IO.File]::WriteAllText($_.FullName, $updated, (New-Object System.Text.UTF8Encoding($false)))
    }
}

# 4. Install dependencies
if (-not $SkipDeps) {
    Write-Host "[3/4] Installing required tools (Python packages, FFmpeg, HyperFrames)..." -ForegroundColor Yellow

    if (Get-Command python -ErrorAction SilentlyContinue) {
        python -m pip install --upgrade pip
        python -m pip install faster-whisper uharfbuzz freetype-py pillow requests playwright yt-dlp
    } else {
        Write-Host "  [WARN] Python not found. Install Python 3.11+ from https://www.python.org/downloads/ and rerun." -ForegroundColor Red
    }

    if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
        if (Get-Command winget -ErrorAction SilentlyContinue) {
            Write-Host "  -> Installing FFmpeg via winget..."
            winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements
        } else {
            Write-Host "  [WARN] FFmpeg not found. Install manually from https://www.gyan.dev/ffmpeg/builds/" -ForegroundColor Red
        }
    } else {
        Write-Host "  -> FFmpeg already installed." -ForegroundColor Green
    }

    if (Get-Command npm.cmd -ErrorAction SilentlyContinue) {
        if (-not (Get-Command hyperframes -ErrorAction SilentlyContinue)) {
            Write-Host "  -> Installing HyperFrames CLI globally..."
            npm.cmd install -g hyperframes
        } else {
            Write-Host "  -> HyperFrames already installed." -ForegroundColor Green
        }
    } else {
        Write-Host "  [WARN] Node.js/npm not found. Install Node.js LTS from https://nodejs.org/ then run: npm install -g hyperframes" -ForegroundColor Red
    }
} else {
    Write-Host "[3/4] Skipped dependency installation (-SkipDeps)." -ForegroundColor DarkGray
}

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Green
Write-Host "  [4/4] Installation Complete!" -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Green
Write-Host "Next steps:"
Write-Host "  1. Open $DstEnv and paste your free Google AI Studio API Key"
Write-Host "     (Get one at https://aistudio.google.com/apikey)"
Write-Host "  2. Restart Antigravity to load all skills and rules."
