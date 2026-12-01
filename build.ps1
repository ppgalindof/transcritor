param([string]$Python = '.\.venv\Scripts\python.exe')

$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    & $Python -m PyInstaller --noconfirm --clean --onedir --windowed --name Transcritor `
        --specpath build --workpath build --distpath dist `
        --collect-data faster_whisper --collect-binaries ctranslate2 `
        --copy-metadata hf-xet transcritor.py
    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller falhou com código $LASTEXITCODE."
    }
    Get-Item -LiteralPath 'dist\Transcritor\Transcritor.exe'
} finally {
    Pop-Location
}
