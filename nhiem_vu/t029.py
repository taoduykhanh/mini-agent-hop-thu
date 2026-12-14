# -*- coding: utf-8 -*-
"""t029: chan doan loi nhan hoan tra khac he khong deo duoc (tab3 vua bi).
- Grep 'hoan' trong offline_server/*.py + khanh_offline.lua, in doan code quanh cho khop.
- Log server gan day: dong nao nhac hoan tra / nhan do.
Bao cao ket_qua/t029_hoan_tra.txt. Dong cuoi la tom tat."""
import base64
import datetime
import glob
import json
import os
import re

BASE = os.getcwd()
LUA = os.path.join(BASE, "lua_inject")
OFF = os.path.join(LUA, "offline_server")
dong = []


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


p("Bao cao t029 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

MAU = re.compile(r"hoan.?tra|hoàn trả|HoanTra|HOAN_TRA", re.I)
for fp in sorted(glob.glob(os.path.join(OFF, "*.py")) +
                 [os.path.join(OFF, "khanh_offline.lua")]):
    try:
        lines = open(fp, encoding="utf-8", errors="ignore").read().splitlines()
    except Exception:
        continue
    khop = [i for i, l in enumerate(lines) if MAU.search(l)]
    if not khop:
        continue
    p("")
    p("===== %s (%d cho khop) =====" % (os.path.basename(fp), len(khop)))
    da_in = set()
    for i in khop[:12]:
        a, b = max(0, i - 4), min(len(lines), i + 5)
        if any(j in da_in for j in range(a, b)):
            continue
        for j in range(a, b):
            da_in.add(j)
            p("%5d %s" % (j + 1, lines[j][:190]))
        p("  ...")

p("")
p("===== Log server: dong nhac hoan tra / nhan (2000 dong cuoi) =====")
log_fp = os.path.join(OFF, "server_muse.log")
if os.path.exists(log_fp):
    lines = open(log_fp, encoding="utf-8", errors="ignore").read().splitlines()[-2000:]
    for l in lines:
        if MAU.search(l) or "hoan" in l.lower():
            p(l[:250])
    p("")
    p("--- 40 dong log cuoi ---")
    for l in lines[-40:]:
        p(l[:250])

txt = "\n".join(dong)
if len(txt) > 60000:
    txt = txt[:60000] + "\n...(cat bot)"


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
    ghi_file_repo("ket_qua/t029_hoan_tra.txt", txt,
                  "t029: chan doan loi nhan hoan tra khac he")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t029: upload=%s" % da_upload, flush=True)
