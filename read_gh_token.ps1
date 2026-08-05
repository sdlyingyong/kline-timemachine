$ErrorActionPreference = "Stop"

# 读取 Windows 凭据管理器中 github.com 的凭据（GitHub Desktop 登录后写入）
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Cred {
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)]
  public struct CREDENTIAL {
    public uint Flags; public uint Type; public string TargetName;
    public string Comment; public System.Runtime.InteropServices.ComTypes.FILETIME LastWritten;
    public uint CredentialBlobSize; public IntPtr CredentialBlob; public uint Persist;
    public string AttributeCount; public IntPtr Attributes; public string TargetAlias; public string UserName;
  }
  [DllImport("advapi32.dll", CharSet=CharSet.Unicode, SetLastError=true)]
  public static extern bool CredEnumerate(string filter, int flags, out uint count, out IntPtr pArray);
  [DllImport("advapi32.dll", SetLastError=true)]
  public static extern void CredFree(IntPtr p);
}
"@

$ptr=0; $cnt=0
$found = $false
if ([Cred]::CredEnumerate("git:*", 0, [ref]$cnt, [ref]$ptr)) {
  for ($i=0; $i -lt $cnt; $i++) {
    $elem = [System.Runtime.InteropServices.Marshal]::PtrToStructure([IntPtr]($ptr.ToInt64() + $i * [System.Runtime.InteropServices.Marshal]::SizeOf([Cred+CREDENTIAL])), [Cred+CREDENTIAL])
    if ($elem.TargetName -match 'github') {
      $found = $true
      $blob = [System.Runtime.InteropServices.Marshal]::PtrToStringUni($elem.CredentialBlob, [int]($elem.CredentialBlobSize/2))
      Write-Host ("TARGET=" + $elem.TargetName)
      Write-Host ("USER=" + $elem.UserName)
      Write-Host ("TOKEN_LEN=" + $blob.Length)
      Write-Host ("TOKEN_HEAD=" + $blob.Substring(0, [Math]::Min(6,$blob.Length)))
    }
  }
  [Cred]::CredFree($ptr)
}
if (-not $found) { Write-Host "NO_GITHUB_CRED" }
