# -*- coding: utf-8 -*-
"""t038: tra luong chuyen cuong hoa khi mac trang bi (OnWearEquip -> hop thoai 'chuyen ngay'?).
Grep src_lua. Bao cao ket_qua/t038_chuyen.txt."""
import base64
import datetime
import json
import os
import re

BASE = os.getcwd()
SRC = os.path.join(BASE, "lua_inject", "src_lua")
dong = []


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


p("Bao cao t038 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
MAU = ["OnWearEquip", "chuyển ngay", "Chuyển Ngay", "transferStrengthen", "StrengthenTransfer",
       "ReqWearEquip", "wearEquip", "EquipTransfer", "transferEquip"]
dem = {}
for root, _, files in os.walk(SRC):
    for fn in files:
        if not fn.endswith(".lua"):
            continue
        fp = os.path.join(root, fn)
        try:
            txt = open(fp, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        for mau in MAU:
            if mau in txt:
                dem.setdefault(mau, []).append(os.path.relpath(fp, SRC))
for mau in MAU:
    ds = dem.get(mau, [])
    p("%s: %d file %s" % (mau, len(ds), ds[:8]))


def trich(rel, tu_khoa, truoc=3, sau=25, gioi_han=3):
    fp = os.path.join(SRC, rel)
    lines = open(fp, encoding="utf-8", errors="replace").read().splitlines()
    p("")
    p("===== %s :: %s =====" % (rel, tu_khoa))
    n = 0
    for i, l in enumerate(lines):
        if tu_khoa in l and n < gioi_han:
            n += 1
            for j in range(max(0, i - truoc), min(len(lines), i + sau)):
                p("%d: %s" % (j + 1, lines[j][:220]))
            p("---")


# file chua OnWearEquip dinh nghia
for rel in dem.get("OnWearEquip", [])[:4]:
    trich(rel, "function", 0, 1, 1)
    trich(rel, "OnWearEquip", 2, 30, 2)
for rel in dem.get("chuyển ngay", [])[:3] + dem.get("Chuyển Ngay", [])[:3]:
    trich(rel, "huyển", 5, 20, 2)

txt = "\n".join(dong)
if len(txt) > 70000:
    txt = txt[:70000] + "\n...(cat bot)"


def ghi_file_repo(path_repo, noi_dung, message):
    import requests
    cfg = json.load(open(os.path.join(BASE, "config.json"), encoding="utf-8"))
    h = {"Authorization": "Bearer " + cfg.get("github_token", ""), "Accept": "application/vnd.github+json"}
    url = "https://api.github.com/repos/taoduykhanh/mini-agent-hop-thu/contents/" + path_repo
    r = requests.get(url + "?ref=main", headers=h, timeout=20)
    payload = {"message": message, "branch": "main",
               "content": base64.b64encode(noi_dung.encode("utf-8")).decode()}
    if r.status_code == 200:
        payload["sha"] = r.json()["sha"]
    r2 = requests.put(url, headers=h, json=payload, timeout=30)
    if r2.status_code not in (200, 201):
        raise RuntimeError("ghi repo loi %s" % r2.status_code)


da = "khong"
try:
    ghi_file_repo("ket_qua/t038_chuyen.txt", txt, "t038: luong chuyen cuong hoa khi mac")
    da = "co"
except Exception as e:
    p("(loi upload: %s)" % e)
print("XONG t038: upload=%s" % da, flush=True)
