$ErrorActionPreference = "Stop"
$git = "C:\Users\Administrator\AppData\Local\GitHubDesktop\app-3.6.3\resources\app\git\cmd\git.exe"

Write-Host "=== git version ==="
& $git --version

Write-Host "=== git config (credential helpers) ==="
& $git config --global --list 2>$null | Where-Object { $_ -match 'credential|user\.|safe' }
Write-Host "--- system ---"
& $git config --system --list 2>$null | Where-Object { $_ -match 'credential' }

# Try credential fill via configured helper (works if GitHub Desktop is running & logged in)
Write-Host "=== try git credential fill for github.com ==="
$input = "protocol=https`nhost=github.com`n"
$input | & $git credential fill 2>&1 | ForEach-Object { $l = $_; if ($l -match '^password=(.+)$') { "password=<len $($matches[1].Length)>" } else { $l } }
