# -*- coding: utf-8 -*-
"""t037: fix San Boss Do level_max (boss lv270 lot qua 250). Backup, va bot_driver.py + khanh_nao.lua,
kiem tra, commit + push offline-server. Bao cao ket_qua/t037_bao_cao.txt."""
import base64, datetime, json, os, shutil, subprocess, sys

BASE = os.getcwd()
LI = os.path.join(BASE, "lua_inject")
VA_BOSS = "IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIiIiRml4IFNhbiBCb3NzIERvOiBsZXZlbF9tYXg9MjUwIHZhbiBuaGFuIGJvc3MgbHYyNzAgKEhvbiBOaWdodG1hcmUpLgpOZ3V5ZW4gbmhhbjogdGhvYV9sdiBPUiB0aG9hX21hcCAtIGJvc3MgbHYyNzAgbyBtYXAgeWV1IGNhdSA8PTI1MCB0aGkgdGhvYV9tYXAgZHVuZyAtPiBsb3QuClN1YSBjYSBib3RfZHJpdmVyLnB5ICsga2hhbmhfbmFvLmx1YTogYmlldCBsZXZlbCBib3NzIHRoaSBjaGkgeGV0IGxldmVsIGJvc3M7CmxldmVsIG1hcCBjaGkgZHVuZyBraGkga2hvbmcgYmlldCBsZXZlbCBib3NzIChsdj0wKS4gR2l1IENSTEYuIiIiCmltcG9ydCBzeXMKCmZvciBmcCBpbiBzeXMuYXJndlsxOl06CiAgICBzID0gb3BlbihmcCwgZW5jb2Rpbmc9InV0Zi04IiwgbmV3bGluZT0iIikucmVhZCgpCiAgICBOTCA9ICJcclxuIiBpZiAiXHJcbiIgaW4gcyBlbHNlICJcbiIKICAgIGlmIGZwLmVuZHN3aXRoKCJib3RfZHJpdmVyLnB5Iik6CiAgICAgICAgY3UgPSAiIiIgICAgICAgIHRob2FfbHYgPSAobHYgPj0gc2JkLmdldCgibGV2ZWwiLCAyMDApIGFuZCBsdiA8PSBzYmQuZ2V0KCJsZXZlbF9tYXgiLCA5OTk5OSkpCiAgICAgICAgdGhvYV9tYXAgPSBib29sKG1hcF9yZXEgYW5kIG1hcF9yZXEgPj0gc2JkLmdldCgibGV2ZWwiLCAyMDApIGFuZCBtYXBfcmVxIDw9IHNiZC5nZXQoImxldmVsX21heCIsIDk5OTk5KSkiIiIKICAgICAgICBtb2kgPSAiIiIgICAgICAgIHRob2FfbHYgPSAobHYgPj0gc2JkLmdldCgibGV2ZWwiLCAyMDApIGFuZCBsdiA8PSBzYmQuZ2V0KCJsZXZlbF9tYXgiLCA5OTk5OSkpCiAgICAgICAgdGhvYV9tYXAgPSBib29sKG1hcF9yZXEgYW5kIG1hcF9yZXEgPj0gc2JkLmdldCgibGV2ZWwiLCAyMDApIGFuZCBtYXBfcmVxIDw9IHNiZC5nZXQoImxldmVsX21heCIsIDk5OTk5KSkKICAgICAgICAjIDE1LzEyIGZpeDogYmlldCBsZXZlbCBib3NzIHRoaSBDSEkgeGV0IGxldmVsIGJvc3MgKHRydW9jOiB0aG9hX2x2IE9SIHRob2FfbWFwIC0+IGJvc3MgbHYyNzAgbyBtYXAKICAgICAgICAjIHlldSBjYXUgPD0yNTAgdmFuIGxvdCBxdWEgbGV2ZWxfbWF4PTI1MCkuIExldmVsIG1hcCBjaGkgbGEgZHUgcGhvbmcga2hpIGtob25nIGJpZXQgbGV2ZWwgYm9zcy4KICAgICAgICBpZiBsdiA+IDA6CiAgICAgICAgICAgIHRob2FfbWFwID0gRmFsc2UiIiIKICAgIGVsc2U6CiAgICAgICAgY3UgPSAiIiIgICAgICAgIGxvY2FsIHRob2FfbHYgPSAobHYgPj0gbHZfbWluIGFuZCBsdiA8PSBsdl9tYXgpCiAgICAgICAgbG9jYWwgdGhvYV9tYXAgPSAoY2FuID4gMCBhbmQgY2FuID49IGx2X21pbiBhbmQgY2FuIDw9IGx2X21heCkiIiIKICAgICAgICBtb2kgPSAiIiIgICAgICAgIGxvY2FsIHRob2FfbHYgPSAobHYgPj0gbHZfbWluIGFuZCBsdiA8PSBsdl9tYXgpCiAgICAgICAgbG9jYWwgdGhvYV9tYXAgPSAoY2FuID4gMCBhbmQgY2FuID49IGx2X21pbiBhbmQgY2FuIDw9IGx2X21heCkKICAgICAgICAtLSAxNS8xMiBmaXg6IGJpZXQgbGV2ZWwgYm9zcyB0aGkgQ0hJIHhldCBsZXZlbCBib3NzIChib3NzIGx2MjcwIG8gbWFwIDw9MjUwIGxvdCBxdWEgbGV2ZWxfbWF4PTI1MCkKICAgICAgICBpZiBsdiA+IDAgdGhlbiB0aG9hX21hcCA9IGZhbHNlIGVuZCIiIgogICAgY3VfbmwsIG1vaV9ubCA9IGN1LnJlcGxhY2UoIlxuIiwgTkwpLCBtb2kucmVwbGFjZSgiXG4iLCBOTCkKICAgIGlmIG1vaV9ubCBpbiBzOgogICAgICAgIHByaW50KCJEQSBWQSBST0k6IiwgZnApCiAgICAgICAgY29udGludWUKICAgIGFzc2VydCBzLmNvdW50KGN1X25sKSA9PSAxLCAia2hvbmcgdGhheSBhbmNob3IgdHJvbmcgJXMgKGNvdW50PSVkKSIgJSAoZnAsIHMuY291bnQoY3VfbmwpKQogICAgcyA9IHMucmVwbGFjZShjdV9ubCwgbW9pX25sKQogICAgb3BlbihmcCwgInciLCBlbmNvZGluZz0idXRmLTgiLCBuZXdsaW5lPSIiKS53cml0ZShzKQogICAgcHJpbnQoIlZBIEJPU1MgT0s6IiwgZnApCg=="
dong = []
def p(s=""):
    dong.append(str(s)); print(s, flush=True)
def chay(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd or BASE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    p("$ %s" % " ".join(cmd))
    if r.stdout.strip(): p(r.stdout.strip()[-2000:])
    if r.stderr.strip(): p("STDERR: " + r.stderr.strip()[-1000:])
    return r

p("Bao cao t037 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
FILES = ["bot_driver.py", "khanh_nao.lua"]
for f in FILES:
    fp = os.path.join(LI, f)
    if not os.path.exists(fp):
        p("THIEU FILE: " + fp); print("XONG t037: thieu file", flush=True); sys.exit(0)
driver = open(os.path.join(LI, "bot_driver.py"), encoding="utf-8", newline="").read()
nao = open(os.path.join(LI, "khanh_nao.lua"), encoding="utf-8", newline="").read()
if "15/12 fix: biet level boss" in driver and "15/12 fix: biet level boss" in nao:
    p("Da va roi truoc do, khong lam lai.")
    print("XONG t037: da va roi", flush=True); sys.exit(0)

bk = os.path.join(BASE, "boss_backup_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
os.makedirs(bk, exist_ok=True)
for f in FILES:
    shutil.copy2(os.path.join(LI, f), os.path.join(bk, f))
p("Backup: " + bk)

tmp = os.path.join(BASE, "_t037_tmp"); os.makedirs(tmp, exist_ok=True)
open(os.path.join(tmp, "va_boss.py"), "wb").write(base64.b64decode(VA_BOSS))
r = chay([sys.executable, os.path.join(tmp, "va_boss.py"),
          os.path.join(LI, "bot_driver.py"), os.path.join(LI, "khanh_nao.lua")])
if r.returncode != 0:
    for f in FILES: shutil.copy2(os.path.join(bk, f), os.path.join(LI, f))
    p("VA LOI -> da khoi phuc backup, khong commit.")
    print("XONG t037: va loi, da khoi phuc", flush=True); sys.exit(0)

r1 = chay([sys.executable, "-m", "py_compile", os.path.join(LI, "bot_driver.py")])
r2 = chay([sys.executable, os.path.join(LI, "kiem_lua.py"), os.path.join(LI, "khanh_nao.lua")])
if r1.returncode != 0 or r2.returncode != 0:
    for f in FILES: shutil.copy2(os.path.join(bk, f), os.path.join(LI, f))
    p("KIEM TRA LOI -> da khoi phuc backup, khong commit.")
    print("XONG t037: kiem tra loi, da khoi phuc", flush=True); sys.exit(0)
p("Kiem tra OK het.")

chay(["git", "status", "--porcelain"])
chay(["git", "diff", "--stat"])
chay(["git", "add", "lua_inject/bot_driver.py", "lua_inject/khanh_nao.lua"])
r = chay(["git", "commit", "-m", "Fix San Boss Do: level_max xet level boss, khong lot qua level map (15/12)"])
if r.returncode != 0:
    p("Commit loi (co the khong co thay doi).")
    print("XONG t037: commit loi", flush=True); sys.exit(0)
r = chay(["git", "push", "origin", "offline-server"])
head = chay(["git", "rev-parse", "--short", "HEAD"]).stdout.strip()
p("HEAD sau push: " + head + " (push rc=%d)" % r.returncode)

txt = "\n".join(dong)
def ghi_file_repo(path_repo, noi_dung, message):
    import requests
    cfg = json.load(open(os.path.join(BASE, "config.json"), encoding="utf-8"))
    h = {"Authorization": "Bearer " + cfg.get("github_token", ""), "Accept": "application/vnd.github+json"}
    url = "https://api.github.com/repos/taoduykhanh/mini-agent-hop-thu/contents/" + path_repo
    r = requests.get(url + "?ref=main", headers=h, timeout=20)
    payload = {"message": message, "branch": "main",
               "content": base64.b64encode(noi_dung.encode("utf-8")).decode()}
    if r.status_code == 200: payload["sha"] = r.json()["sha"]
    r2 = requests.put(url, headers=h, json=payload, timeout=30)
    if r2.status_code not in (200, 201): raise RuntimeError("ghi repo loi %s" % r2.status_code)
da = "khong"
try:
    ghi_file_repo("ket_qua/t037_bao_cao.txt", txt, "t037 bao cao fix boss")
    da = "co"
except Exception as e:
    p("(loi upload: %s)" % e)
print("XONG t037: head=%s upload=%s" % (head, da), flush=True)
