param(
    [string]$Message = "Sync study progress $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..

Write-Host "1. Re-scanning courses & syncing Dashboard.json / dashboard-data.js..."
python scripts\scan_courses.py

Write-Host "2. Pulling latest changes from private repo (rebase)..."
git pull --rebase origin main

Write-Host "3. Staging and committing changes..."
git add -A
$changes = git status --porcelain
if ([string]::IsNullOrWhiteSpace($changes)) {
    Write-Host "Nothing new to commit. Already up to date!"
    exit 0
}

git commit -m $Message
Write-Host "4. Pushing to private origin/main..."
git push origin main
Write-Host "Sync complete!"
