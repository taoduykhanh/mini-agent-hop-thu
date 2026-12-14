# -*- coding: utf-8 -*-
"""t023: bat server offline (cong 8021) + va bundle tab6 + mo lai game tab3/tab6.
- Server chua chay thi khoi dong tach roi (song sau khi nhiem vu ket thuc), log server_muse.log.
- Tab6: cho toi da 5 phut may ao LDPlayer-6 chay (user dang mo), roi va nhu t022.
- Server len xong: mo lai game tab3 (dang cho ket noi) + tab6, kiem tra log moc + log server.
Bao cao tu tai len ket_qua/t023_server_tab6.txt. Dong cuoi la tom tat."""
import base64
import datetime
import hashlib
import json
import os
import re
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


def md5_file(fp):
    h = hashlib.md5()
    with open(fp, "rb") as f:
        for khoi in iter(lambda: f.read(1 << 20), b""):
            h.update(khoi)
    return h.hexdigest()


def cong_dang_nghe(cong=8021):
    s = socket.socket()
    s.settimeout(2)
    try:
        return s.connect_ex(("127.0.0.1", cong)) == 0
    finally:
        s.close()


def tim_may(so):
    for m in duong_dan.ds_may_ao():
        if isinstance(m, dict) and str(m.get("so")) == str(so):
            return m
    return None


def serial_cua(m):
    if not m:
        return None
    for khoa in ("serial", "adb_serial", "cong_adb", "port", "cong"):
        v = m.get(khoa)
        if v:
            v = str(v)
            return v if v.startswith("emulator-") else "emulator-%s" % (int(v) - 1 if v.isdigit() and int(v) % 2 == 1 else v)
    # suy tu chi so: LDPlayer9 so n -> emulator-(5554 + 2n)
    if m.get("chay") and str(m.get("so", "")).isdigit():
        return "emulator-%d" % (5554 + 2 * int(m["so"]))
    return None


p("Bao cao t023 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

# ===== 1. Bat server offline =====
if cong_dang_nghe():
    p("Server offline: cong 8021 DA dang nghe (khong bat trung)")
else:
    log_fp = os.path.join(OFF, "server_muse.log")
    log_f = open(log_fp, "ab")
    proc = subprocess.Popen(
        [sys.executable, "server.py"], cwd=OFF,
        stdout=log_f, stderr=subprocess.STDOUT,
        creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)
    p("Da khoi dong server offline pid=%s, log %s" % (proc.pid, log_fp))
    for i in range(30):
        time.sleep(2)
        if cong_dang_nghe():
            break
        if proc.poll() is not None:
            break
    p("Cong 8021 dang nghe: %s (pid song: %s)" % (cong_dang_nghe(), proc.poll() is None))
    try:
        cuoi = open(log_fp, encoding="utf-8", errors="ignore").read().splitlines()[-20:]
        p("Log server (20 dong cuoi):\n" + "\n".join(cuoi))
    except Exception as e:
        p("Khong doc duoc log server: %s" % e)

# ===== 2. Va tab6 (cho may ao chay toi da 5 phut) =====
p("")
p("########## TAB 6 ##########")
m6 = None
for i in range(60):
    m6 = tim_may(6)
    if m6 and m6.get("chay"):
        break
    if i == 0:
        p("LDPlayer-6 chua chay, cho user mo (toi da 5 phut)...")
    time.sleep(5)
serial6 = serial_cua(m6)
p("May ao 6: %s | serial: %s" % (str(m6)[:200], serial6))
tab6_xong = False
if m6 and m6.get("chay") and serial6:
    # cho adb san sang
    for i in range(24):
        rc, out = adb(serial6, "get-state", timeout=20)
        if "device" in out:
            break
        time.sleep(5)
    p("get-state tab6: %s" % out.strip())
    rc, out = adb(serial6, "shell",
                  "ls %s/Bundles/lua.u3d.v* 2>/dev/null; ls -la %s/khanh_auto.lua 2>&1" % (FILES, FILES))
    p("bundle + khanh_auto tab6:\n" + out)
    cac_ban = sorted(set(int(x) for x in re.findall(r"lua\.u3d\.v(\d+)", out)))
    if cac_ban:
        ver = max(cac_ban)
        bundle_dev = "%s/Bundles/lua.u3d.v%d" % (FILES, ver)
        bundle_pc = os.path.join(LUA, "lua.u3d.v%d" % ver)
        patched_pc = bundle_pc + ".patched"
        # keo ve kiem tra md5; chua co ban va thi va
        tam = bundle_pc + ".pull_tam"
        rc, out = adb(serial6, "pull", bundle_dev, tam, timeout=300)
        p("pull bundle tab6 v%d: %s" % (ver, out.strip()[-200:]))
        if rc == 0 and os.path.exists(tam):
            if os.path.exists(bundle_pc) and md5_file(bundle_pc) == md5_file(tam):
                os.remove(tam)
                p("Bundle tab6 giong ban goc tren PC")
            else:
                os.replace(tam, bundle_pc)
                if os.path.exists(patched_pc):
                    os.remove(patched_pc)   # goc khac -> va lai
                p("Bundle tab6 khac ban tren PC, da cap nhat ban goc")
            if not os.path.exists(patched_pc):
                r = subprocess.run([sys.executable, os.path.join(LUA, "va_bundle.py"), bundle_pc],
                                   cwd=LUA, capture_output=True, text=True, encoding="utf-8",
                                   errors="replace", timeout=600)
                p("va_bundle.py:\n" + ((r.stdout or "") + (r.stderr or ""))[-1500:])
            if os.path.exists(patched_pc):
                adb(serial6, "shell", "cp -n %s %s.goc" % (bundle_dev, bundle_dev))
                rc, out = adb(serial6, "push", patched_pc, bundle_dev, timeout=300)
                p("push bundle va tab6: %s" % out.strip()[-200:])
                rc, out = adb(serial6, "push", os.path.join(OFF, "khanh_offline.lua"),
                              FILES + "/khanh_auto.lua", timeout=120)
                p("push khanh_offline tab6: %s" % out.strip()[-200:])
                adb(serial6, "shell", "rm -f %s/khanh_cho_cap_nhat.flag" % FILES)
                tab6_xong = True
    else:
        p("Khong thay bundle tren tab6")
else:
    p("Tab6 van chua chay sau 5 phut -> chua va duoc")

# ===== 3. Mo lai game tab3 + tab6, kiem tra log =====
for so, serial, lam in ((3, serial_cua(tim_may(3)), True), (6, serial6, tab6_xong)):
    if not lam or not serial:
        continue
    p("")
    p("--- Mo lai game tab%d (%s) ---" % (so, serial))
    adb(serial, "shell", "am force-stop %s" % PKG, timeout=60)
    time.sleep(2)
    adb(serial, "shell", "monkey -p %s -c android.intent.category.LAUNCHER 1" % PKG, timeout=60)
    time.sleep(60)
    rc, out = adb(serial, "shell", "tail -12 %s/khanh_offline_log.txt 2>&1" % FILES)
    p("Log moc tab%d:\n%s" % (so, out[:2000]))
    rc, out = adb(serial, "shell", "pidof %s" % PKG)
    p("pid game tab%d: %s" % (so, out.strip()))

p("")
p("===== Log server offline moi nhat =====")
for ten in ("server_muse.log", "server_tab3.log"):
    fp = os.path.join(OFF, ten)
    if os.path.exists(fp):
        try:
            cuoi = open(fp, encoding="utf-8", errors="ignore").read().splitlines()[-15:]
            p("--- %s\n%s" % (ten, "\n".join(cuoi)))
        except Exception as e:
            p("%s: %s" % (ten, e))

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
    ghi_file_repo("ket_qua/t023_server_tab6.txt", txt,
                  "t023: bao cao bat server offline + va tab6")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t023: server8021=%s tab6_va=%s upload=%s"
      % (cong_dang_nghe(), tab6_xong, da_upload), flush=True)
