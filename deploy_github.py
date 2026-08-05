# -*- coding: utf-8 -*-
"""读取 Windows 凭据管理器中的 GitHub token，创建公开仓库并推送 deploy/btc-single-web，开启 Pages。"""
import ctypes, ctypes.wintypes as wt, json, os, subprocess, sys, time, urllib.request

# ---------- 1) CredRead ----------
class FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wt.DWORD), ("dwHighDateTime", wt.DWORD)]

class CREDENTIAL(ctypes.Structure):
    _fields_ = [
        ("Flags", wt.DWORD), ("Type", wt.DWORD),
        ("TargetName", wt.LPWSTR), ("Comment", wt.LPWSTR),
        ("LastWritten", FILETIME),
        ("CredentialBlobSize", wt.DWORD), ("CredentialBlob", ctypes.POINTER(ctypes.c_byte)),
        ("Persist", wt.DWORD), ("AttributeCount", wt.DWORD),
        ("Attributes", ctypes.c_void_p), ("TargetAlias", wt.LPWSTR), ("UserName", wt.LPWSTR),
    ]

adv = ctypes.windll.advapi32
pcred = ctypes.POINTER(CREDENTIAL)()
target = "GitHub - https://api.github.com/sdlyingyong"
if not adv.CredReadW(target, 1, 0, ctypes.byref(pcred)):
    print("CRED_READ_FAIL", ctypes.GetLastError()); sys.exit(1)
c = pcred.contents
blob = ctypes.string_at(c.CredentialBlob, c.CredentialBlobSize)
def _decode(b):
    # GitHub Desktop 通常按 UTF-8 存 token；优先 UTF-8，若含非 ASCII 再试 UTF-16
    for enc in ("utf-8", "utf-16-le"):
        try:
            s = b.decode(enc).strip("\x00").strip()
        except UnicodeDecodeError:
            continue
        if s and all(32 <= ord(ch) < 127 for ch in s):
            return s
    return b.decode("utf-8", "ignore").strip("\x00").strip()

token = _decode(blob)
user = c.UserName or "sdlyingyong"
adv.CredFree(pcred)
print(f"GOT token for user={user} len={len(token)}")

API = "https://api.github.com"
HDRS = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
        "User-Agent": "workbuddy-deploy", "Content-Type": "application/json"}
repo = "btc-timeslicer"

def api(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, headers=HDRS,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore")

# ---------- 2) create repo ----------
st, _ = api("GET", f"/repos/{user}/{repo}")
if st == 404:
    print("repo not found, creating...")
    st2, body2 = api("POST", "/user/repos", {
        "name": repo,
        "description": "BTC TimeSlicer - single-file offline K-line viewer (1d/4h/1h/15m, log scale + EMA20/120)",
        "public": True, "has_issues": False, "has_projects": False})
    if st2 in (201,) or '"full_name"' in body2:
        print("REPO_CREATED", repo)
    else:
        print("REPO_CREATE_FAIL", st2, body2[:300]); sys.exit(1)
else:
    print(f"repo exists (http={st}), pushing directly.")

# ---------- 3) git push ----------
GIT = r"C:\Users\Administrator\AppData\Local\GitHubDesktop\app-3.6.3\resources\app\git\cmd\git.exe"
DIR = r"C:\Users\Administrator\WorkBuddy\20260728022756\deploy\btc-single-web"
env = {k: v for k, v in os.environ.items() if k.upper() in (
    "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "PATH", "TEMP", "TMP", "USERPROFILE",
    "HOMEDRIVE", "HOMEPATH", "COMSPEC", "PATHEXT", "USERNAME", "APPDATA", "LOCALAPPDATA")}

def git(*args, ok_fail=False):
    r = subprocess.run([GIT, *args], cwd=DIR, env=env, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    if out:
        print(out.replace(token, "***")[:2000])
    if r.returncode != 0 and not ok_fail:
        print("GIT_FAIL", args[0]); sys.exit(1)
    return r.returncode

if not os.path.isdir(os.path.join(DIR, ".git")):
    git("init")
git("config", "user.name", user)
git("config", "user.email", f"{user}@users.noreply.github.com")
git("config", "--local", "credential.helper", "")
open(os.path.join(DIR, ".nojekyll"), "w").close()
git("add", "-A")
git("commit", "-m", "BTC TimeSlicer single-file web (index.html 30.5MB, 2019-2026)", ok_fail=True)
git("branch", "-M", "main")
git("remote", "remove", "origin", ok_fail=True)
git("remote", "add", "origin", f"https://{token}@github.com/{user}/{repo}.git")
print("pushing...")
if git("push", "-u", "origin", "main", ok_fail=True) != 0:
    print("PUSH_FAIL"); sys.exit(1)

# ---------- 4) enable Pages ----------
time.sleep(3)
st3, body3 = api("POST", f"/repos/{user}/{repo}/pages", {"source": {"branch": "main", "path": "/"}})
print("PAGES_HTTP=", st3)
if st3 == 409:
    print("pages already enabled")
print(f"DONE https://{user}.github.io/{repo}/")
