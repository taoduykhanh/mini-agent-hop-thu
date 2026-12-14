# -*- coding: utf-8 -*-
"""t027: va lai tab6 sau khi user cap nhat game (bundle stock ghi de ban va).
Keo bundle tab6 ve kiem tra md5, va neu can, push ban va + khanh_offline.lua,
mo lai game tab6, kiem tra log moc + log server (dang nhap tab3/tab6).
Bao cao ket_qua/t027_va_tab6.txt. Dong cuoi la tom tat."""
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


p("Bao cao t027 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
p("Server 8021 dang nghe: %s" % cong_dang_nghe())

serial6 = "emulator-5566"
rc, out = adb(serial6, "get-state", timeout=20)
p("get-state tab6: %s" % out.strip())
rc, out = adb(serial6, "shell", "ls -la %s/Bundles/lua.u3d.v* %s/khanh_auto.lua 2>&1" % (FILES, FILES))
p("bundle + khanh_auto tab6:\n" + out)
cac_ban = sorted(set(int(x) for x in re.findall(r"lua\.u3d\.v(\d+)(?![\w.])", out)))
tab6_xong = False
if cac_ban:
    ver = max(cac_ban)
    p("Bundle cao nhat tab6: v%d" % ver)
    bundle_dev = "%s/Bundles/lua.u3d.v%d" % (FILES, ver)
    bundle_pc = os.path.join(LUA, "lua.u3d.v%d" % ver)
    patched_pc = bundle_pc + ".patched"
    tam = bundle_pc + ".pull_tam"
    rc, out = adb(serial6, "pull", bundle_dev, tam, timeout=300)
    p("pull: %s" % out.strip()[-200:])
    if rc == 0 and os.path.exists(tam):
        if os.path.exists(patched_pc) and md5_file(patched_pc) == md5_file(tam):
            os.remove(tam)
            p("Bundle tab6 DA la ban va san")
        elif os.path.exists(bundle_pc) and md5_file(bundle_pc) == md5_file(tam):
            os.remove(tam)
            p("Bundle tab6 la ban goc tren PC")
        else:
            os.replace(tam, bundle_pc)
            if os.path.exists(patched_pc):
                os.remove(patched_pc)
            p("Bundle tab6 khac ban tren PC, da cap nhat ban goc, se va lai")
        if not os.path.exists(patched_pc):
            r = subprocess.run([sys.executable, os.path.join(LUA, "va_bundle.py"), bundle_pc],
                               cwd=LUA, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=600)
            p("va_bundle.py:\n" + ((r.stdout or "") + (r.stderr or ""))[-1200:])
        if os.path.exists(patched_pc):
            adb(serial6, "shell", "cp -n %s %s.goc" % (bundle_dev, bundle_dev))
            rc, out = adb(serial6, "push", patched_pc, bundle_dev, timeout=300)
            p("push bundle va: %s" % out.strip()[-200:])
            rc, out = adb(serial6, "push", os.path.join(OFF, "khanh_offline.lua"),
                          FILES + "/khanh_auto.lua", timeout=120)
            p("push khanh_offline: %s" % out.strip()[-200:])
            adb(serial6, "shell", "rm -f %s/khanh_cho_cap_nhat.flag" % FILES)
            tab6_xong = True
else:
    p("Khong thay bundle tren tab6")

if tab6_xong:
    adb(serial6, "shell", "am force-stop %s" % PKG, timeout=60)
    time.sleep(2)
    adb(serial6, "shell", "monkey -p %s -c android.intent.category.LAUNCHER 1" % PKG, timeout=60)
    time.sleep(60)
    rc, out = adb(serial6, "shell", "pidof %s" % PKG)
    p("pid game tab6: %s" % out.strip())
    rc, out = adb(serial6, "shell", "tail -12 %s/khanh_offline_log.txt 2>&1" % FILES)
    p("Log moc tab6:\n" + out[:2000])

p("")
p("===== Log server (25 dong cuoi) =====")
log_fp = os.path.join(OFF, "server_muse.log")
if os.path.exists(log_fp):
    p("\n".join(open(log_fp, encoding="utf-8", errors="ignore").read().splitlines()[-25:]))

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
    ghi_file_repo("ket_qua/t027_va_tab6.txt", txt,
                  "t027: bao cao va lai tab6")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t027: server8021=%s tab6_va=%s upload=%s"
      % (cong_dang_nghe(), tab6_xong, da_upload), flush=True)
