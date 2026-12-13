# -*- coding: utf-8 -*-
"""t016: ping kiem tra ket noi Muse <-> mini-agent tren PC.
Chi DOC va bao cao, khong sua/xoa bat cu file nao.
Dong cuoi cung la tom tat (runner lay lam ket qua)."""
import datetime
import json
import os
import subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
# runner chay task voi cwd = thu muc agent; file task nam o thu muc agent
# hoac thu muc con, nen do ca hai cho de tim lua_inject
UNG_VIEN = [os.getcwd(), BASE, os.path.dirname(BASE)]


def tim_thu_muc_agent():
    for d in UNG_VIEN:
        if os.path.isdir(os.path.join(d, "lua_inject")):
            return d
    return os.getcwd()


def thong_tin_file(duong_dan):
    if not os.path.exists(duong_dan):
        return "khong co"
    st = os.stat(duong_dan)
    sua = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")
    return "%d byte, sua lan cuoi %s" % (st.st_size, sua)


def dem_tien_trinh(ten):
    try:
        out = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq %s" % ten, "/NH"],
            capture_output=True, text=True, timeout=15,
        ).stdout
        return out.lower().count(ten.lower())
    except Exception:
        return -1


gio_pc = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
thu_muc = tim_thu_muc_agent()
logic = thong_tin_file(os.path.join(thu_muc, "lua_inject", "khanh_logic.lua"))
driver = thong_tin_file(os.path.join(thu_muc, "lua_inject", "bot_driver.py"))

co_token = "khong"
try:
    cfg = json.load(open(os.path.join(thu_muc, "config.json"), encoding="utf-8"))
    tok = cfg.get("github_token", "")
    if tok and not tok.startswith("DÁN"):
        co_token = "co"
except Exception:
    co_token = "khong doc duoc config"

ld = dem_tien_trinh("dnplayer.exe")
py = dem_tien_trinh("python.exe")

print("Ping t016 tu PC luc %s" % gio_pc)
print("Thu muc agent: %s" % thu_muc)
print("khanh_logic.lua: %s" % logic)
print("bot_driver.py: %s" % driver)
print("config.json co github_token: %s" % co_token)
print("Tien trinh dnplayer.exe (LDPlayer): %s | python.exe: %s" % (ld, py))
print("XONG t016 ping: PC %s | logic %s | LDPlayer=%s python=%s token=%s"
      % (gio_pc, logic, ld, py, co_token), flush=True)
