# -*- coding: utf-8 -*-
"""重试推送：调大 postBuffer、强制 HTTP/1.1，最多 5 次。成功后开启 Pages。"""
import ctypes, ctypes.wintypes as wt, json, os, subprocess, sys, time, urllib.request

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
repo = "btc-timeslicer"

GIT = r"C:\Users\Administrator\AppData\Local\GitHubDesktop\app-3.6.3\resources\app\git\cmd\git.exe"
DIR = r"C:\Users\Administrator\WorkBuddy\20260728022756\deploy\btc-single-web"
env = {k: v for k, v in os.environ.items() if k.upper() in (
    "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "PATH", "TEMP", "TMP", "USERPROFILE",
    "HOMEDRIVE", "HOMEPATH", "COMSPEC", "PATHEXT", "USERNAME", "APPDATA", "LOCALAPPDATA")}

def git(*args, ok_fail=False):
    r = subprocess.run([GIT, *args], cwd=DIR, env=env, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    if out:
        print(out.replace(token, "***")[:2000], flush=True)
    return r.returncode

git("config", "http.postBuffer", "524288000")
git("config", "http.version", "HTTP/1.1")
git("config", "http.lowSpeedLimit", "0")
git("config", "http.lowSpeedTime", "999999")
git("remote", "remove", "origin", ok_fail=True)
git("remote", "add", "origin", f"https://{token}@github.com/{user}/{repo}.git")
git("branch", "-M", "main")

ok = False
for i in range(1, 6):
    print(f"--- push attempt {i} ---", flush=True)
    if git("push", "-u", "origin", "main") == 0:
        # 验证远端确实有 main
        if git("ls-remote", "--heads", "origin", "main") == 0:
            ok = True
            break
    time.sleep(5)

if not ok:
    print("PUSH_FAIL_ALL"); sys.exit(1)
print("PUSH_OK")

HDRS = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
        "User-Agent": "workbuddy-deploy", "Content-Type": "application/json"}
def api(method, path, body=None):
    req = urllib.request.Request("https://api.github.com" + path, method=method, headers=HDRS,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore")

time.sleep(3)
st, body = api("POST", f"/repos/{user}/{repo}/pages", {"source": {"branch": "main", "path": "/"}})
print("PAGES_HTTP=", st)
if st == 409:
    print("pages already enabled")
st2, body2 = api("GET", f"/repos/{user}/{repo}/pages")
print("PAGES_GET=", st2, body2[:300])
print(f"DONE https://{user}.github.io/{repo}/")
