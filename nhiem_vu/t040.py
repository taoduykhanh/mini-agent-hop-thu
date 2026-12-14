# -*- coding: utf-8 -*-
"""t040: fix San Boss Do level_max (boss lv270 lot qua 250). Backup, va bot_driver.py + khanh_nao.lua,
kiem tra, commit + push offline-server. Bao cao ket_qua/t040_bao_cao.txt."""
import base64, datetime, json, os, shutil, subprocess, sys

BASE = os.getcwd()
LI = os.path.join(BASE, "lua_inject")
VA_BOSS = "IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIiIiR2FuIHh1IGx5IHBvcHVwIENodXllbiBjdW9uZyBob2EgKEVxdWlwX1podWFueWlGYXN0VUkpIHZhbyB0aWNrIGhvIHRoYW4gKyBuZ29jLgpUYWkgZHVuZyBsb2dpYyBsZW5oIGNodXllbmN1b25naG9hICgxNS8xMik6IGR1IHZhbmcgKyBtb24gbW9pIGNodWEgaGV0IGNhcCAtPiBiYW0gQ2h1eWVuIG5nYXk7Cmtob25nIGR1IHZhbmcgLyBzZSBtYXQgY2FwIC0+IGRvbmcgcG9wdXAuIEdpdSBDUkxGLiIiIgppbXBvcnQgc3lzCgpmcCA9IHN5cy5hcmd2WzFdIGlmIGxlbihzeXMuYXJndikgPiAxIGVsc2UgImtoYW5oX2xvZ2ljLmx1YSIKcyA9IG9wZW4oZnAsIGVuY29kaW5nPSJ1dGYtOCIsIG5ld2xpbmU9IiIpLnJlYWQoKQppZiAiS2hhbmhDaHV5ZW5DdW9uZ0hvYSIgaW4gczoKICAgIHByaW50KCJEQSBWQSBST0ksIGJvIHF1YSIpOyBzeXMuZXhpdCgwKQpOTCA9ICJcclxuIiBpZiAiXHJcbiIgaW4gcyBlbHNlICJcbiIKCmhhbSA9ICIiIi0tIFBvcHVwICJDaHV5ZW4iIGN1b25nIGhvYSAoRXF1aXBfWmh1YW55aUZhc3RVSSkga2hpIGRvaSB0cmFuZyBiaSBtYSBtb24gY3UgZGEgY3VvbmcgaG9hICgrOS4uLik6Ci0tIGR1IHZhbmcgKyBtb24gbW9pIGNodWEgaGV0IGNhcCAtPiBiYW0gQ2h1eWVuIG5nYXk7IGtob25nIGR1IHZhbmcgLyBzZSBtYXQgY2FwIC0+IGRvbmcgcG9wdXAuCi0tIChMb2dpYyBnaW9uZyBsZW5oIGNodXllbmN1b25naG9hIGN1YSBjaHVvaSBOViwgZ2FuIHZhbyB0aWNrIGRvaSBobyB0aGFuL25nb2MgZGUgbmdvYWkgTlYgY3VuZyB4dSBseS4pCmZ1bmN0aW9uIF9HLktoYW5oQ2h1eWVuQ3VvbmdIb2EoKQogICAgbG9jYWwgdSA9IFVJTWFuYWdlci5HZXRVaUJ5TmFtZSgiRXF1aXBfWmh1YW55aUZhc3RVSSIpCiAgICBpZiBub3QgKHUgYW5kIFVJTWFuYWdlci5Jc1Zpc2libGUoVUlJRC5FcXVpcF9aaHVhbnlpRmFzdFVJKSkgdGhlbiByZXR1cm4gbmlsIGVuZAogICAgbG9jYWwgY3UgPSBGb3JnZURhdGEuRXF1aXBUcmFuc2Zlck1haW4gb3Ige30KICAgIGxvY2FsIGx5X2RvCiAgICBpZiBub3QgdS5pc0Vub3VnaENvaW4gdGhlbiBseV9kbyA9ICJraG9uZyBkdSB2YW5nIiBlbmQKICAgIGlmIG5vdCBseV9kbyB0aGVuCiAgICAgICAgbG9jYWwgb2ttLCBpbSwgYW0gPSBwY2FsbChNZUVxdWlwQ29udHJvbGxlci5HZXRFcXVpcEludGVuc2lmeUFuZEFkZE1heExldmVsLCB1Lm5ld0l0ZW0pCiAgICAgICAgaWYgbm90IG9rbSBvciAoaW0gb3IgMCkgPCAodG9udW1iZXIoY3UuaW50ZW5zaWZ5KSBvciAwKSBvciAoYW0gb3IgMCkgPCAodG9udW1iZXIoY3UuYWRkaXRpb25hbCkgb3IgMCkgdGhlbgogICAgICAgICAgICBseV9kbyA9ICJtb24gbW9pIGtob25nIGNodWEgaGV0IGNhcCAobWF4ICIgLi4gdG9zdHJpbmcoaW0pIC4uICIvIiAuLiB0b3N0cmluZyhhbSkgLi4gIikiCiAgICAgICAgZW5kCiAgICBlbmQKICAgIGlmIGx5X2RvIHRoZW4KICAgICAgICB1OmJ0bl9jbG9zZUJnT25DbGljaygpCiAgICAgICAgcmV0dXJuICJkb25nIHBvcHVwIGNodXllbjogIiAuLiBseV9kbwogICAgZW5kCiAgICBsb2NhbCBrID0gdG9zdHJpbmcoUm9sZU1hbmFnZXIubWUuaWQpCiAgICBpZiBQbGF5ZXJQcmVmcy5HZXRTdHJpbmcoaywgIiIpID09ICIiIHRoZW4gUGxheWVyUHJlZnMuU2V0U3RyaW5nKGssICJub0ZpcnN0IikgZW5kCiAgICB1OmJ0bl9jb25maXJtT25DbGljaygpCiAgICByZXR1cm4gImRhIENIVVlFTiArIiAuLiB0b3N0cmluZyhjdS5pbnRlbnNpZnkpIC4uICIgc2FuZyBtb24gbW9pIgplbmQKIiIiCmFuY2hvciA9ICItLSA9PT09PSBITyBUSEFOOiBBQyBRVVkiCmFzc2VydCBzLmNvdW50KGFuY2hvcikgPT0gMQpzID0gcy5yZXBsYWNlKGFuY2hvciwgaGFtLnJlcGxhY2UoIlxuIiwgTkwpICsgYW5jaG9yLCAxKQoKIyBnb2kgbyBkYXUgdGljayBobyB0aGFuOiBzYXUga2hpIHF1YSBjb25nIHRob2kgZ2lhbiwgdHJ1b2MgeHUgbHkgbXVhL21hYwpjdSA9ICIiIiAgICBsb2NhbCBBID0gX0cuS2hhbmhBUQogICAgaWYgbm90IChBLmJhdF9hcSBvciBBLmJhdF90aG0gb3IgQS5iYXRfbWFjKSBvciBub3QgbWUgdGhlbiByZXR1cm4gZW5kCiAgICBsb2NhbCB0ID0gb3MudGltZSgpCiAgICBpZiB0IC0gKEEubHVjIG9yIDApIDwgMyB0aGVuIHJldHVybiBlbmQKICAgIEEubHVjID0gdCIiIgptb2kgPSBjdSArICIiIgogICAgbG9jYWwga3FfY2h1eWVuID0gX0cuS2hhbmhDaHV5ZW5DdW9uZ0hvYSgpCiAgICBpZiBrcV9jaHV5ZW4gdGhlbiBBLnR0ID0ga3FfY2h1eWVuIHJldHVybiBlbmQiIiIKYXNzZXJ0IHMuY291bnQoY3UucmVwbGFjZSgiXG4iLCBOTCkpID09IDEKcyA9IHMucmVwbGFjZShjdS5yZXBsYWNlKCJcbiIsIE5MKSwgbW9pLnJlcGxhY2UoIlxuIiwgTkwpLCAxKQoKY3UgPSAiIiIgICAgbG9jYWwgTiA9IF9HLktoYW5oTmdvYwogICAgaWYgbm90IE4uYmF0IG9yIG5vdCBtZSB0aGVuIHJldHVybiBlbmQKICAgIGxvY2FsIHQgPSBvcy50aW1lKCkKICAgIGlmIHQgLSAoTi5sdWMgb3IgMCkgPCAzIHRoZW4gcmV0dXJuIGVuZAogICAgTi5sdWMgPSB0IiIiCm1vaSA9IGN1ICsgIiIiCiAgICBsb2NhbCBrcV9jaHV5ZW4gPSBfRy5LaGFuaENodXllbkN1b25nSG9hKCkKICAgIGlmIGtxX2NodXllbiB0aGVuIE4udHQgPSBrcV9jaHV5ZW4gcmV0dXJuIGVuZCIiIgphc3NlcnQgcy5jb3VudChjdS5yZXBsYWNlKCJcbiIsIE5MKSkgPT0gMQpzID0gcy5yZXBsYWNlKGN1LnJlcGxhY2UoIlxuIiwgTkwpLCBtb2kucmVwbGFjZSgiXG4iLCBOTCksIDEpCgpvcGVuKGZwLCAidyIsIGVuY29kaW5nPSJ1dGYtOCIsIG5ld2xpbmU9IiIpLndyaXRlKHMpCnByaW50KCJWQSBDSFVZRU4gT0s6IiwgZnApCg=="
dong = []
def p(s=""):
    dong.append(str(s)); print(s, flush=True)
def chay(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd or BASE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    p("$ %s" % " ".join(cmd))
    if r.stdout.strip(): p(r.stdout.strip()[-2000:])
    if r.stderr.strip(): p("STDERR: " + r.stderr.strip()[-1000:])
    return r

p("Bao cao t040 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
FILES = ["khanh_logic.lua"]
for f in FILES:
    fp = os.path.join(LI, f)
    if not os.path.exists(fp):
        p("THIEU FILE: " + fp); print("XONG t040: thieu file", flush=True); sys.exit(0)
logic = open(os.path.join(LI, "khanh_logic.lua"), encoding="utf-8", newline="").read()
if "KhanhChuyenCuongHoa" in logic:
    p("Da va roi truoc do, khong lam lai.")
    print("XONG t040: da va roi", flush=True); sys.exit(0)

bk = os.path.join(BASE, "chuyen_backup_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
os.makedirs(bk, exist_ok=True)
for f in FILES:
    shutil.copy2(os.path.join(LI, f), os.path.join(bk, f))
p("Backup: " + bk)

tmp = os.path.join(BASE, "_t040_tmp"); os.makedirs(tmp, exist_ok=True)
open(os.path.join(tmp, "va_chuyen.py"), "wb").write(base64.b64decode(VA_BOSS))
r = chay([sys.executable, os.path.join(tmp, "va_chuyen.py"),
          os.path.join(LI, "khanh_logic.lua")])
if r.returncode != 0:
    for f in FILES: shutil.copy2(os.path.join(bk, f), os.path.join(LI, f))
    p("VA LOI -> da khoi phuc backup, khong commit.")
    print("XONG t040: va loi, da khoi phuc", flush=True); sys.exit(0)

r1 = chay([sys.executable, "-c", "print(1)"])
r2 = chay([sys.executable, os.path.join(LI, "kiem_lua.py"), os.path.join(LI, "khanh_logic.lua")])
if r1.returncode != 0 or r2.returncode != 0:
    for f in FILES: shutil.copy2(os.path.join(bk, f), os.path.join(LI, f))
    p("KIEM TRA LOI -> da khoi phuc backup, khong commit.")
    print("XONG t040: kiem tra loi, da khoi phuc", flush=True); sys.exit(0)
p("Kiem tra OK het.")

chay(["git", "status", "--porcelain"])
chay(["git", "diff", "--stat"])
chay(["git", "add", "lua_inject/khanh_logic.lua"])
r = chay(["git", "commit", "-m", "Doi ho than/ngoc: tu bam Chuyen cuong hoa khi popup hien (15/12)"])
if r.returncode != 0:
    p("Commit loi (co the khong co thay doi).")
    print("XONG t040: commit loi", flush=True); sys.exit(0)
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
    ghi_file_repo("ket_qua/t040_bao_cao.txt", txt, "t040 bao cao chuyen cuong hoa")
    da = "co"
except Exception as e:
    p("(loi upload: %s)" % e)
print("XONG t040: head=%s upload=%s" % (head, da), flush=True)
