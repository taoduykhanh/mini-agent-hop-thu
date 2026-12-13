# -*- coding: utf-8 -*-
"""t017: kiem tra noi phat trien bot MU tren PC + tinh trang repo mu-vng-bot.
Chi DOC va bao cao, khong sua/xoa file nao. Tu tai bao cao day du len
ket_qua/t017_kiem_tra_repo.txt; dong cuoi la tom tat."""
import base64
import datetime
import json
import os
import re
import subprocess

BASE = os.getcwd()
dong = []


def p(s=""):
    dong.append(str(s))
    print(s, flush=True)


def chay(cmd, cwd=None):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           timeout=30, shell=isinstance(cmd, str))
        return (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        return "(loi chay lenh: %s)" % e


def che_token(s):
    # che phan user:token@ trong URL remote neu co
    return re.sub(r"(https?://)[^/@\s]+@", r"\1***@", s)


def kiem_tra_git(thu_muc, nhan):
    p("")
    p("== %s: %s" % (nhan, thu_muc))
    if not os.path.isdir(thu_muc):
        p("   (thu muc khong ton tai)")
        return
    if not os.path.isdir(os.path.join(thu_muc, ".git")):
        p("   Khong co .git -> khong phai ban clone git")
        return
    p("   Co .git -> la ban clone git")
    p("   Remote:")
    for l in che_token(chay(["git", "remote", "-v"], cwd=thu_muc)).strip().splitlines():
        p("     " + l)
    p("   Nhanh hien tai: " + chay(["git", "branch", "--show-current"], cwd=thu_muc).strip())
    p("   5 commit gan nhat:")
    log = chay(["git", "log", "-5", "--date=format:%Y-%m-%d %H:%M",
                "--format=%ad %h %s"], cwd=thu_muc).strip()
    for l in log.splitlines():
        p("     " + l)
    st = chay(["git", "status", "--porcelain"], cwd=thu_muc).strip().splitlines()
    st = [l for l in st if l.strip()]
    p("   File chua commit: %d" % len(st))
    for l in st[:15]:
        p("     " + l)


p("Bao cao t017 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
p("Thu muc agent (cwd): %s" % BASE)

kiem_tra_git(BASE, "Thu muc agent")
kiem_tra_git(os.path.join(BASE, "lua_inject"), "lua_inject trong thu muc agent")
kiem_tra_git(os.path.dirname(BASE), "Thu muc cha cua agent")
kiem_tra_git(r"E:\GitHub\mini-agent-hop-thu", "Ban clone hop-thu o E:")
kiem_tra_git(r"E:\GitHub\mu-vng-bot", "Thu muc E:\\GitHub\\mu-vng-bot")

p("")
p("== Cac thu muc o E:\\GitHub:")
try:
    for ten in sorted(os.listdir(r"E:\GitHub")):
        p("   " + ten)
except Exception as e:
    p("   (khong doc duoc: %s)" % e)

p("")
p("== Thu muc ten chua 'mu' hoac 'bot' o Downloads/Desktop/Documents:")
for goc in [r"C:\Users\khanhpc\Downloads", r"C:\Users\khanhpc\Desktop",
            r"C:\Users\khanhpc\Documents"]:
    try:
        for ten in sorted(os.listdir(goc)):
            if ("mu" in ten.lower() or "bot" in ten.lower()) and \
               os.path.isdir(os.path.join(goc, ten)):
                p("   %s\\%s" % (goc, ten))
    except Exception as e:
        p("   %s: (khong doc duoc: %s)" % (goc, e))

p("")
p("== 25 file sua gan nhat trong lua_inject (chi tang tren cung):")
lua_dir = os.path.join(BASE, "lua_inject")
try:
    ds = []
    for ten in os.listdir(lua_dir):
        fp = os.path.join(lua_dir, ten)
        if os.path.isfile(fp):
            st = os.stat(fp)
            ds.append((st.st_mtime, ten, st.st_size))
    ds.sort(reverse=True)
    p("   Tong so file tang tren cung: %d" % len(ds))
    for mt, ten, size in ds[:25]:
        p("   %s  %9d byte  %s" % (
            datetime.datetime.fromtimestamp(mt).strftime("%Y-%m-%d %H:%M"),
            size, ten))
except Exception as e:
    p("   (khong doc duoc lua_inject: %s)" % e)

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
    ghi_file_repo("ket_qua/t017_kiem_tra_repo.txt", txt,
                  "t017: bao cao kiem tra noi phat trien bot + repo mu-vng-bot")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

co_git_agent = os.path.isdir(os.path.join(BASE, ".git"))
co_git_lua = os.path.isdir(os.path.join(BASE, "lua_inject", ".git"))
co_mu_e = os.path.isdir(r"E:\GitHub\mu-vng-bot")
print("XONG t017: git o thu muc agent=%s, git o lua_inject=%s, "
      "E:\\GitHub\\mu-vng-bot ton tai=%s, upload bao cao=%s"
      % (co_git_agent, co_git_lua, co_mu_e, da_upload), flush=True)
