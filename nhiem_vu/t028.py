# -*- coding: utf-8 -*-
"""t028: liet ke tai khoan offline (CHI ten + nhan vat, KHONG mat khau/hash).
Kiem tra mat khau co phai mac dinh 123456 khong (chi bao co/khong).
Bao cao ket_qua/t028_tai_khoan.txt. Dong cuoi la tom tat."""
import base64
import datetime
import hashlib
import json
import os

BASE = os.getcwd()
OFF = os.path.join(BASE, "lua_inject", "offline_server")
dong = []


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


p("Bao cao t028 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
fp = os.path.join(OFF, "tai_khoan.json")
if not os.path.exists(fp):
    p("Chua co tai_khoan.json")
else:
    tk = json.load(open(fp, encoding="utf-8")).get("tk", {})
    p("Tong %d tai khoan:" % len(tk))
    for ten, t in sorted(tk.items()):
        mac_dinh = "?"
        try:
            bam = hashlib.pbkdf2_hmac("sha256", b"123456",
                                      bytes.fromhex(t["muoi"]), 100000).hex()
            mac_dinh = "CO (123456)" if bam == t["mk"] else "khong (da doi)"
        except Exception as e:
            mac_dinh = "loi kiem: %s" % e
        p("- %s | nhan vat (roleId): %s | mat khau mac dinh: %s | tao: %s" % (
            ten, ", ".join(t.get("nv", [])) or "(chua co)", mac_dinh,
            datetime.datetime.fromtimestamp(t.get("tao", 0)).strftime("%Y-%m-%d")
            if t.get("tao") else "?"))

# ten nhan vat tu luu_tru neu co
for ten_file in ("luu_tru.json",):
    fp2 = os.path.join(OFF, ten_file)
    if os.path.exists(fp2):
        try:
            d = json.load(open(fp2, encoding="utf-8"))
            p("")
            p("%s: cac khoa cap 1: %s" % (ten_file, list(d.keys())[:20]))
            for khoa in ("ten", "name", "ten_doi", "roleId", "role_id", "level", "mapId"):
                if khoa in d:
                    p("  %s = %s" % (khoa, d[khoa]))
        except Exception as e:
            p("%s loi doc: %s" % (ten_file, e))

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
    ghi_file_repo("ket_qua/t028_tai_khoan.txt", txt,
                  "t028: danh sach tai khoan offline (chi ten)")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t028: upload=%s" % da_upload, flush=True)
