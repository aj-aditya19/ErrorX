# Windows installer
$base = "https://raw.githubusercontent.com/aj-aditya19/error-explainer/main"
$dir = "$HOME\.error-explainer"

& python --version *> $null
if ($LASTEXITCODE -ne 0) { Write-Host "Install Python 3 first: https://python.org"; return }

New-Item -ItemType Directory -Force $dir | Out-Null
foreach ($file in "explain_shell.py", "explain_all.py") {
    Invoke-WebRequest -UseBasicParsing "$base/$file" -OutFile "$dir\$file" -ErrorAction Stop
}

if (-not (Test-Path $PROFILE)) { New-Item -ItemType File -Force $PROFILE | Out-Null }
if (-not (Select-String -Path $PROFILE -Pattern "error-explainer" -Quiet)) {
    Add-Content $PROFILE "`npython `"$dir\explain_shell.py`" # error-explainer"
}

Write-Host "Installed. Open a new PowerShell window."
if ((Get-ExecutionPolicy) -in "Restricted", "AllSigned") {
    Write-Host "Scripts are blocked. To allow your profile, run: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned"
}
