$ErrorActionPreference = "Continue"
Write-Host "=== GitHub Desktop 进程 ==="
Get-Process -Name "GitHubDesktop" -ErrorAction SilentlyContinue | Select-Object Name, Id | Format-Table -AutoSize
Get-Process -Name "*GitHub*" -ErrorAction SilentlyContinue | Select-Object Name, Id | Format-Table -AutoSize

Write-Host "=== git credential.helper 配置 ==="
$git = "C:\Users\Administrator\AppData\Local\GitHubDesktop\app-3.6.3\resources\app\git\cmd\git.exe"
& $git config --global --get-all credential.helper
& $git config --system --get-all credential.helper

Write-Host "=== github-desktop helper 二进制 ==="
$ghd = "$env:LOCALAPPDATA\GitHubDesktop\app-3.6.3\resources\app\git\libexec\git-core"
if (Test-Path $ghd) { Get-ChildItem $ghd -Filter "*credential*" | Select-Object Name }

Write-Host "=== GitHub Desktop 配置目录 ==="
$appdata = "$env:APPDATA\GitHub Desktop"
if (Test-Path $appdata) { Get-ChildItem $appdata -Recurse -ErrorAction SilentlyContinue | Where-Object { -not $_.PSIsContainer } | Select-Object FullName, Length | Format-Table -AutoSize } else { "NO $appdata" }

Write-Host "=== WCM 中所有 git/http 相关条目 ==="
cmdkey /list 2>$null | Select-String "github|git:|http" | ForEach-Object { $_.Line }
