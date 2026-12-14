# -*- coding: utf-8 -*-
"""t030: tim dung mon Hoan Tra tab3 nhan khac he.
- Log server: moi dong 'Nhan qua' hom nay.
- cfg: moc hoan_tra -> giftId -> reward box -> cac dong hop (itemId, ten, nghe_vp, condition, layer, weight).
- Nghe nhan vat trong cac file luu.
Bao cao ket_qua/t030_hoan_tra.txt. Dong cuoi la tom tat."""
import base64
import datetime
import glob
import json
import os
import sys

BASE = os.getcwd()
LUA = os.path.join(BASE, "lua_inject")
OFF = os.path.join(LUA, "offline_server")
dong = []


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


p("Bao cao t030 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

log_fp = os.path.join(OFF, "server_muse.log")
if os.path.exists(log_fp):
    p("")
    p("===== Log 'Nhan qua' / 'Mua goi' / 'Mo ruong' =====")
    for l in open(log_fp, encoding="utf-8", errors="ignore"):
        if any(k in l for k in ("Nhan qua", "Mua goi", "Mo ruong", "mo ruong", "ReqLogin")):
            p(l.rstrip()[:300])

sys.path.insert(0, OFF)
os.chdir(OFF)
import server as SV

DL = SV.DL
p("")
p("===== Moc Hoan Tra (cfg_recharge_directrepay) =====")
for r in DL.get("hoan_tra", []):
    gid = str(r.get("giftId"))
    q = DL["qua"].get(gid) or {}
    p("moc id=%s order=%s rechargePoint=%s giftId=%s rewardBox=%s" % (
        r.get("id"), r.get("order"), r.get("rechargePoint"), gid, q.get("reward")))

# hop qua cua cac moc hoan tra: chi in hop co trang bi theo nghe
p("")
p("===== Hop qua Hoan Tra: dong co nghe_vp (trang bi theo nghe) =====")
hop_da_in = set()
for r in DL.get("hoan_tra", []):
    q = DL["qua"].get(str(r.get("giftId"))) or {}
    bid = q.get("reward")
    if not bid or bid in hop_da_in:
        continue
    dong_hop = DL.get("hop_qua", {}).get(int(bid), [])
    co_nghe = [x for x in dong_hop if DL.get("nghe_vp", {}).get(int(x["itemId"]))]
    if not co_nghe:
        continue
    hop_da_in.add(bid)
    p("")
    p("--- hop %s (gift %s): %d dong, %d dong theo nghe ---" % (bid, r.get("giftId"), len(dong_hop), len(co_nghe)))
    for x in dong_hop:
        ma = int(x["itemId"])
        p("  layer=%s item=%s %s nghe=%s condition=%s weight=%s count=%s" % (
            x.get("layer"), ma, DL["ten_vp"].get(str(ma), "?"),
            sorted(DL.get("nghe_vp", {}).get(ma) or []), x.get("condition"),
            x.get("weight"), x.get("count")))

p("")
p("===== Nghe nhan vat trong file luu =====")
for fp in sorted(glob.glob(os.path.join(OFF, "luu*.json"))):
    try:
        d = json.load(open(fp, encoding="utf-8"))
        p("%s: nghe=%s level=%s ten=%s" % (os.path.basename(fp), d.get("nghe"),
                                           d.get("level"), d.get("ten") or d.get("ten_doi")))
        # do trong tui gan day: itemId + ten (30 mon cuoi)
        items = (d.get("tui") or {}).get("items") or []
        for it in items[-30:]:
            ma = it.get("itemId")
            p("    tui: %s %s nghe=%s" % (ma, DL["ten_vp"].get(str(ma), "?"),
                                           sorted(DL.get("nghe_vp", {}).get(int(ma)) or []) if ma else []))
    except Exception as e:
        p("%s loi: %s" % (os.path.basename(fp), e))

txt = "\n".join(dong)
if len(txt) > 80000:
    txt = txt[:80000] + "\n...(cat bot)"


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
    ghi_file_repo("ket_qua/t030_hoan_tra.txt", txt,
                  "t030: mon hoan tra khac he + cfg hop qua")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t030: upload=%s" % da_upload, flush=True)
