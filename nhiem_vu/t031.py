# -*- coding: utf-8 -*-
"""t031: soi cfg Hoan Tra dung cach (nap bang nhu main()).
- Goi cac ham nap_* cua server.py roi dump: moc hoan_tra, gift, hop qua, nghe_vp tung dong.
- Ruong chon 52100030 + lua chon 521003110: ten, nghe, condition.
- Qua 1700001..1700006 + 300001..300003: hop + dong.
Bao cao ket_qua/t031_hoan_tra.txt. Dong cuoi la tom tat."""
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


p("Bao cao t031 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
sys.path.insert(0, OFF)
os.chdir(OFF)
import server as SV

# nap bang nhu main() (chi cac ham lien quan qua/hop/nghe)
for ten in ("nap_hop_qua", "nap_qua_nap"):
    try:
        getattr(SV, ten)()
        p("Da goi %s()" % ten)
    except Exception as e:
        p("%s loi: %r" % (ten, e))
DL = SV.DL
p("hoan_tra: %d moc | qua: %d | hop_qua: %d hop | nghe_vp: %d mon" % (
    len(DL.get("hoan_tra", [])), len(DL.get("qua", {})),
    len(DL.get("hop_qua", {})), len(DL.get("nghe_vp", {}))))


def in_hop(bid, nhan=""):
    dong_hop = DL.get("hop_qua", {}).get(int(bid), [])
    p("--- hop %s %s: %d dong ---" % (bid, nhan, len(dong_hop)))
    for x in dong_hop:
        ma = int(x["itemId"])
        p("  layer=%s item=%s %s nghe=%s condition=%s weight=%s count=%s" % (
            x.get("layer"), ma, DL["ten_vp"].get(str(ma), "?"),
            sorted(DL.get("nghe_vp", {}).get(ma) or []), x.get("condition"),
            x.get("weight"), x.get("count")))


p("")
p("===== Moc Hoan Tra =====")
for r in DL.get("hoan_tra", []):
    gid = str(r.get("giftId"))
    q = DL["qua"].get(gid) or {}
    p("moc id=%s order=%s rechargePoint=%s giftId=%s rewardBox=%s" % (
        r.get("id"), r.get("order"), r.get("rechargePoint"), gid, q.get("reward")))

p("")
p("===== Hop qua cua cac moc Hoan Tra co trang bi theo nghe =====")
da_in = set()
for r in DL.get("hoan_tra", []):
    q = DL["qua"].get(str(r.get("giftId"))) or {}
    bid = q.get("reward")
    if not bid or bid in da_in:
        continue
    dong_hop = DL.get("hop_qua", {}).get(int(bid), [])
    if any(DL.get("nghe_vp", {}).get(int(x["itemId"])) for x in dong_hop):
        da_in.add(bid)
        in_hop(bid, "(gift %s)" % r.get("giftId"))

p("")
p("===== Qua tab3 da nhan: 1700001-1700006, 300001-300003 =====")
for gid in ("1700001", "1700002", "1700003", "1700004", "1700005", "1700006",
            "300001", "300002", "300003"):
    q = DL["qua"].get(gid) or {}
    p("gift %s rewardBox=%s countKey=%s buyCondition=%s" % (
        gid, q.get("reward"), q.get("countKey"), q.get("buyCondition")))
    if q.get("reward"):
        in_hop(q["reward"], "(gift %s)" % gid)

p("")
p("===== Ruong chon 52100030 / 52100013 + lua chon 521003110 / 521001310 =====")
for ma in (52100030, 52100013, 521003110, 521001310):
    p("item %s %s nghe=%s" % (ma, DL["ten_vp"].get(str(ma), "?"),
                               sorted(DL.get("nghe_vp", {}).get(ma) or [])))
    if ma in DL.get("hop_qua", {}):
        in_hop(ma, "(ruong chon)")

txt = "\n".join(dong)
if len(txt) > 90000:
    txt = txt[:90000] + "\n...(cat bot)"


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
    ghi_file_repo("ket_qua/t031_hoan_tra.txt", txt,
                  "t031: cfg hoan tra + hop qua theo nghe")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t031: upload=%s" % da_upload, flush=True)
