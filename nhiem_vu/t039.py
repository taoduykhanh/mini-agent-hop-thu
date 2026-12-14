# -*- coding: utf-8 -*-
"""t039: trich than ham OnWearEquip (roleequiputility) + cac cho EquipTransfer trong
meequipcontroller/forgedata/bag_equipinfoui. Bao cao ket_qua/t039_chuyen2.txt."""
import base64
import datetime
import json
import os

BASE = os.getcwd()
SRC = os.path.join(BASE, "lua_inject", "src_lua")
dong = []


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


p("Bao cao t039 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


def trich(rel, tu_khoa, truoc=2, sau=40, gioi_han=4):
    fp = os.path.join(SRC, rel)
    if not os.path.exists(fp):
        p("THIEU " + rel)
        return
    lines = open(fp, encoding="utf-8", errors="replace").read().splitlines()
    p("")
    p("===== %s :: %s (tong %d dong) =====" % (rel, tu_khoa, len(lines)))
    n = 0
    for i, l in enumerate(lines):
        if tu_khoa in l and n < gioi_han:
            n += 1
            for j in range(max(0, i - truoc), min(len(lines), i + sau)):
                p("%d: %s" % (j + 1, lines[j][:230]))
            p("---")


trich(os.path.join("utility", "roleequiputility.lua"), "OnWearEquip", 2, 80, 2)
trich(os.path.join("gamecontroller", "meequipcontroller.lua"), "EquipTransfer", 3, 30, 4)
trich(os.path.join("gamemodel", "forgedata.lua"), "EquipTransfer", 3, 30, 4)
trich(os.path.join("gameui", "bag_equipinfoui.lua"), "EquipTransfer", 3, 30, 4)
trich(os.path.join("gameconst", "itemenum.lua"), "EquipTransfer", 2, 6, 4)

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
    ghi_file_repo("ket_qua/t039_chuyen2.txt", txt, "t039: OnWearEquip + EquipTransfer")
    da = "co"
except Exception as e:
    p("(loi upload: %s)" % e)
print("XONG t039: upload=%s" % da, flush=True)
