# -*- coding: utf-8 -*-
"""t024: xu ly tiep - server offline chua nghe cong 8021 + game tab6 chua len.
1. Kiem tra server pid cu / cong 8021 / log. Chua nghe ma pid song lau -> giet,
   khoi dong lai bang python -u, theo doi log 3 phut xem ket o buoc nap nao.
2. Tab6: mo lai game, kiem tra pid + log moc + logcat neu sap.
3. Tab3: kiem tra game + log server co ket noi chua.
Bao cao tu tai len ket_qua/t024_server_tab6.txt. Dong cuoi la tom tat."""
import base64
import datetime
import json
import os
import socket
import subprocess
import sys
import time

BASE = os.getcwd()
LUA = os.path.join(BASE, "lua_inject")
OFF = os.path.join(LUA, "offline_server")
PKG = "vng.games.mu.webzen.online"
FILES = "/sdcard/Android/data/%s/files" % PKG
dong = []


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


sys.path.insert(0, LUA)
import duong_dan
ADB = duong_dan.ADB


def adb(serial, *args, timeout=120):
    cmd = [ADB] + (["-s", serial] if serial else []) + list(args)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def cong_dang_nghe(cong=8021):
    s = socket.socket()
    s.settimeout(2)
    try:
        return s.connect_ex(("127.0.0.1", cong)) == 0
    finally:
        s.close()


def serial_cua(so):
    for m in duong_dan.ds_may_ao():
        if isinstance(m, dict) and str(m.get("so")) == str(so) and m.get("chay"):
            return "emulator-%d" % (5554 + 2 * so)
    return None


p("Bao cao t024 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

# ===== 1. Server offline =====
p("")
p("===== Server offline =====")
p("Cong 8021 dang nghe: %s" % cong_dang_nghe())
log_fp = os.path.join(OFF, "server_muse.log")
if os.path.exists(log_fp):
    p("server_muse.log %d byte, sua %s" % (
        os.path.getsize(log_fp),
        datetime.datetime.fromtimestamp(os.path.getmtime(log_fp)).strftime("%H:%M:%S")))
    cuoi = open(log_fp, encoding="utf-8", errors="ignore").read().splitlines()[-25:]
    p("Log server (25 dong cuoi):\n" + "\n".join(cuoi))
# tien trinh python dang chay server.py
r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
     "Where-Object { $_.CommandLine -match 'server\\.py' } | "
     "Select-Object ProcessId, CreationDate, CommandLine | Format-List"],
    capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
p("Tien trinh server.py:\n" + ((r.stdout or "") + (r.stderr or ""))[:1500])

if not cong_dang_nghe():
    # giet tien trinh server.py cu (chi dung server.py trong offline_server)
    r = subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
         "Where-Object { $_.CommandLine -match 'server\\.py' } | "
         "ForEach-Object { Stop-Process -Id $_.ProcessId -Force; $_.ProcessId }"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    p("Da giet server cu pid: %s" % (r.stdout or "").strip())
    time.sleep(2)
    log_f = open(log_fp, "ab")
    proc = subprocess.Popen(
        [sys.executable, "-u", "server.py"], cwd=OFF,
        stdout=log_f, stderr=subprocess.STDOUT,
        creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)
    p("Khoi dong lai server pid=%s (python -u)" % proc.pid)
    for i in range(90):   # toi da 3 phut
        time.sleep(2)
        if cong_dang_nghe() or proc.poll() is not None:
            break
    p("Sau khoi dong lai: cong 8021 nghe=%s pid song=%s"
      % (cong_dang_nghe(), proc.poll() is None))
    cuoi = open(log_fp, encoding="utf-8", errors="ignore").read().splitlines()[-30:]
    p("Log server sau khoi dong lai (30 dong cuoi):\n" + "\n".join(cuoi))

# ===== 2. Game tab6 + tab3 =====
for so in (6, 3):
    serial = serial_cua(so)
    p("")
    p("########## TAB %d (%s) ##########" % (so, serial))
    if not serial:
        p("May ao khong chay")
        continue
    rc, out = adb(serial, "shell", "pidof %s" % PKG)
    p("pid game truoc: %s" % out.strip())
    if not out.strip():
        adb(serial, "shell", "am force-stop %s" % PKG, timeout=60)
        time.sleep(2)
        rc, out = adb(serial, "shell",
                      "monkey -p %s -c android.intent.category.LAUNCHER 1" % PKG, timeout=60)
        p("monkey: %s" % out.strip()[-300:])
        time.sleep(60)
    rc, out = adb(serial, "shell", "pidof %s" % PKG)
    p("pid game sau: %s" % out.strip())
    rc, out = adb(serial, "shell", "tail -12 %s/khanh_offline_log.txt 2>&1" % FILES)
    p("Log moc tab%d:\n%s" % (so, out[:2000]))
    if not out.strip() or "pid game sau: \n" in dong[-1]:
        pass
    rc, pid_out = adb(serial, "shell", "pidof %s" % PKG)
    if not pid_out.strip():
        rc, out = adb(serial, "shell",
                      "logcat -d -t 300 2>/dev/null | grep -iE 'fatal|androidruntime|%s' | tail -20" % PKG,
                      timeout=60)
        p("logcat (sap?):\n" + out[:2500])

p("")
p("===== Log server cuoi cung =====")
if os.path.exists(log_fp):
    cuoi = open(log_fp, encoding="utf-8", errors="ignore").read().splitlines()[-20:]
    p("\n".join(cuoi))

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
    ghi_file_repo("ket_qua/t024_server_tab6.txt", txt,
                  "t024: bao cao server offline + game tab6")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t024: server8021=%s upload=%s" % (cong_dang_nghe(), da_upload), flush=True)
