# -*- coding: utf-8 -*-
"""t019: tim API dinh vi nguoi choi trong ma game dich nguoc (src_lua).
Cau hoi: SceneController.ReqFindOtherPoint(findType, findId) - giao dien
'tim nguoi choi' cua game gui findType nao, findId la gi (rid? ten?)?
Chi DOC va bao cao, tu tai bao cao len ket_qua/t019_tim_nguoi.txt.
Dong cuoi la tom tat."""
import base64
import datetime
import json
import os
import re

BASE = os.getcwd()
SRC = os.path.join(BASE, "lua_inject", "src_lua")
dong = []
GIOI_HAN = 90000  # tong ky tu bao cao toi da


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


TU_KHOA = [
    "ReqFindOtherPoint",
    "ResFindOtherPoint",
    "findType",
    "IsCDMapFind",
    "ECdKey",
    "FindOtherPoint",
]


def quet():
    ket_qua = {k: [] for k in TU_KHOA}
    so_file = 0
    for goc, thu_mucs, files in os.walk(SRC):
        for ten in files:
            if not ten.endswith(".lua"):
                continue
            fp = os.path.join(goc, ten)
            so_file += 1
            try:
                with open(fp, encoding="utf-8", errors="ignore") as f:
                    lines = f.read().splitlines()
            except Exception:
                continue
            for i, l in enumerate(lines):
                for k in TU_KHOA:
                    if k in l:
                        rel = os.path.relpath(fp, SRC)
                        ket_qua[k].append((rel, i + 1, lines))
                        break
    return so_file, ket_qua


p("Bao cao t019 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
p("src_lua: %s (ton tai: %s)" % (SRC, os.path.isdir(SRC)))

tong_khop = 0
if os.path.isdir(SRC):
    so_file, ket_qua = quet()
    p("Da quet %d file .lua" % so_file)
    # Uu tien: ReqFindOtherPoint + ResFindOtherPoint (ngu canh day du),
    # roi findType / IsCDMapFind / ECdKey (ngu canh ngan hon)
    ke_hoach = [("ReqFindOtherPoint", 8, 40), ("ResFindOtherPoint", 8, 25),
                ("findType", 5, 30), ("IsCDMapFind", 4, 15), ("ECdKey", 3, 20)]
    da_in = set()
    for khoa, ngu_canh, toi_da in ke_hoach:
        ds = ket_qua.get(khoa, [])
        tong_khop += len(ds)
        p("")
        p("===== %s: %d dong khop (in toi da %d) =====" % (khoa, len(ds), toi_da))
        for rel, so_dong, lines in ds[:toi_da]:
            khoa_in = (rel, so_dong)
            if khoa_in in da_in:
                continue
            da_in.add(khoa_in)
            if sum(len(x) for x in dong) > GIOI_HAN:
                p("...(cat bot vi bao cao qua dai)")
                break
            p("")
            p("--- %s:%d" % (rel, so_dong))
            a = max(0, so_dong - 1 - ngu_canh)
            b = min(len(lines), so_dong + ngu_canh)
            for j in range(a, b):
                danh_dau = ">>" if j == so_dong - 1 else "  "
                p("%s %4d| %s" % (danh_dau, j + 1, lines[j][:220]))
else:
    p("KHONG thay src_lua - can chi lai duong dan")

txt = "\n".join(dong)


def ghi_file_repo(path_repo, noi_dung, message):
    import requests
    cfg = {}
    p_cfg = os.path.join(BASE, "config.json")
    if os.path.exists(p_cfg):
        cfg = json.load(open(p_cfg, encoding="utf-8"))
    token = cfg.get("github_token", "")
    if not token or token.startswith("DÁN"):
        raise RuntimeError("khong co github_token trong config.json cua agent")
    h = {"Authorization": "Bearer " + token,
         "Accept": "application/vnd.github+json"}
    url = ("https://api.github.com/repos/taoduykhanh/mini-agent-hop-thu"
           "/contents/" + path_repo)
    r = requests.get(url + "?ref=main", headers=h, timeout=20)
    payload = {"message": message, "branch": "main",
               "content": base64.b64encode(noi_dung.encode("utf-8")).decode()}
    if r.status_code == 200:
        payload["sha"] = r.json()["sha"]
    r2 = requests.put(url, headers=h, json=payload, timeout=30)
    if r2.status_code not in (200, 201):
        raise RuntimeError("ghi repo loi %s: %s" % (r2.status_code, r2.text[:200]))


da_upload = "khong"
try:
    ghi_file_repo("ket_qua/t019_tim_nguoi.txt", txt,
                  "t019: bao cao API dinh vi nguoi choi (FindOtherPoint)")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t019: tong %d dong khop tu khoa dinh vi, upload bao cao=%s"
      % (tong_khop, da_upload), flush=True)
