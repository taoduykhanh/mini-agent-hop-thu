# -*- coding: utf-8 -*-
"""t032: nhan vat tab3 dang choi la ai, nghe server ghi nhan bao nhieu.
- kich_ban.json: role_id + career goc (NGHE).
- Log server: dong chon nhan vat / vao game / nghe.
- File luu sua hom nay: ten, nghe, level, mtime.
Bao cao ket_qua/t032_nghe.txt. Dong cuoi la tom tat."""
import base64
import datetime
import glob
import json
import os

BASE = os.getcwd()
OFF = os.path.join(BASE, "lua_inject", "offline_server")
dong = []


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


p("Bao cao t032 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

kb_fp = os.path.join(OFF, "kich_ban.json")
if os.path.exists(kb_fp):
    kb = json.load(open(kb_fp, encoding="utf-8"))
    p("kich_ban: nguon=%s role_id=%s" % (kb.get("nguon"), kb.get("role_id")))
    # tim career trong kich ban
    def tim_career(o, duong=""):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "career":
                    p("  career tai %s = %s" % (duong, v))
                elif isinstance(v, (dict, list)):
                    tim_career(v, duong + "/" + str(k))
        elif isinstance(o, list):
            for i, v in enumerate(o[:5]):
                tim_career(v, duong + "[%d]" % i)
    tim_career(kb)

p("")
p("===== File luu (mtime hom nay truoc) =====")
for fp in sorted(glob.glob(os.path.join(OFF, "luu*.json")),
                 key=lambda f: -os.path.getmtime(f)):
    try:
        d = json.load(open(fp, encoding="utf-8"))
        p("%s sua %s: ten=%s nghe=%s level=%s map=%s" % (
            os.path.basename(fp),
            datetime.datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%m-%d %H:%M"),
            d.get("ten") or d.get("ten_doi"), d.get("nghe"), d.get("level"), d.get("mapId")))
    except Exception as e:
        p("%s loi: %s" % (os.path.basename(fp), e))

p("")
p("===== Log server: chon nhan vat / nghe / vao map =====")
log_fp = os.path.join(OFF, "server_muse.log")
if os.path.exists(log_fp):
    for l in open(log_fp, encoding="utf-8", errors="ignore"):
        if any(k in l for k in ("chon nhan vat", "Chon nhan vat", "nghe", "ReqLogin",
                                "vao game", "nhan vat", "career")):
            p(l.rstrip()[:300])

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
    ghi_file_repo("ket_qua/t032_nghe.txt", txt,
                  "t032: nhan vat tab3 + nghe server ghi nhan")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t032: upload=%s" % da_upload, flush=True)
