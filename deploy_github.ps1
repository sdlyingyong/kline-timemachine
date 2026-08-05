$ErrorActionPreference = "Stop"

# ---------- 1) Read GitHub token from Windows Credential Manager ----------
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Cred2 {
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)]
  public struct CREDENTIAL {
    public uint Flags; public uint Type; public string TargetName; public string Comment;
    public System.Runtime.InteropServices.ComTypes.FILETIME LastWritten;
    public uint CredentialBlobSize; public IntPtr CredentialBlob; public uint Persist;
    public string AttributeCount; public IntPtr Attributes; public string TargetAlias; public string UserName;
  }
  [DllImport("advapi32.dll", CharSet=CharSet.Unicode, SetLastError=true)]
  public static extern bool CredRead(string target, uint type, int reserved, out IntPtr pCred);
  [DllImport("advapi32.dll", SetLastError=true)]
  public static extern void CredFree(IntPtr p);
}
"@

$target = "GitHub - https://api.github.com/sdlyingyong"
$ptr = 0
if (-not [Cred2]::CredRead($target, 1, 0, [ref]$ptr)) { Write-Host "CRED_READ_FAIL"; exit 1 }
$cred = [System.Runtime.InteropServices.Marshal]::PtrToStructure($ptr, [Cred2+CREDENTIAL])
$token = [System.Runtime.InteropServices.Marshal]::PtrToStringUni($cred.CredentialBlob, [int]($cred.CredentialBlobSize/2))
$user  = $cred.UserName
[Cred2]::CredFree($ptr)
Write-Host ("GOT token for user=" + $user + " len=" + $token.Length)

$auth = "Bearer $token"
$accept = "application/vnd.github+json"
$repo = "btc-timeslicer"

# ---------- 2) Create public repo (skip if exists) ----------
$exist = curl.exe -s -o $null -w "%{http_code}" -H "Authorization: $auth" -H "Accept: $accept" "https://api.github.com/repos/$user/$repo"
if ($exist -eq "404") {
  Write-Host "repo not found, creating..."
  $body = '{"name":"btc-timeslicer","description":"BTC TimeSlicer - single-file offline K-line viewer (1d/4h/1h/15m, log scale + EMA20/120)","public":true,"has_issues":false,"has_projects":false}'
  $create = curl.exe -s -X POST -H "Authorization: $auth" -H "Accept: $accept" -H "Content-Type: application/json" -d $body "https://api.github.com/user/repos"
  $createStr = ($create | Out-String)
  if ($createStr -match '"full_name"') { Write-Host ("REPO_CREATED " + $repo) } else { Write-Host ("REPO_CREATE_FAIL " + $createStr.Substring(0,[Math]::Min(300,$createStr.Length))); exit 1 }
} else {
  Write-Host ("repo exists, http=$exist, pushing directly.")
}

# ---------- 3) git init and push ----------
$git = "C:\Users\Administrator\AppData\Local\GitHubDesktop\app-3.6.3\resources\app\git\cmd\git.exe"
$dir = "C:\Users\Administrator\WorkBuddy\20260728022756\deploy\btc-single-web"
Set-Location $dir
if (-not (Test-Path ".git")) { & $git init }
& $git config user.name $user
& $git config user.email ($user + "@users.noreply.github.com")
# disable credential helper popups, embed token in URL instead
& $git config --local credential.helper ""
New-Item -ItemType File -Name ".nojekyll" -Force | Out-Null
& $git add -A
$msg = "BTC TimeSlicer single-file web (index.html 30.5MB, 2019-2026)"
& $git commit -m $msg 2>&1 | ForEach-Object { $_.ToString() }
& $git branch -M main
$remote = "https://$token@github.com/$user/$repo.git"
& $git remote remove origin 2>$null
& $git remote add origin $remote
Write-Host "pushing..."
& $git push -u origin main 2>&1 | ForEach-Object { $_.ToString() }
if ($LASTEXITCODE -ne 0) { Write-Host "PUSH_FAIL"; exit 1 }

# ---------- 4) Enable GitHub Pages ----------
Start-Sleep -Seconds 3
$pagesBody = '{"source":{"branch":"main","path":"/"}}'
$pagesResp = curl.exe -s -o $null -w "%{http_code}" -X POST -H "Authorization: $auth" -H "Accept: $accept" -H "Content-Type: application/json" -d $pagesBody "https://api.github.com/repos/$user/$repo/pages"
Write-Host ("PAGES_HTTP=$pagesResp")
Write-Host ("DONE https://$user.github.io/$repo/")
