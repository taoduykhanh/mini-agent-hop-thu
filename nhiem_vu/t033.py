# -*- coding: utf-8 -*-
"""t033: tra ma vat pham + hang shop cua 'Than Ho Menh' va cac mon o ho than (Guards).
- ten_vp trong offline_server: ten chua 'Ho Menh' / 'Thien Than' / 'Ac Quy'.
- cfg_Item_buy: hang ban cac mon do (good id, cost).
- cfg_item_item: subType cua cac mon.
Bao cao ket_qua/t033_than_ho_menh.txt. Dong cuoi la tom tat."""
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


p("Bao cao t033 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
sys.path.insert(0, OFF)
os.chdir(OFF)
import server as SV
from doc_cfg import doc_cfg

DL = SV.DL
can_tim = {}
for ma, ten in DL.get("ten_vp", {}).items():
    t = str(ten)
    if any(k in t for k in ("Hộ Mệnh", "Thiên Thần", "Ác Quỷ", "Hộ Thân")):
        can_tim[int(ma)] = t
p("Vat pham khop ten: %d" % len(can_tim))
for ma, ten in sorted(can_tim.items()):
    p("  %s %s" % (ma, ten))

p("")
p("===== cfg_item_item: subType / career =====")
try:
    bang = doc_cfg("cfg_item_item")
    for ma, ten in sorted(can_tim.items()):
        r = bang.get(str(ma)) or bang.get(ma) or {}
        p("  %s %s subType=%s type=%s career=%s" % (
            ma, ten, r.get("subType"), r.get("type"), r.get("career")))
except Exception as e:
    p("loi doc cfg_item_item: %r" % e)

p("")
p("===== cfg_Item_buy: hang ban =====")
try:
    bang = doc_cfg("cfg_Item_buy", theo_id=False)
    rows = bang if isinstance(bang, list) else list(bang.values())
    for b in rows:
        reward = str(b.get("reward") or "")
        ma = reward.split("#")[0]
        if ma.isdigit() and int(ma) in can_tim:
            p("  good=%s reward=%s cost=%s ten=%s" % (
                b.get("id"), reward, b.get("cost"), can_tim[int(ma)]))
except Exception as e:
    p("loi doc cfg_Item_buy: %r" % e)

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
    ghi_file_repo("ket_qua/t033_than_ho_menh.txt", txt,
                  "t033: ma vat pham + hang shop Than Ho Menh")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t033: upload=%s" % da_upload, flush=True)
