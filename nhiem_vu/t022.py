# -*- coding: utf-8 -*-
"""t022: va lai bundle cho tab3 + tab6 sau khi game ep cap nhat (mat offline).
Quy trinh theo README offline_server (tien le 20/11 v407->v415):
  adb pull bundle moi -> python va_bundle.py -> day ban .patched lai
  + dam bao files/khanh_auto.lua la khanh_offline.lua + xoa co cho cap nhat
  -> mo lai game -> kiem tra khanh_offline_log.txt.
Chi dung vao tab3/tab6. Sao luu bundle goc tren may ao (.goc) truoc khi ghi de.
Bao cao tu tai len ket_qua/t022_va_offline.txt. Dong cuoi la tom tat."""
import base64
import datetime
import hashlib
import json
import os
import re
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
try:
    import duong_dan
    ADB = duong_dan.ADB
except Exception as e:
    ADB = None
    p("Khong import duoc duong_dan: %s" % e)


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


p("Bao cao t022 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
p("ADB: %s (ton tai: %s)" % (ADB, bool(ADB) and os.path.exists(ADB)))
if not ADB or not os.path.exists(ADB):
    print("XONG t022: DUNG - khong tim thay adb.exe qua duong_dan.py", flush=True)
    sys.exit(0)

# ===== Danh sach may ao =====
p("")
p("===== May ao LDPlayer =====")
may_ao = []
try:
    may_ao = duong_dan.ds_may_ao()
except Exception as e:
    p("ds_may_ao loi: %s" % e)
for m in may_ao:
    p(str(m)[:300])
rc, out = adb(None, "devices", timeout=30)
p("adb devices:\n" + out)

# Tim tab3 / tab6: chi so 3 va 6, hoac ten ket thuc -3 / -6 / " 3" / " 6"
def tim_tab(so):
    ung = []
    for m in may_ao:
        if not isinstance(m, dict):
            continue
        idx = m.get("idx", m.get("index", m.get("id")))
        ten = str(m.get("ten") or m.get("name") or "")
        if str(idx) == str(so) or re.search(r"[-_ ]%d$" % so, ten):
            ung.append(m)
    return ung


def serial_cua(m):
    for khoa in ("serial", "adb_serial", "cong_adb", "port", "cong"):
        v = m.get(khoa)
        if v:
            v = str(v)
            return v if v.startswith("emulator-") else "emulator-%s" % (int(v) - 1 if v.isdigit() and int(v) % 2 == 1 else v)
    return None


ket_qua_tab = {}
bundle_da_va = {}   # version -> duong dan .patched tren PC (dung chung 2 tab neu cung ban)

for so in (3, 6):
    p("")
    p("########## TAB %d ##########" % so)
    ung = tim_tab(so)
    if len(ung) != 1:
        p("Khong xac dinh duy nhat tab%d (thay %d ung vien) -> BO QUA tab nay" % (so, len(ung)))
        ket_qua_tab[so] = "khong xac dinh duoc may ao"
        continue
    m = ung[0]
    serial = serial_cua(m)
    p("May ao: %s | serial: %s" % (str(m)[:200], serial))
    if not serial:
        ket_qua_tab[so] = "khong biet serial"
        continue
    rc, out = adb(serial, "get-state", timeout=30)
    p("get-state: %s" % out.strip())
    if "device" not in out:
        ket_qua_tab[so] = "may ao chua chay / adb khong noi duoc"
        continue

    # Trang thai hien tai tren may ao
    rc, out = adb(serial, "shell", "ls -la %s %s/Bundles 2>&1 | head -60" % (FILES, FILES))
    p("ls files + Bundles:\n" + out[:3000])
    rc, out = adb(serial, "shell",
                  "ls %s/Bundles/lua.u3d.v* 2>/dev/null; ls -la %s/khanh_auto.lua %s/khanh_cho_cap_nhat.flag 2>&1"
                  % (FILES, FILES, FILES))
    p("bundle + khanh_auto:\n" + out)
    cac_ban = sorted(set(int(x) for x in re.findall(r"lua\.u3d\.v(\d+)", out)))
    if not cac_ban:
        ket_qua_tab[so] = "khong thay bundle lua.u3d.v* tren may ao"
        continue
    ver = max(cac_ban)
    bundle_dev = "%s/Bundles/lua.u3d.v%d" % (FILES, ver)
    p("Bundle hien tai: v%d (%s)" % (ver, bundle_dev))

    # Keo bundle ve PC (neu chua co hoac khac md5)
    bundle_pc = os.path.join(LUA, "lua.u3d.v%d" % ver)
    tam = bundle_pc + ".pull_tam"
    rc, out = adb(serial, "pull", bundle_dev, tam, timeout=300)
    p("adb pull: %s" % out.strip()[-300:])
    if rc != 0 or not os.path.exists(tam):
        ket_qua_tab[so] = "pull bundle loi"
        continue
    md5_dev = md5_file(tam)
    if os.path.exists(bundle_pc) and md5_file(bundle_pc) == md5_dev:
        os.remove(tam)
        p("Bundle tren PC da giong ban tren may ao (md5 %s)" % md5_dev)
    else:
        if os.path.exists(bundle_pc):
            p("CANH BAO: bundle v%d tren PC khac ban tren may ao - giu ban tren may ao lam goc" % ver)
        os.replace(tam, bundle_pc)
        p("Da luu bundle goc v%d ve PC (md5 %s)" % (ver, md5_dev))

    # Va bundle (neu chua va ban nay)
    patched_pc = bundle_pc + ".patched"
    if ver in bundle_da_va:
        patched_pc = bundle_da_va[ver]
    else:
        r = subprocess.run([sys.executable, os.path.join(LUA, "va_bundle.py"), bundle_pc],
                           cwd=LUA, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=600)
        p("va_bundle.py:\n" + ((r.stdout or "") + (r.stderr or ""))[-2000:])
        if r.returncode != 0 or not os.path.exists(patched_pc):
            ket_qua_tab[so] = "va_bundle.py loi"
            continue
        bundle_da_va[ver] = patched_pc
    p("Bundle da va: %s (md5 %s)" % (patched_pc, md5_file(patched_pc)))

    # Sao luu bundle goc tren may ao roi day ban va len
    rc, out = adb(serial, "shell",
                  "cp -n %s %s.goc 2>&1; ls -la %s.goc" % (bundle_dev, bundle_dev, bundle_dev))
    p("Sao luu .goc tren may ao: %s" % out.strip()[-300:])
    rc, out = adb(serial, "push", patched_pc, bundle_dev, timeout=300)
    p("adb push bundle va: %s" % out.strip()[-300:])
    if rc != 0:
        ket_qua_tab[so] = "push bundle va loi"
        continue

    # khanh_auto.lua phai la ban offline; xoa co cho cap nhat
    offline_lua = os.path.join(OFF, "khanh_offline.lua")
    rc, out = adb(serial, "shell", "wc -c %s/khanh_auto.lua 2>&1" % FILES)
    p("khanh_auto.lua tren may ao: %s (ban offline tren PC: %d byte)"
      % (out.strip(), os.path.getsize(offline_lua)))
    rc, out = adb(serial, "push", offline_lua, FILES + "/khanh_auto.lua", timeout=120)
    p("push khanh_offline.lua -> khanh_auto.lua: %s" % out.strip()[-200:])
    rc, out = adb(serial, "shell", "rm -f %s/khanh_cho_cap_nhat.flag; echo da-xoa-co" % FILES)
    p(out.strip())

    # Mo lai game + kiem tra log moc
    adb(serial, "shell", "am force-stop %s" % PKG, timeout=60)
    time.sleep(2)
    rc, out = adb(serial, "shell",
                  "monkey -p %s -c android.intent.category.LAUNCHER 1" % PKG, timeout=60)
    p("Mo game: %s" % out.strip()[-200:])
    p("Cho 75 giay cho game nap...")
    time.sleep(75)
    rc, out = adb(serial, "shell", "tail -30 %s/khanh_offline_log.txt 2>&1" % FILES)
    p("khanh_offline_log.txt (30 dong cuoi):\n" + out[:3000])
    rc, out = adb(serial, "shell", "pidof %s" % PKG)
    p("pid game: %s" % out.strip())
    ket_qua_tab[so] = "da va bundle v%d + day khanh_offline + mo lai game" % ver

# Server offline co dang chay khong (cong 8021)
p("")
p("===== Server offline (cong 8021) =====")
try:
    r = subprocess.run(["netstat", "-ano"], capture_output=True, text=True, timeout=30)
    dong8021 = [l for l in (r.stdout or "").splitlines() if ":8021" in l]
    p("\n".join(dong8021) if dong8021 else "(khong thay cong 8021 dang nghe - server offline chua chay?)")
except Exception as e:
    p("netstat loi: %s" % e)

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
    ghi_file_repo("ket_qua/t022_va_offline.txt", txt,
                  "t022: bao cao va lai bundle tab3/tab6")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t022: tab3=[%s] tab6=[%s] upload=%s"
      % (ket_qua_tab.get(3), ket_qua_tab.get(6), da_upload), flush=True)
