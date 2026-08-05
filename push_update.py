# -*- coding: utf-8 -*-
"""提交 deploy/btc-single-web 的更新并推送到 GitHub（带重试）。Pages 已开启，推完自动重新部署。"""
import ctypes, ctypes.wintypes as wt, os, subprocess, sys, time

class FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wt.DWORD), ("dwHighDateTime", wt.DWORD)]
class CREDENTIAL(ctypes.Structure):
    _fields_ = [("Flags", wt.DWORD), ("Type", wt.DWORD), ("TargetName", wt.LPWSTR),
                ("Comment", wt.LPWSTR), ("LastWritten", FILETIME),
                ("CredentialBlobSize", wt.DWORD), ("CredentialBlob", ctypes.POINTER(ctypes.c_byte)),
                ("Persist", wt.DWORD), ("AttributeCount", wt.DWORD), ("Attributes", ctypes.c_void_p),
                ("TargetAlias", wt.LPWSTR), ("UserName", wt.LPWSTR)]
adv = ctypes.windll.advapi32
pcred = ctypes.POINTER(CREDENTIAL)()
if not adv.CredReadW("GitHub - https://api.github.com/sdlyingyong", 1, 0, ctypes.byref(pcred)):
    print("CRED_READ_FAIL"); sys.exit(1)
c = pcred.contents
token = ctypes.string_at(c.CredentialBlob, c.CredentialBlobSize).decode("utf-8").strip("\x00").strip()
user = c.UserName or "sdlyingyong"
adv.CredFree(pcred)

GIT = r"C:\Users\Administrator\AppData\Local\GitHubDesktop\app-3.6.3\resources\app\git\cmd\git.exe"
DIR = r"C:\Users\Administrator\WorkBuddy\20260728022756\deploy\btc-single-web"
env = {k: v for k, v in os.environ.items() if k.upper() in (
    "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "PATH", "TEMP", "TMP", "USERPROFILE",
    "HOMEDRIVE", "HOMEPATH", "COMSPEC", "PATHEXT", "USERNAME", "APPDATA", "LOCALAPPDATA")}

def git(*args, ok_fail=False):
    r = subprocess.run([GIT, *args], cwd=DIR, env=env, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    out = (r.stdout + r.stderr).strip()
    if out:
        print(out.replace(token, "***")[:2000], flush=True)
    if r.returncode != 0 and not ok_fail:
        print("GIT_FAIL", args[0]); sys.exit(1)
    return r.returncode

git("add", "-A")
msg = sys.argv[1] if len(sys.argv) > 1 else "update: BTC 时光机"
rc = git("commit", "-m", msg, ok_fail=True)
if rc != 0:
    print("(nothing to commit or commit failed, continuing to push)")
git("remote", "remove", "origin", ok_fail=True)
git("remote", "add", "origin", f"https://{token}@github.com/{user}/btc-timeslicer.git")

ok = False
for i in range(1, 8):
    print(f"--- push attempt {i} ---", flush=True)
    if git("push", "-u", "origin", "main", ok_fail=True) == 0:
        if git("ls-remote", "--heads", "origin", "main", ok_fail=True) == 0:
            ok = True; break
    time.sleep(5)
print("PUSH_OK" if ok else "PUSH_FAIL_ALL")
sys.exit(0 if ok else 1)
