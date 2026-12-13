# -*- coding: utf-8 -*-
"""t020: ap dung tinh nang LAY BUFF len PC (14/12).
- Chi va 3 file: lua_inject/khanh_logic.lua, lua_inject/bot_driver.py, lua_inject/ui.html
- Dung lai neu: sai nhanh, 3 file co thay doi chua commit, anchor va khong khop,
  kiem tra sau va that bai, hoac GitHub co commit ma PC chua co.
- Sao luu ban goc truoc khi va. Commit dung 3 file roi push (khong force).
- KHONG khoi dong lai driver, KHONG nap logic vao game.
Dong cuoi la tom tat."""
import base64
import datetime
import io
import json
import os
import shutil
import subprocess
import sys

BASE = os.getcwd()
LUA_DIR = os.path.join(BASE, "lua_inject")
FILES = ["lua_inject/khanh_logic.lua", "lua_inject/bot_driver.py", "lua_inject/ui.html"]
dong = []

def p(s=""):
    dong.append(str(s))
    print(s, flush=True)

def git(*args, timeout=120):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    r = subprocess.run(["git"] + list(args), cwd=BASE, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=timeout, env=env)
    return r.returncode, (r.stdout or "") + (r.stderr or "")

def dung(ly_do):
    p("DUNG LAI: " + ly_do)
    ghi_bao_cao()
    print("XONG t020: DUNG - " + ly_do, flush=True)
    sys.exit(0)

def ghi_bao_cao():
    try:
        import requests
        cfg = json.load(open(os.path.join(BASE, "config.json"), encoding="utf-8"))
        token = cfg.get("github_token", "")
        if not token:
            return
        h = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json"}
        url = ("https://api.github.com/repos/taoduykhanh/mini-agent-hop-thu"
               "/contents/ket_qua/t020_laybuff.txt")
        r = requests.get(url + "?ref=main", headers=h, timeout=20)
        payload = {"message": "t020: bao cao ap dung lay buff", "branch": "main",
                   "content": base64.b64encode("\n".join(dong).encode("utf-8")).decode()}
        if r.status_code == 200:
            payload["sha"] = r.json()["sha"]
        requests.put(url, headers=h, json=payload, timeout=30)
    except Exception as e:
        print("(loi ghi bao cao: %s)" % e, flush=True)

p("Bao cao t020 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
p("Thu muc agent: %s" % BASE)

rc, out = git("rev-parse", "--abbrev-ref", "HEAD")
nhanh = out.strip()
p("Nhanh hien tai: %s" % nhanh)
if nhanh != "offline-server":
    dung("dang o nhanh %s, khong phai offline-server" % nhanh)

rc, out = git("status", "--porcelain", "--", *FILES)
if out.strip():
    p(out)
    dung("3 file can va dang co thay doi chua commit (co the Claude Code dang lam) - khong dung vao")

# Da va roi thi thoi (chay lai khong va chong)
logic_txt = io.open(os.path.join(BASE, FILES[0]), encoding="utf-8", errors="ignore").read()
if "KhanhLayBuff" in logic_txt:
    dung("khanh_logic.lua da co tinh nang lay buff roi")

rc, out = git("fetch", "origin", "offline-server")
if rc != 0:
    dung("git fetch loi: " + out[-300:])
rc, out = git("rev-list", "--count", "HEAD..origin/offline-server")
if rc == 0 and out.strip() not in ("", "0"):
    dung("GitHub co %s commit ma PC chua co - can keo ve truoc" % out.strip())

# Sao luu
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
bk = os.path.join(BASE, "laybuff_backup_" + ts)
os.makedirs(bk, exist_ok=True)
for f in FILES:
    shutil.copy2(os.path.join(BASE, f), os.path.join(bk, os.path.basename(f)))
p("Da sao luu ban goc vao: %s" % bk)


VA_LOGIC = '# -*- coding: utf-8 -*-\n"""Va khanh_logic.lua: tinh nang LAY BUFF (14/12).\nChi CHEN THEM 3 cho, khong sua dong cu nao:\n1. Khoi _G.KhanhLayBuff* truoc khoi ELF BUFF DONG DOI.\n2. Lenh timnguoi truoc lenh elf.\n3. Truong state.laybuff sau truong acquy."""\nimport io\n\nsrc = io.open(P, encoding="utf-8", newline="").read()  # giu nguyen CRLF cua file goc\n\n\ndef chen(anchor, them, truoc=True):\n    global src\n    assert src.count(anchor) == 1, "anchor khong duy nhat: %r (thay %d)" % (anchor[:60], src.count(anchor))\n    them = them.replace("\\n", "\\r\\n")\n    src = src.replace(anchor, (them + anchor) if truoc else (anchor + them), 1)\n\n\n# ---- 1. Khoi lay buff ----\nKHOI = \'\'\'-- ===== LAY BUFF (14/12 user): nhan vat di toi Elf (nguoi choi khac, SmartPK tu nhan loi moi\n-- to doi) xin buff cong/thu roi roi doi; driver dieu phoi chuyen di. Lua chi lam 2 viec:\n-- (1) bao buff con lai cua MINH + ket qua dinh vi vao state.laybuff;\n-- (2) lenh timnguoi: dinh vi nguoi choi theo rid (ReqFindOtherPoint loai 0, giong nut\n--     "Tim nguoi choi" cua game; loai 1 = rong lua da dung o lenh timrong).\n_G.KhanhLayBuff = _G.KhanhLayBuff or { vt = nil, hoi_luc = 0 }\nlocal LB_NHOM = { thu = 31000070, cong = 31000080 }   -- Anh Sang Bao Ve / Suc Manh Chien Than (600s)\nlocal function lb_buff_con(nhom)\n    local con = -1\n    pcall(function()\n        local me = RoleManager.me\n        for _, s in ipairs(BuffData.GetBuffs(me.id) or {}) do\n            if s.buffConfig and s.buffConfig.buffGroup == nhom then con = math.max(con, s.time or 0) end\n        end\n    end)\n    return con\nend\nfunction _G.KhanhLayBuffJs()\n    local vt = _G.KhanhLayBuff.vt\n    local vt_js = "null"\n    if vt then\n        vt_js = string.format(\'{"ten":"%s","map":%s,"nhom":%s,"kenh":%s,"x":%s,"y":%s,"tuoi":%d}\',\n            esc(vt.ten or ""), jn(vt.map), jn(vt.nhom), jn(vt.kenh), jn(vt.x), jn(vt.y), os.time() - vt.luc)\n    end\n    local cd = 0\n    pcall(function()\n        cd = math.max(0, math.floor((RoleManager.me:GetCdEndTime(CdEnum.Find, ECdKey.findPlayer) or 0)\n            - Time.GetServerTime()))\n    end)\n    return string.format(\'{"thu":%.0f,"cong":%.0f,"cd":%d,"vt":%s}\',\n        lb_buff_con(LB_NHOM.thu), lb_buff_con(LB_NHOM.cong), cd, vt_js)\nend\nfunction _G.KhanhXuLyTimNguoi(msg)\n    if not msg then return end\n    if os.time() - (_G.KhanhLayBuff.hoi_luc or 0) > 15 then return end   -- chi nhan ket qua bot vua hoi\n    -- ghi log day du cac truong cua msg (de biet cau truc that: co kenh/line khong)\n    pcall(function()\n        local p = sh_path("timnguoi", ".txt")\n        local f = p and io.open(p, "a")\n        if f then\n            local ds = {}\n            for k, v in pairs(msg) do ds[#ds + 1] = tostring(k) .. "=" .. tostring(v) end\n            f:write(os.date("%H:%M:%S"), " ", table.concat(ds, " "), "\\\\n")\n            f:close()\n        end\n    end)\n    local mid = tonumber(msg.mapId)\n    local cfg = mid and ConfigManager.GetConfig("cfg_Map_map", mid, "id")\n    _G.KhanhLayBuff.vt = {\n        ten = tostring(msg.name or ""), map = mid,\n        nhom = cfg and cfg.groupId, kenh = tonumber(msg.line) or (cfg and cfg.cline),\n        x = tonumber(msg.x), y = tonumber(msg.y), luc = os.time(),\n    }\n    pcall(function() if UIManager.IsVisible(UIID.Map_FindUI) then UIManager.Hide(UIID.Map_FindUI) end end)\nend\nfunction _G.KhanhDangKyTimNguoi()\n    if _G.KhanhLayBuff._reg then return end\n    local ok = pcall(function()\n        local c = EventContainer(NetManager)\n        c:Regist(MapMessage.ResFindOtherPoint, function(_, msg)\n            pcall(_G.KhanhXuLyTimNguoi, msg)\n        end)\n        _G.KhanhLayBuff._cont = c\n    end)\n    if ok then _G.KhanhLayBuff._reg = true end\nend\n\n\'\'\'\nchen("-- ===== ELF BUFF DONG DOI", KHOI)\n\n# ---- 2. Lenh timnguoi ----\nLENH = \'\'\'        elseif lenh == "timnguoi" then\n            -- dinh vi nguoi choi theo rid (nut "Tim nguoi choi" cua game): ReqFindOtherPoint(0, rid).\n            -- Ket qua vao state.laybuff.vt. Dang hoi chieu thi bao cd con lai, khong gui (khong ton vat pham).\n            _G.KhanhDangKyTimNguoi()\n            local rid = doc_chu(s, "rid") or tostring(doc_so(s, "rid") or "")\n            local ridn = math.tointeger(tonumber(rid)) or rid\n            if rid == "" or rid == "0" then\n                kq(id, "loi timnguoi: thieu rid")\n            elseif SceneData.IsCDMapFind(ECdKey.findPlayer) then\n                local cd = 0\n                pcall(function()\n                    cd = math.max(0, math.floor((RoleManager.me:GetCdEndTime(CdEnum.Find, ECdKey.findPlayer) or 0)\n                        - Time.GetServerTime()))\n                end)\n                kq(id, "timnguoi: dang hoi chieu con " .. cd .. "s")\n            else\n                SceneData.findId, SceneData.findType = ridn, 0\n                _G.KhanhLayBuff.hoi_luc = os.time()\n                _G.KhanhRongHoiLuc = 0   -- ket qua sap ve la cua nguoi, khong phai rong\n                SceneController.ReqFindOtherPoint(0, ridn)\n                kq(id, "ok timnguoi " .. tostring(rid))\n            end\n\'\'\'\nchen(\'        elseif lenh == "elf" then\', LENH)\n\n# ---- 3. Truong state.laybuff ----\nANCHOR_STATE = \'\\\',"acquy":\\\' .. ((function() local ok, v = pcall(_G.KhanhAcQuyJs) return ok and v or "null" end)():gsub("%%", "%%%%")) ..\'\nTHEM_STATE = \'\\n        \\\',"laybuff":\\\' .. ((function() local ok, v = pcall(_G.KhanhLayBuffJs) return ok and v or "null" end)():gsub("%%", "%%%%")) ..\'\nchen(ANCHOR_STATE, THEM_STATE, truoc=False)\n\nio.open(P, "w", encoding="utf-8", newline="").write(src)\nprint("va logic xong:", len(src), "ky tu")\n'

VA_DRIVER = '# -*- coding: utf-8 -*-\n"""Va bot_driver.py: tinh nang LAY BUFF (14/12). Chi CHEN THEM, giu nguyen CRLF."""\nimport io\n\nsrc = io.open(P, encoding="utf-8", newline="").read()\n\n\ndef chen(anchor, them, truoc=False):\n    global src\n    anchor = anchor.replace("\\n", "\\r\\n")\n    assert src.count(anchor) == 1, "anchor khong duy nhat: %r (thay %d)" % (anchor[:70], src.count(anchor))\n    them = them.replace("\\n", "\\r\\n")\n    src = src.replace(anchor, (them + anchor) if truoc else (anchor + them), 1)\n\n\n# D1. Flag tick\nchen(\'ELFK_FLAG = os.path.join(HERE, f"elfkd_on{TAG}.flag")     # Elf: KHONG danh boss, chi buff + Tri Lieu luan phien\',\n     \'\\nLB_FLAG = os.path.join(HERE, f"laybuff_on{TAG}.flag")     # LAY BUFF: buff sap het -> di toi Elf (nguoi choi khac) xin buff roi ve\')\n\n# D2. Cau hinh mac dinh\nchen(\'    "ac_quy": False,      # 09/12: o ho than trong (Ac Quy het do ben) -> mac Ac Quy trong tui, khong co thi mua 1 con (8000 MU Coin Khoa)\',\n     \'\\n    "lay_buff": None,     # 14/12 LAY BUFF: {"ten": "POL", "rid": "", "nguong": 60} buff con < nguong giay thi di lay (None = chua cau hinh)\')\n\n# D3. Luu cau hinh\nchen(\'                                     "con_dau", "con_dau_n", "con_dau_k", "con_dau_mua", "ac_quy",\',\n     \' "lay_buff",\')\n\n# D4. View cho UI\nchen(\'THUOC_VIEW = {}                # snapshot binh HP/MP + diem tiem nang cho UI\',\n     \'\\nLAYBUFF_VIEW = {}              # snapshot lay buff (buff con lai, trang thai chuyen di) cho UI\')\n\n# D5. Lenh tu UI / lenh tay\nLENH = \'\'\'    elif p[0] in ("laybuff", "tatlaybuff"):\n        if p[0] == "laybuff":\n            open(LB_FLAG, "w").write("1")\n            if not CAUHINH.get("lay_buff"):\n                CAUHINH["lay_buff"] = {"ten": "POL", "rid": "", "nguong": 60}\n                luu_cauhinh()\n        else:\n            try:\n                os.remove(LB_FLAG)\n            except Exception:\n                pass\n            if globals().get("_LB"):\n                globals()["_LB"]["tt"] = ""\n        print("\\\\n>> Lay buff tu Elf: %s" % ("BAT" if p[0] == "laybuff" else "TAT"))\n    elif p[0] == "laybuffcfg":\n        # laybuffcfg <ten Elf> <nguong giay>  (rid giu nguyen, bot tu hoc khi thay Elf o gan)\n        _c = dict(CAUHINH.get("lay_buff") or {"ten": "POL", "rid": "", "nguong": 60})\n        if len(p) > 1 and p[1]:\n            if _c.get("ten") != p[1]:\n                _c["rid"] = ""          # doi Elf khac -> hoc lai rid\n            _c["ten"] = p[1]\n        if len(p) > 2 and p[2].isdigit():\n            _c["nguong"] = max(10, min(590, int(p[2])))\n        CAUHINH["lay_buff"] = _c\n        luu_cauhinh()\n        print(f"\\\\n>> Lay buff: Elf={_c[\'ten\']} rid={_c.get(\'rid\') or \'(chua hoc)\'} nguong={_c[\'nguong\']}s")\n\'\'\'\nchen(\'    elif p[0] in ("tuuongexp", "tattuuongexp"):\', LENH, truoc=True)\n\n# D6. API state cho UI\nchen(\'                             "elfkd": os.path.exists(ELFK_FLAG),\',\n     \'\\n                             "laybuff": os.path.exists(LB_FLAG),\')\nchen(\'                    "thuoc": dict(THUOC_VIEW),\',\n     \'\\n                    "laybuff": dict(LAYBUFF_VIEW),\')\n\n# D7. Dieu phoi: dang di lay buff thi giu quyen (nhu mua thuoc)\nchen(\'\'\'            if globals().get("_MT", {}).get("tt") and active in (None, "train", "mecung", "sanbossdo", "nhiemvu", "theosau"):\n                active = "muathuoc"\'\'\',\n     \'\'\'\n            # dang di lay buff: giu quyen lai toi khi xong/bo (PK, Blood/Devil, su kien van chen ngang duoc)\n            if globals().get("_LB", {}).get("tt") and active in (None, "train", "mecung", "sanbossdo", "nhiemvu", "theosau"):\n                active = "laybuff"\'\'\')\n\n# D8. May trang thai lay buff (truoc khoi TU CONG DIEM)\nKHOI = \'\'\'            # ---- LAY BUFF (14/12 user): buff cong/thu con < nguong -> dinh vi Elf (nguoi choi khac,\n            # SmartPK tu nhan loi moi to doi) -> bay toi -> tao doi moi Elf -> cho 2 buff len -> roi doi\n            # -> ve bai. Chi xuat phat khi ranh/Train/Me Cung/San boss/Theo sau, khong co boss trong\n            # 20 o va dang choi 1 minh (cho xong viec); PK/Blood-Devil/su kien chen ngang thi tam dung.\n            _lb_cfg = CAUHINH.get("lay_buff") or {}\n            _lb = globals().setdefault("_LB", {"tt": "", "luc": 0, "xong": 0, "thu": 0, "gui": 0})\n            _lbs = st.get("laybuff") or {}\n            _lb_ten = str(_lb_cfg.get("ten") or "POL")\n            _lb_nguong = int(_lb_cfg.get("nguong") or 60)\n            for _p in nguoi:   # hoc rid cua Elf khi thay o gan (dinh vi theo rid, khong theo ten)\n                if (_p.get("ten") or "") == _lb_ten and _p.get("id") \\\\\n                        and str(_lb_cfg.get("rid") or "") != str(_p["id"]):\n                    _lb_cfg["rid"] = str(_p["id"])\n                    CAUHINH["lay_buff"] = _lb_cfg\n                    luu_cauhinh()\n                    print(f"\\\\n[laybuff] da hoc rid cua {_lb_ten}: {_p[\'id\']}")\n            _lb_thu, _lb_cong = _lbs.get("thu"), _lbs.get("cong")\n            _lb_con = min([x for x in (_lb_thu, _lb_cong) if x is not None], default=None)\n            _td_lb = st.get("todoi") or []\n            _lb_trong_doi = any((t.get("ten") or "") == _lb_ten for t in _td_lb)\n            _lb_pol = next((p for p in nguoi if (p.get("ten") or "") == _lb_ten), None)\n            _lb_pol_gan = bool(_lb_pol and kc_cua(_lb_pol) <= 12)\n\n            def _lb_ket(thanh_cong, ly_do=""):\n                nonlocal tuan_tt\n                if _lb.get("da_moi"):\n                    gui_lenh({"lenh": "roidoi"})\n                _lb.update(tt="", xong=now, da_moi=False)\n                tuan_tt = "ve_nha"   # Train tu quay ve bai; San boss tu chon lai muc tieu\n                print(f"\\\\n[laybuff] {\'XONG\' if thanh_cong else \'BO\'}: {ly_do}")\n\n            if _lb["tt"] and (bc_trong or is_bcds_map(gid(st)) or me.get("chet")):\n                _lb.update(tt="", xong=now)   # bi keo vao phong ban / chet -> huy chuyen (khong roi doi o day)\n                print("\\\\n[laybuff] huy chuyen (phong ban/chet)")\n            elif _lb["tt"] == "":\n                if (os.path.exists(LB_FLAG) and _lb_con is not None and _lb_con < _lb_nguong\n                        and not me.get("chet") and now - _lb["xong"] > 120\n                        and active in (None, "train", "mecung", "sanbossdo", "theosau")\n                        and not any(kc_cua(b) <= 20 for b in boss) and not st.get("dich")\n                        and len(_td_lb) <= 1):\n                    if _lb_pol_gan:\n                        _lb.update(tt="moi", luc=now, thu=0, gui=0, da_moi=False)\n                        print(f"\\\\n[laybuff] buff con {_lb_con:.0f}s, {_lb_ten} o ngay gan -> moi vao doi")\n                    elif _lb_cfg.get("rid"):\n                        _lb.update(tt="tim", luc=now, thu=0, gui=0, da_moi=False)\n                        gui_lenh({"lenh": "timnguoi", "rid": str(_lb_cfg["rid"])})\n                        print(f"\\\\n[laybuff] buff con {_lb_con:.0f}s -> dinh vi {_lb_ten}")\n                    elif now - _lb.get("nhac", 0) > 600:\n                        _lb["nhac"] = now\n                        print(f"\\\\n[laybuff] chua biet rid cua {_lb_ten} (chua tung thay o gan) -> chua di lay buff duoc")\n            elif active == "laybuff":\n                if _lb["tt"] == "tim":\n                    _vt = _lbs.get("vt") or {}\n                    if _vt.get("nhom") and (_vt.get("tuoi") or 999) <= 20:\n                        _lb.update(tt="di", luc=now, vt=_vt, gui=0)\n                        print(f"\\\\n[laybuff] {_lb_ten} o map {_vt.get(\'nhom\')} K{_vt.get(\'kenh\')} "\n                              f"({_vt.get(\'x\')},{_vt.get(\'y\')}) -> di toi")\n                    elif now - _lb["luc"] > 20:\n                        if (_lbs.get("cd") or 0) > 0 and now - _lb["luc"] <= 240:\n                            pass   # cho het hoi chieu tim nguoi\n                        elif _lb["thu"] < 2:\n                            _lb.update(luc=now, thu=_lb["thu"] + 1)\n                            gui_lenh({"lenh": "timnguoi", "rid": str(_lb_cfg.get("rid") or "")})\n                        else:\n                            _lb_ket(False, f"khong dinh vi duoc {_lb_ten} (offline / hoi chieu tim nguoi {_lbs.get(\'cd\')}s)")\n                elif _lb["tt"] == "di":\n                    _vt = _lb.get("vt") or {}\n                    _kc_dich = ((me.get("cx", 0) - (_vt.get("x") or 0)) ** 2\n                                + (me.get("cz", 0) - (_vt.get("y") or 0)) ** 2) ** 0.5\n                    if str(gid(st)) == str(_vt.get("nhom")) and (_lb_pol_gan or _kc_dich <= 8):\n                        _lb.update(tt="moi", luc=now, thu=0, gui=0)\n                        print(f"\\\\n[laybuff] da toi cho {_lb_ten} -> moi vao doi")\n                    elif now - _lb["luc"] > 180:\n                        _lb_ket(False, "180s chua toi duoc cho Elf")\n                    elif now - _lb.get("gui", 0) > 20 and now - pos_doi_luc > 8:\n                        _lb["gui"] = now\n                        gui_lenh({"lenh": "den", "x": _vt.get("x"), "z": _vt.get("y"),\n                                  "map": int(_vt["nhom"]), "kenh": _vt.get("kenh"), "gan": 1})\n                elif _lb["tt"] == "moi":\n                    if _lb_trong_doi:\n                        _lb.update(tt="cho", luc=now)\n                        gui_lenh({"lenh": "tatdanh"})\n                        print(f"\\\\n[laybuff] {_lb_ten} da vao doi -> cho buff")\n                    elif now - _lb["luc"] > 75:\n                        _lb_ket(False, f"{_lb_ten} khong nhan loi moi sau 75s")\n                    elif now - _lb.get("gui", 0) > 15:\n                        _lb["gui"] = now\n                        _lb["da_moi"] = True\n                        gui_lenh({"lenh": "moidoi",\n                                  "rid": str(_lb_cfg.get("rid") or (_lb_pol or {}).get("id") or "")})\n                elif _lb["tt"] == "cho":\n                    if (_lb_thu or 0) > 400 and (_lb_cong or 0) > 400:\n                        _lb_ket(True, f"buff thu {_lb_thu:.0f}s cong {_lb_cong:.0f}s -> roi doi, ve bai")\n                    elif not _lb_trong_doi and now - _lb["luc"] > 10:\n                        _lb.update(tt="moi", luc=now, gui=0)   # Elf roi doi giua chung -> moi lai\n                    elif not _lb_pol_gan and now - _lb["luc"] > 25 and _lb_cfg.get("rid"):\n                        # da vao doi nhung Elf khong o gan (sai kenh / Elf vua di cho khac) -> dinh vi lai, di tiep\n                        _lb.update(tt="tim", luc=now, thu=0)\n                        gui_lenh({"lenh": "timnguoi", "rid": str(_lb_cfg["rid"])})\n                        print(f"\\\\n[laybuff] {_lb_ten} trong doi nhung khong o gan -> dinh vi lai")\n                    elif now - _lb["luc"] > 120:\n                        _lb_ket(False, f"cho 120s buff chua du (thu {_lb_thu} cong {_lb_cong})")\n            LAYBUFF_VIEW.clear()\n            LAYBUFF_VIEW.update({"bat": os.path.exists(LB_FLAG), "ten": _lb_ten,\n                                 "rid": _lb_cfg.get("rid") or "", "nguong": _lb_nguong,\n                                 "thu": _lb_thu, "cong": _lb_cong, "tt": _lb["tt"], "cd": _lbs.get("cd")})\n\n\'\'\'\nchen(\'            # ---- TU CONG DIEM:\', KHOI, truoc=True)\n\nio.open(P, "w", encoding="utf-8", newline="").write(src)\nprint("va driver xong:", len(src), "ky tu")\n'

VA_UI = '# -*- coding: utf-8 -*-\n"""Va ui.html: muc LAY BUFF (14/12). Chi CHEN THEM, giu nguyen CRLF."""\nimport io\n\nsrc = io.open(P, encoding="utf-8", newline="").read()\n\n\ndef chen(anchor, them, truoc=False):\n    global src\n    anchor = anchor.replace("\\n", "\\r\\n")\n    assert src.count(anchor) == 1, "anchor khong duy nhat: %r (thay %d)" % (anchor[:70], src.count(anchor))\n    them = them.replace("\\n", "\\r\\n")\n    src = src.replace(anchor, (them + anchor) if truoc else (anchor + them), 1)\n\n\n# U1. Muc giao dien sau muc Elf buff dong doi\nchen(\'\'\'          <b>luân phiên Trị Liệu</b> ai bị boss làm mất máu (&lt; 95%, thấp nhất trước). Tự bật 2 tính năng trên</label>\n      </div>\'\'\',\n     \'\'\'\n      <div class="o">\n        <h2>🧝 Lấy buff từ Elf</h2>\n        <label class="dong"><input type="checkbox" id="ckLayBuff" onchange="guiLayBuff()">\n          <b>Tự đi lấy buff</b>: buff công/thủ còn dưới\n          <input type="number" id="lbNguong" style="width:55px" min="10" max="590" value="60" onchange="guiLayBuff()"> giây\n          thì định vị Elf <input type="text" id="lbTen" style="width:90px" value="POL" onchange="guiLayBuff()">\n          (người chơi khác, SmartPK tự nhận lời mời tổ đội), bay tới, tạo tổ đội mời Elf,\n          chờ đủ 2 buff rồi rời đội quay về bãi. Chỉ đi khi rảnh/đang train, chờ xong việc hiện tại\n          <span id="lbTT" class="nho"></span></label>\n      </div>\'\'\')\n\n# U2. Ham gui cau hinh\nchen(\'\'\'function guiConDau(){\n  const n=parseInt(document.getElementById(\'cdN\').value)||80, k=parseInt(document.getElementById(\'cdK\').value)||3;\n  const m=document.getElementById(\'ckCdMua\').checked ? 1 : 0;\n  lenh(\'condau \'+(document.getElementById(\'ckConDau\').checked?\'1\':\'0\')+\' \'+n+\' \'+k+\' \'+m);\n}\'\'\',\n     \'\'\'\nfunction guiLayBuff(){\n  const ten=(document.getElementById(\'lbTen\').value||\'POL\').trim().split(/\\\\s+/)[0];\n  const ng=parseInt(document.getElementById(\'lbNguong\').value)||60;\n  lenh(\'laybuffcfg \'+ten+\' \'+ng);\n  lenh(document.getElementById(\'ckLayBuff\').checked?\'laybuff\':\'tatlaybuff\');\n}\'\'\')\n\n# U3. Dong bo trang thai tu driver\nchen(\'\'\'  const ckElfKD=document.getElementById(\'ckElfKD\');\n  if (document.activeElement!==ckElfKD) ckElfKD.checked=!!tick.elfkd;\'\'\',\n     \'\'\'\n  const ckLayBuff=document.getElementById(\'ckLayBuff\');\n  if (ckLayBuff && document.activeElement!==ckLayBuff) ckLayBuff.checked=!!tick.laybuff;\n  const lb=st.laybuff||{}, lbTen=document.getElementById(\'lbTen\'), lbNguong=document.getElementById(\'lbNguong\');\n  if (lbTen && lb.ten && document.activeElement!==lbTen) lbTen.value=lb.ten;\n  if (lbNguong && lb.nguong && document.activeElement!==lbNguong) lbNguong.value=lb.nguong;\n  const lbTT=document.getElementById(\'lbTT\');\n  if (lbTT) lbTT.textContent = tick.laybuff\n    ? (\'buff thủ \'+(lb.thu??\'?\')+\'s · công \'+(lb.cong??\'?\')+\'s\'\n       +(lb.tt?(\' · đang: \'+({tim:\'định vị Elf\',di:\'đi tới Elf\',moi:\'mời vào đội\',cho:\'chờ buff\'}[lb.tt]||lb.tt)):\'\')\n       +(lb.rid?\'\':\' · chưa học id Elf (cần thấy Elf ở gần 1 lần)\'))\n    : \'\';\'\'\')\n\nio.open(P, "w", encoding="utf-8", newline="").write(src)\nprint("va ui xong:", len(src), "ky tu")\n'

# ===== VA 3 FILE (chi chen them, anchor phai duy nhat) =====
def va_file(duong_dan_tuong_doi, code_va):
    P = os.path.join(BASE, duong_dan_tuong_doi)
    g = {"__name__": "__main__", "P": P}
    exec(compile(code_va, duong_dan_tuong_doi + " (va)", "exec"), g)

try:
    va_file(FILES[0], VA_LOGIC)
    va_file(FILES[1], VA_DRIVER)
    va_file(FILES[2], VA_UI)
except AssertionError as e:
    # khoi phuc tu ban sao luu
    for f in FILES:
        shutil.copy2(os.path.join(bk, os.path.basename(f)), os.path.join(BASE, f))
    dung("anchor va khong khop (%s) - da khoi phuc ban goc, chua doi gi" % e)
p("Da va xong 3 file")

# ===== KIEM TRA SAU VA =====
rc, out = git("diff", "--stat", "--", *FILES)
p("Diff:\n" + out)
r = subprocess.run([sys.executable, "-m", "py_compile", os.path.join(BASE, FILES[1])],
                   capture_output=True, text=True)
if r.returncode != 0:
    for f in FILES:
        shutil.copy2(os.path.join(bk, os.path.basename(f)), os.path.join(BASE, f))
    dung("bot_driver.py khong bien dich duoc sau va - da khoi phuc ban goc: " + (r.stderr or "")[-300:])
p("py_compile bot_driver.py: OK")
kiem = os.path.join(LUA_DIR, "kiem_lua.py")
if os.path.exists(kiem):
    r = subprocess.run([sys.executable, kiem, os.path.join(BASE, FILES[0])],
                       capture_output=True, text=True, timeout=180)
    p("kiem_lua.py:\n" + (r.stdout or "") + (r.stderr or ""))
    if "OK" not in (r.stdout or ""):
        for f in FILES:
            shutil.copy2(os.path.join(bk, os.path.basename(f)), os.path.join(BASE, f))
        dung("kiem_lua khong dat - da khoi phuc ban goc")
else:
    p("(khong thay kiem_lua.py tren PC - bo qua kiem tra lua)")

# ===== COMMIT + PUSH =====
rc, out = git("add", "--", *FILES)
if rc != 0:
    dung("git add loi: " + out[-300:])
rc, out = git("commit", "-m", "Lay buff tu Elf (14/12): dinh vi POL, tao doi xin buff, roi doi ve bai")
p(out)
if rc != 0:
    dung("git commit loi")
rc, out = git("push", "origin", "offline-server")
p(out)
if rc != 0:
    dung("git push loi (commit da o tren PC, chua len GitHub)")
rc, out = git("rev-parse", "--short", "HEAD")
p("Commit moi: %s" % out.strip())
p("Luu y: chua khoi dong lai driver, chua nap logic moi vao game.")
ghi_bao_cao()
print("XONG t020: da va + commit %s + push lay buff (backup %s)" % (out.strip(), bk), flush=True)
