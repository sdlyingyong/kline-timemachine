# 提交 deploy/btc-single-web 并推送到 GitHub（带重试）。token 从 Windows 凭据读取，不落盘不打印。
$ErrorActionPreference = 'Stop'

$GIT = 'C:\Users\Administrator\AppData\Local\GitHubDesktop\app-3.6.3\resources\app\git\cmd\git.exe'
$DIR = 'c:\Users\Administrator\WorkBuddy\20260728022756\deploy\btc-single-web'
$target = 'GitHub - https://api.github.com/sdlyingyong'

# 读取凭据（CredRead，仅内存）
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class CredUtil {
    [StructLayout(LayoutKind.Sequential)]
    public struct CREDENTIAL {
        public uint Flags; public int Type;
        public IntPtr TargetName; public IntPtr Comment;
        public long LastWritten;
        public uint CredentialBlobSize; public IntPtr CredentialBlob;
        public uint Persist; public uint AttributeCount; public IntPtr Attributes;
        public IntPtr TargetAlias; public IntPtr UserName;
    }
    [DllImport("advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    public static extern bool CredRead(string target, int type, int flags, out IntPtr credential);
    [DllImport("advapi32.dll")]
    public static extern void CredFree(IntPtr buffer);
}
'@

$credPtr = [IntPtr]::Zero
if (-not [CredUtil]::CredRead($target, 1, 0, [ref]$credPtr)) { Write-Output 'CRED_READ_FAIL'; exit 1 }
$cred = [System.Runtime.InteropServices.Marshal]::PtrToStructure($credPtr, [type][CredUtil+CREDENTIAL])
$blob = New-Object byte[] $cred.CredentialBlobSize
[System.Runtime.InteropServices.Marshal]::Copy($cred.CredentialBlob, $blob, 0, $cred.CredentialBlobSize)
$token = [System.Text.Encoding]::UTF8.GetString($blob).Trim([char]0).Trim()
$user = [System.Runtime.InteropServices.Marshal]::PtrToStringUni($cred.UserName)
if (-not $user) { $user = 'sdlyingyong' }
[CredUtil]::CredFree($credPtr) | Out-Null

function Git([string[]]$args, [bool]$okFail = $false) {
    $p = Start-Process -FilePath $GIT -ArgumentList $args -WorkingDirectory $DIR -Wait -PassThru -NoNewWindow -RedirectStandardOutput "$env:TEMP\git_out.txt" -RedirectStandardError "$env:TEMP\git_err.txt"
    $out = (Get-Content "$env:TEMP\git_out.txt" -Raw -ErrorAction SilentlyContinue) + (Get-Content "$env:TEMP\git_err.txt" -Raw -ErrorAction SilentlyContinue)
    $out = $out.Trim()
    if ($out) { Write-Output $out.Replace($token, '***').Substring(0, [Math]::Min(2000, $out.Length)) }
    if ($p.ExitCode -ne 0 -and -not $okFail) { Write-Output "GIT_FAIL $($args[0])"; exit 1 }
    return $p.ExitCode
}

Git @('add', '-A')
$msg = if ($args.Count -gt 0) { $args[0] } else { 'update: BTC 时光机' }
$rc = Git @('commit', '-m', $msg) $true
if ($rc -ne 0) { Write-Output '(nothing to commit or commit failed, continuing to push)' }

Git @('remote', 'remove', 'origin') $true
Git @('remote', 'add', 'origin', "https://$token@github.com/$user/btc-timeslicer.git") $true

$ok = $false
for ($i = 1; $i -le 7; $i++) {
    Write-Output "--- push attempt $i ---"
    if ((Git @('push', '-u', 'origin', 'main') $true) -eq 0) {
        if ((Git @('ls-remote', '--heads', 'origin', 'main') $true) -eq 0) { $ok = $true; break }
    }
    Start-Sleep -Seconds 5
}
if ($ok) { Write-Output 'PUSH_OK' } else { Write-Output 'PUSH_FAIL_ALL' }
exit $(if ($ok) { 0 } else { 1 })
