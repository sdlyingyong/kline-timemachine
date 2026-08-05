# -*- coding: utf-8 -*-
"""提交 main-site（sdlyingyong.github.io 博客）的改动并推送 master。
一次性 URL 推送，不把 token 写进 remote config（推送后 remote 保持干净）。"""
import ctypes, ctypes.wintypes as wt, os, subprocess, sys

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
DIR = r"C:\Users\Administrator\WorkBuddy\20260728022756\main-site"
env = {k: v for k, v in os.environ.items() if k.upper() in (
    "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "PATH", "TEMP", "TMP", "USERPROFILE",
    "HOMEDRIVE", "HOMEPATH", "COMSPEC", "PATHEXT", "USERNAME", "APPDATA", "LOCALAPPDATA")}

def git(*args, ok_fail=False):
    r = subprocess.run([GIT, *args], cwd=DIR, env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    out = (r.stdout + r.stderr).strip()
    if out:
        print(out.replace(token, "***")[:2000], flush=True)
    if r.returncode != 0 and not ok_fail:
        print("GIT_FAIL", args[0]); sys.exit(1)
    return r.returncode

git("add", "-A")
rc = git("-c", "user.name=sdlyingyong", "-c", "user.email=sdlyingyong@users.noreply.github.com",
         "commit", "-m", "feat: 首页/导航增加 BTC 复盘时光机入口", ok_fail=True)
if rc != 0:
    print("(nothing to commit or commit failed, continuing to push)")

ok = False
for i in range(1, 8):
    print(f"--- push attempt {i} ---", flush=True)
    if git("push", f"https://{token}@github.com/{user}/{user}.github.io.git", "master:master", ok_fail=True) == 0:
        ok = True; break
    import time; time.sleep(5)
print("PUSH_OK" if ok else "PUSH_FAIL_ALL")
sys.exit(0 if ok else 1)
