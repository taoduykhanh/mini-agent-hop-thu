# -*- coding: utf-8 -*-
"""t021: chan doan mat offline sau khi game ep cap nhat (tab3, tab6). Chi DOC.
- File va bundle / offline hook / backup bundle-APK trong lua_inject
- Tu khoa cap nhat/phien ban trong khanh_offline.lua + offline_server/README.md
- Log offline_server gan day, adb devices, LDPlayer instances
Bao cao tu tai len ket_qua/t021_offline.txt. Dong cuoi la tom tat."""
import base64
import datetime
import glob
import json
import os
import re
import subprocess

BASE = os.getcwd()
LUA = os.path.join(BASE, "lua_inject")
OFF = os.path.join(LUA, "offline_server")
dong = []


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


def thong_tin_file(fp):
    try:
        st = os.stat(fp)
        return "%s | %d bytes | sua %s" % (
            fp, st.st_size,
            datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"))
    except Exception as e:
        return "%s | KHONG DOC DUOC (%s)" % (fp, e)


p("Bao cao t021 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
p("Thu muc agent: %s" % BASE)

p("")
p("===== File va bundle / offline hook =====")
for ten in ("va_bundle.py", "khanh_offline.lua", "khanh_auto.lua", "khanh_logic.lua"):
    p(thong_tin_file(os.path.join(LUA, ten)))
for ten in ("server.py", "README.md", "khanh_offline.lua"):
    p(thong_tin_file(os.path.join(OFF, ten)))

p("")
p("===== Backup bundle / APK (quet lua_inject, sau toi da 2 cap) =====")
mau = ["*.u3d*", "*.apk", "*bundle*", "*.bak", "*backup*"]
thay = []
for m in mau:
    thay += glob.glob(os.path.join(LUA, m))
    thay += glob.glob(os.path.join(LUA, "*", m))
    thay += glob.glob(os.path.join(BASE, m))
for fp in sorted(set(thay))[:60]:
    if os.path.isfile(fp):
        p(thong_tin_file(fp))
if not thay:
    p("(khong thay file backup bundle/APK nao)")

p("")
p("===== Tu khoa cap nhat / phien ban trong khanh_offline.lua =====")
for fp in (os.path.join(LUA, "khanh_offline.lua"), os.path.join(OFF, "khanh_offline.lua")):
    if not os.path.exists(fp):
        continue
    p("--- " + fp)
    try:
        lines = open(fp, encoding="utf-8", errors="ignore").read().splitlines()
    except Exception as e:
        p("loi doc: %s" % e)
        continue
    dem = 0
    for i, l in enumerate(lines):
        if re.search(r"cap.?nhat|update|version|phien.?ban|v40\d|bundle|hotfix|patch", l, re.I):
            p("%4d| %s" % (i + 1, l.strip()[:200]))
            dem += 1
            if dem >= 40:
                p("...(cat bot)")
                break
    if dem == 0:
        p("(khong co dong nao chua tu khoa)")

p("")
p("===== README offline_server: doan ve cap nhat / cai dat client =====")
readme = os.path.join(OFF, "README.md")
if os.path.exists(readme):
    lines = open(readme, encoding="utf-8", errors="ignore").read().splitlines()
    dem = 0
    for i, l in enumerate(lines):
        if re.search(r"cap nhat|update|phien ban|version|bundle|va_bundle|APK|tab3|tab6|LDPlayer", l, re.I):
            p("%4d| %s" % (i + 1, l.strip()[:200]))
            dem += 1
            if dem >= 60:
                p("...(cat bot)")
                break
else:
    p("(khong thay README)")

p("")
p("===== Log offline_server moi nhat =====")
logs = sorted(glob.glob(os.path.join(OFF, "*.log")) + glob.glob(os.path.join(OFF, "*.err.log")),
              key=lambda f: os.path.getmtime(f), reverse=True)
for fp in logs[:5]:
    p(thong_tin_file(fp))
    try:
        cuoi = open(fp, encoding="utf-8", errors="ignore").read().splitlines()[-15:]
        for l in cuoi:
            p("    " + l[:200])
    except Exception as e:
        p("    loi doc log: %s" % e)
if not logs:
    p("(khong co file log)")

p("")
p("===== adb devices =====")
for adb in ("adb", os.path.join(BASE, "adb.exe"),
            r"C:\LDPlayer\LDPlayer9\adb.exe", r"D:\LDPlayer\LDPlayer9\adb.exe"):
    try:
        r = subprocess.run([adb, "devices"], capture_output=True, text=True, timeout=20)
        p("$ %s devices\n%s%s" % (adb, r.stdout or "", r.stderr or ""))
        break
    except Exception as e:
        p("%s: %s" % (adb, e))

p("")
p("===== Thu muc chia se / state cac tab (20 file moi nhat) =====")
ung_vien = [os.path.join(BASE, "shared"), os.path.join(LUA, "shared"),
            os.path.join(os.path.expanduser("~"), "Documents")]
for thu_muc in ung_vien:
    if os.path.isdir(thu_muc):
        files = []
        for goc, _, fs in os.walk(thu_muc):
            for f in fs:
                fp = os.path.join(goc, f)
                try:
                    files.append((os.path.getmtime(fp), fp))
                except Exception:
                    pass
            if goc.count(os.sep) - thu_muc.count(os.sep) > 1:
                break
        for mt, fp in sorted(files, reverse=True)[:20]:
            p("%s | %s" % (datetime.datetime.fromtimestamp(mt).strftime("%m-%d %H:%M"), fp))
        break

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
    ghi_file_repo("ket_qua/t021_offline.txt", txt,
                  "t021: chan doan mat offline sau cap nhat")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t021: chan doan offline xong, upload bao cao=%s" % da_upload, flush=True)
