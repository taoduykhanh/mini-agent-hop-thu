# -*- coding: utf-8 -*-
"""t035: tra ma vat pham + o trang bi + hang shop cua Ngoc Cong / Ngoc Thu (tay phai).
Bao cao ket_qua/t035_ngoc.txt. Dong cuoi la tom tat."""
import base64
import datetime
import json
import os
import sys

BASE = os.getcwd()
OFF = os.path.join(BASE, "lua_inject", "offline_server")
dong = []


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


p("Bao cao t035 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
sys.path.insert(0, OFF)
os.chdir(OFF)
import server as SV
from doc_cfg import doc_cfg

DL = SV.DL
can_tim = {}
for ma, ten in DL.get("ten_vp", {}).items():
    t = str(ten)
    if "Ngọc Công" in t or "Ngọc Thủ" in t:
        can_tim[int(ma)] = t
p("Vat pham khop ten: %d" % len(can_tim))
for ma, ten in sorted(can_tim.items()):
    p("  %s %s" % (ma, ten))

p("")
p("===== cfg_item_item =====")
try:
    bang = doc_cfg("cfg_item_item")
    for ma, ten in sorted(can_tim.items()):
        r = bang.get(str(ma)) or bang.get(ma) or {}
        p("  %s %s subType=%s type=%s career=%s equipPos=%s" % (
            ma, ten, r.get("subType"), r.get("type"), r.get("career"),
            r.get("equipPos") or r.get("pos") or r.get("equipPosition")))
except Exception as e:
    p("loi: %r" % e)

p("")
p("===== cfg_Item_buy: hang ban =====")
try:
    bang = doc_cfg("cfg_Item_buy", theo_id=False)
    rows = bang if isinstance(bang, list) else list(bang.values())
    for b in rows:
        ma = str(b.get("reward") or "").split("#")[0]
        if ma.isdigit() and int(ma) in can_tim:
            p("  good=%s reward=%s cost=%s ten=%s" % (b.get("id"), b.get("reward"), b.get("cost"), can_tim[int(ma)]))
except Exception as e:
    p("loi: %r" % e)

# trang bi tay phai dang mac trong file luu: in mac cua M2210/SOUL
p("")
p("===== Do dang mac (mac) trong file luu =====")
import glob
for fp in sorted(glob.glob(os.path.join(OFF, "luu_*.json"))):
    try:
        d = json.load(open(fp, encoding="utf-8"))
        p("%s ten=%s nghe=%s:" % (os.path.basename(fp), d.get("ten"), d.get("nghe")))
        for e in d.get("mac") or []:
            ma = e.get("itemId")
            p("    %s %s" % (ma, DL["ten_vp"].get(str(ma), "?")))
    except Exception as e:
        p("%s loi %s" % (os.path.basename(fp), e))

txt = "\n".join(dong)
if len(txt) > 60000:
    txt = txt[:60000] + "\n...(cat bot)"


def ghi_file_repo(path_repo, noi_dung, message):
    import requests
    cfg = json.load(open(os.path.join(BASE, "config.json"), encoding="utf-8"))
    token = cfg.get("github_token", "")
    h = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json"}
    url = "https://api.github.com/repos/taoduykhanh/mini-agent-hop-thu/contents/" + path_repo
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
    ghi_file_repo("ket_qua/t035_ngoc.txt", txt, "t035: ma Ngoc Cong / Ngoc Thu")
    da_upload = "co"
except Exception as e:
    p("(loi upload: %s)" % e)
print("XONG t035: upload=%s" % da_upload, flush=True)
