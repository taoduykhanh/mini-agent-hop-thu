# -*- coding: utf-8 -*-
"""t025: server offline treo truoc khi mo cong 8021, khong in log.
Chay server.py kem faulthandler: sau 60 giay tu in stack dang ket o dau roi thoat.
Kem thong tin file cache + bundle tren PC. Bao cao ket_qua/t025_server_treo.txt."""
import base64
import datetime
import glob
import json
import os
import subprocess
import sys

BASE = os.getcwd()
LUA = os.path.join(BASE, "lua_inject")
OFF = os.path.join(LUA, "offline_server")
dong = []


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


p("Bao cao t025 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

# giet server.py dang treo
r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
     "Where-Object { $_.CommandLine -match 'server\\.py' } | "
     "ForEach-Object { Stop-Process -Id $_.ProcessId -Force; $_.ProcessId }"],
    capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
p("Da giet server treo pid: %s" % (r.stdout or "").strip())

p("")
p("===== File cache / cau hinh / bundle tren PC =====")
for fp in sorted(glob.glob(os.path.join(OFF, "*cache*")) +
                 glob.glob(os.path.join(OFF, "cau_hinh.json")) +
                 glob.glob(os.path.join(LUA, "lua.u3d.v*"))):
    try:
        p("%s  %d byte  sua %s" % (
            fp, os.path.getsize(fp),
            datetime.datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%Y-%m-%d %H:%M")))
    except Exception as e:
        p("%s: %s" % (fp, e))

# chay server kem bat vet: 60 giay khong xong thi in stack + thoat
wrapper = (
    "import faulthandler, runpy, sys\n"
    "faulthandler.dump_traceback_later(60, exit=True)\n"
    "sys.argv = ['server.py']\n"
    "runpy.run_path('server.py', run_name='__main__')\n"
)
p("")
p("===== Chay server kem bat vet (toi da 100 giay) =====")
try:
    r = subprocess.run([sys.executable, "-u", "-c", wrapper], cwd=OFF,
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=100)
    p("Ma thoat: %s" % r.returncode)
    p("--- stdout ---\n" + (r.stdout or "")[-4000:])
    p("--- stderr (stack neu treo) ---\n" + (r.stderr or "")[-6000:])
except subprocess.TimeoutExpired as e:
    p("Qua 100 giay van chua thoat")
    p("--- stdout ---\n" + ((e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or ""))[-4000:])
    p("--- stderr ---\n" + ((e.stderr or b"").decode("utf-8", "replace") if isinstance(e.stderr, bytes) else (e.stderr or ""))[-6000:])

txt = "\n".join(dong)


def ghi_file_repo(path_repo, noi_dung, message):
    import requests
    cfg = {}
    p_cfg = os.path.join(BASE, "config.json")
    if os.path.exists(p_cfg):
        cfg = json.load(open(p_cfg, encoding="utf-8"))
    token = cfg.get("github_token", "")
    if not token or token.startswith("DÁN"):
        raise RuntimeError("khong co github_token")
    h = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json"}
    url = ("https://api.github.com/repos/taoduykhanh/mini-agent-hop-thu"
           "/contents/" + path_repo)
    r = requests.get(url + "?ref=main", headers=h, timeout=20)
    payload = {"message": message, "branch": "main",
               "content": base64.b64encode(noi_dung.encode("utf-8")).decode()}
    if r.status_code == 200:
        payload["sha"] = r.json()["sha"]
    r2 = requests.put(url, headers=h, json=payload, timeout=30)
    if r2.status_code not in (200, 201):
        raise RuntimeError("ghi repo loi %s" % r2.status_code)


da_upload = "khong"
try:
    ghi_file_repo("ket_qua/t025_server_treo.txt", txt,
                  "t025: bao cao server offline treo o dau")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t025: upload=%s" % da_upload, flush=True)
