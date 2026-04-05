$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$python = if (Get-Command python -ErrorAction SilentlyContinue) {
    "python"
} else {
    "py"
}

& $python -m pip install -r requirements-build.txt

& $python -m PyInstaller --noconfirm --clean --onefile --windowed --name "JOPA-Agent" --paths .. main.py
& $python -m PyInstaller --noconfirm --clean --onefile --console --name "JOPA-Agent-Headless" --paths .. headless_entry.py
