# -*- coding: utf-8 -*-
"""t018: dong bo bot MU tu PC len GitHub (nhanh offline-server).
Pham vi da duoc user duyet:
- Commit CHI cac file da duoc git theo doi va dang sua (git add -u).
- KHONG them file moi chua theo doi (liet ke trong bao cao de user quyet).
- KHONG bao gio commit config.json (kiem tra gitignore truoc).
- Push nhanh offline-server len origin; KHONG force-push; neu nhanh tren
  GitHub da di truoc/di lech thi dung lai bao cao.
Dong cuoi la tom tat."""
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


def git(*args, timeout=120):
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"  # khong treo cho nhap mat khau
    r = subprocess.run(["git"] + list(args), cwd=BASE, capture_output=True,
                       text=True, timeout=timeout, env=env)
    out = ((r.stdout or "") + (r.stderr or "")).strip()
    out = re.sub(r"(https?://)[^/@\s]+@", r"\1***@", out)  # che token neu lo
    return r.returncode, out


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


p("Bao cao t018 dong bo GitHub luc %s"
  % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
p("Thu muc: %s" % BASE)

ket_luan = "chua ro"
try:
    rc, nhanh = git("branch", "--show-current")
    p("Nhanh hien tai: %s" % nhanh)
    if nhanh != "offline-server":
        raise RuntimeError("DUNG: nhanh hien tai la '%s', khong phai "
                           "offline-server nhu du kien" % nhanh)

    # An toan: config.json phai duoc gitignore, khong duoc nam trong danh sach commit
    rc, _ = git("check-ignore", "config.json")
    p("config.json duoc gitignore: %s" % (rc == 0))
    rc2, theo_doi_cfg = git("ls-files", "config.json")
    if theo_doi_cfg.strip():
        raise RuntimeError("DUNG: config.json dang bi git theo doi, "
                           "khong commit de tranh lo token")

    rc, st = git("status", "--porcelain")
    p("")
    p("Trang thai truoc khi dong bo:")
    for l in st.splitlines():
        p("  " + l)
    chua_theo_doi = [l[3:] for l in st.splitlines() if l.startswith("??")]

    # Lay trang thai remote truoc, kiem tra lech nhanh
    rc, out = git("fetch", "origin", timeout=180)
    p("")
    p("git fetch origin (rc=%d): %s" % (rc, out or "(khong co output)"))
    if rc != 0:
        raise RuntimeError("DUNG: fetch that bai (mang hoac xac thuc), "
                           "chua commit/push gi ca")
    rc, dem = git("rev-list", "--left-right", "--count",
                  "offline-server...origin/offline-server")
    p("So commit lech (local...remote): %s" % dem)
    trai, phai = [int(x) for x in dem.split()]
    if phai > 0:
        raise RuntimeError("DUNG: nhanh tren GitHub co %d commit ma may nay "
                           "chua co (lech nhanh), can xu ly tay, khong force" % phai)

    # Commit cac file da theo doi dang sua
    rc, out = git("add", "-u")
    rc, staged = git("diff", "--cached", "--name-only")
    p("")
    p("File se commit (chi file da theo doi):")
    for l in staged.splitlines():
        p("  " + l)
    if staged.strip():
        msg = ("Dong bo tu PC 2026-12-14: cap nhat bot_driver, khanh_logic, "
               "khanh_nao, ui (sua 11/12) + trang thai runner\n\n"
               "Commit boi mini-agent theo yeu cau cua user qua Muse.")
        rc, out = git("commit", "-m", msg)
        p("git commit (rc=%d): %s" % (rc, out.splitlines()[0] if out else ""))
        if rc != 0:
            raise RuntimeError("DUNG: commit that bai: %s" % out[:300])
    else:
        p("(khong co file da theo doi nao dang sua, bo qua commit)")

    # Push
    rc, out = git("push", "origin", "offline-server", timeout=300)
    p("")
    p("git push origin offline-server (rc=%d):" % rc)
    for l in out.splitlines():
        p("  " + l)
    if rc != 0:
        raise RuntimeError("Push that bai (co the do xac thuc GitHub tren PC): "
                           "%s" % out[:300])

    rc, log = git("log", "-5", "--date=format:%Y-%m-%d %H:%M",
                  "--format=%ad %h %s")
    p("")
    p("5 commit gan nhat sau dong bo:")
    for l in log.splitlines():
        p("  " + l)
    rc, st2 = git("status", "--porcelain")
    p("")
    p("Con lai chua commit sau dong bo (file moi chua theo doi, "
      "KHONG tu them):")
    for l in st2.splitlines():
        p("  " + l)
    ket_luan = ("da push nhanh offline-server len GitHub; "
                "%d file moi chua theo doi de lai cho user quyet"
                % len(chua_theo_doi))
except Exception as e:
    ket_luan = "LOI/DUNG: %s" % e
    p("")
    p(ket_luan)

txt = "\n".join(dong)
da_upload = "khong"
try:
    ghi_file_repo("ket_qua/t018_dong_bo_github.txt", txt,
                  "t018: bao cao dong bo bot MU len GitHub")
    da_upload = "co"
except Exception as e:
    p("(loi upload bao cao: %s)" % e)

print("XONG t018: %s | upload bao cao=%s" % (ket_luan, da_upload), flush=True)
