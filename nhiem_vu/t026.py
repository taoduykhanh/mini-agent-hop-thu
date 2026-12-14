# -*- coding: utf-8 -*-
"""t026: bat server offline that (chay truc tiep thi len, khoi dong tach roi kieu cu thi treo).
Thu lan luot: (1) Popen CREATE_NO_WINDOW, (2) PowerShell Start-Process Hidden.
Moi cach cho toi da 90 giay kiem tra cong 8021 + log. Cach nao len thi giu nguyen chay.
Bao cao ket_qua/t026_bat_server.txt. Dong cuoi la tom tat."""
import base64
import datetime
import json
import os
import socket
import subprocess
import sys
import time

BASE = os.getcwd()
OFF = os.path.join(BASE, "lua_inject", "offline_server")
LOG = os.path.join(OFF, "server_muse.log")
dong = []


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


def cong_dang_nghe(cong=8021):
    s = socket.socket()
    s.settimeout(2)
    try:
        return s.connect_ex(("127.0.0.1", cong)) == 0
    finally:
        s.close()


def cho_cong(giay=90):
    for i in range(giay // 2):
        if cong_dang_nghe():
            return True
        time.sleep(2)
    return cong_dang_nghe()


def log_cuoi(n=15):
    try:
        return "\n".join(open(LOG, encoding="utf-8", errors="ignore").read().splitlines()[-n:])
    except Exception as e:
        return "(khong doc duoc log: %s)" % e


def giet_server():
    subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
         "Where-Object { $_.CommandLine -match 'server\\.py' } | "
         "ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    time.sleep(2)


p("Bao cao t026 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
p("Cong 8021 truoc: %s" % cong_dang_nghe())
cach_len = ""

if not cong_dang_nghe():
    giet_server()
    # Cach 1: CREATE_NO_WINDOW
    p("")
    p("--- Cach 1: Popen CREATE_NO_WINDOW ---")
    log_f = open(LOG, "ab")
    proc = subprocess.Popen(
        [sys.executable, "-u", "server.py"], cwd=OFF,
        stdout=log_f, stderr=subprocess.STDOUT,
        creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP)
    p("pid=%s" % proc.pid)
    if cho_cong(90):
        cach_len = "CREATE_NO_WINDOW"
    else:
        p("Cach 1 khong len (pid song=%s), log:\n%s" % (proc.poll() is None, log_cuoi()))
        giet_server()
        # Cach 2: PowerShell Start-Process Hidden
        p("")
        p("--- Cach 2: Start-Process Hidden ---")
        ps = ("Start-Process -FilePath '%s' -ArgumentList '-u','server.py' "
              "-WorkingDirectory '%s' -WindowStyle Hidden "
              "-RedirectStandardOutput '%s' -RedirectStandardError '%s'"
              % (sys.executable, OFF, LOG, os.path.join(OFF, "server_muse.err.log")))
        r = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=60)
        p("Start-Process: %s %s" % (r.returncode, (r.stdout or "") + (r.stderr or "")))
        if cho_cong(90):
            cach_len = "Start-Process Hidden"
        else:
            p("Cach 2 cung khong len, log:\n%s" % log_cuoi())
            err = os.path.join(OFF, "server_muse.err.log")
            if os.path.exists(err):
                p("err log:\n" + open(err, encoding="utf-8", errors="ignore").read()[-2000:])
else:
    cach_len = "da chay san"

p("")
p("Cong 8021 dang nghe: %s | cach len: %s" % (cong_dang_nghe(), cach_len))
if cong_dang_nghe():
    p("Cho 45 giay xem client noi vao...")
    time.sleep(45)
    p("Log server (20 dong cuoi):\n" + log_cuoi(20))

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
    ghi_file_repo("ket_qua/t026_bat_server.txt", txt,
                  "t026: bao cao bat server offline")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t026: server8021=%s cach=%s upload=%s"
      % (cong_dang_nghe(), cach_len, da_upload), flush=True)
