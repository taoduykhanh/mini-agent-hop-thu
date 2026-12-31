# -*- coding: utf-8 -*-
"""t042 (sua loi quoting cua t041): tu PC SSH sang VPS (dung cau hinh/chia khoa SSH san co tren PC, nhu Claude truoc day)
va kiem tra CHI DOC: o dia con bao nhieu, RAM tong/trong, top tien trinh an RAM, uptime.
KHONG sua gi tren VPS, KHONG mo RDP, KHONG in IP/hostname/username/mat khau/private key
(repo hop thu la public nen bao cao phai che het thong tin nhay cam).
Bao cao: stdout (runner ghi ket_qua/t042.json) + tu tai ket_qua/t042_bao_cao.txt."""
import base64, datetime, json, os, re, shutil, subprocess, sys

BASE = os.getcwd()
dong = []

def p(s=""):
    dong.append(str(s))
    print(s, flush=True)

def che(txt):
    """Che IP, duong dan Users\\<ten>, va cac chuoi dang host:port khoi bao cao."""
    txt = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b", "<IP-da-che>", txt)
    txt = re.sub(r"(?i)([A-Za-z]:\\Users\\)[^\\\s]+", r"\1<user>", txt)
    txt = re.sub(r"(?i)(/home/)[^/\s]+", r"\1<user>", txt)
    return txt

def ten_alias_an_toan(alias, idx):
    # Chi in alias neu la tu don gian (vd "vps"); alias dang IP/hostname thi che.
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,30}", alias):
        return alias
    return "alias-%d (da che)" % idx

def doc_alias_ssh():
    """Doc %USERPROFILE%\\.ssh\\config, chi lay ten Host alias. Khong doc/in HostName, User, key."""
    home = os.path.expanduser("~")
    ssh_dir = os.path.join(home, ".ssh")
    cfg = os.path.join(ssh_dir, "config")
    aliases = []
    co_config = os.path.exists(cfg)
    if co_config:
        for line in open(cfg, encoding="utf-8", errors="replace"):
            m = re.match(r"\s*Host\s+(.+?)\s*$", line, re.I)
            if m:
                for a in m.group(1).split():
                    if "*" not in a and "?" not in a and a not in aliases:
                        aliases.append(a)
    ten_file = []
    if os.path.isdir(ssh_dir):
        ten_file = sorted(os.listdir(ssh_dir))
    return aliases, co_config, ten_file

def chay_ssh(alias, lenh_xa, timeout=60):
    cmd = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8",
           "-o", "StrictHostKeyChecking=accept-new", alias, lenh_xa]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return r.returncode, (r.stdout or ""), (r.stderr or "")
    except subprocess.TimeoutExpired:
        return -1, "", "timeout sau %ds" % timeout
    except Exception as e:
        return -2, "", "loi chay ssh: %r" % e

PS_SCRIPT = (
    "$ErrorActionPreference='SilentlyContinue'; "
    "Write-Output '--- O DIA ---'; "
    "Get-CimInstance Win32_LogicalDisk | ForEach-Object { "
    "if ($_.Size) { '{0} tong {1} GB, trong {2} GB' -f $_.DeviceID, "
    "[math]::Round($_.Size/1GB,1), [math]::Round($_.FreeSpace/1GB,1) } }; "
    "$os = Get-CimInstance Win32_OperatingSystem; "
    "Write-Output '--- RAM ---'; "
    "'RAM tong: {0} GB, RAM trong: {1} GB' -f "
    "[math]::Round($os.TotalVisibleMemorySize/1MB,1), [math]::Round($os.FreePhysicalMemory/1MB,1); "
    "'Uptime: {0} ngay' -f [math]::Round(((Get-Date) - $os.LastBootUpTime).TotalDays,1); "
    "Write-Output '--- CPU ---'; "
    "Get-CimInstance Win32_Processor | ForEach-Object { 'CPU load: {0}%' -f $_.LoadPercentage }; "
    "Write-Output '--- TOP TIEN TRINH AN RAM ---'; "
    "Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 12 | "
    "ForEach-Object { '{0} (PID {1}): {2} MB' -f $_.ProcessName, $_.Id, "
    "[math]::Round($_.WorkingSet64/1MB) }"
)
PS_DIAG = "powershell -NoProfile -EncodedCommand " + base64.b64encode(
    PS_SCRIPT.encode("utf-16-le")).decode()
# Lenh don gian gui thang (shell SSH cua VPS la PowerShell, theo ket qua t042 truoc do la t041)
LENH_DU_PHONG = [
    "Get-CimInstance Win32_LogicalDisk | Select-Object DeviceID,Size,FreeSpace | Format-List | Out-String -Width 200",
    "Get-CimInstance Win32_OperatingSystem | Select-Object TotalVisibleMemorySize,FreePhysicalMemory,LastBootUpTime | Format-List | Out-String -Width 200",
    "Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 12 ProcessName,Id,WorkingSet64 | Format-Table -AutoSize | Out-String -Width 200",
]

def main():
    p("Bao cao t042 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    p("Nhiem vu: SSH tu PC sang VPS kiem tra o dia + RAM (chi doc, khong sua gi).")

    if not shutil.which("ssh"):
        p("KET LUAN: PC khong co ssh.exe trong PATH, khong SSH duoc.")
        return

    aliases, co_config, ten_file = doc_alias_ssh()
    p("Co file .ssh/config: %s" % ("co" if co_config else "khong"))
    p("File trong thu muc .ssh (chi ten file): %s" % (", ".join(ten_file) if ten_file else "(trong/khong co thu muc)"))
    p("So Host alias trong config: %d" % len(aliases))

    if not aliases:
        p("KET LUAN: khong co alias SSH nao trong config. Claude truoc day co the da dung "
          "IP + mat khau truc tiep, hoac config nam o cho khac. Can user cho IP/hostname + "
          "username + port SSH (khong phai mat khau), hoac chuyen sang cach cap public key.")
        return

    da_kiem = 0
    for idx, alias in enumerate(aliases[:8], 1):
        ten = ten_alias_an_toan(alias, idx)
        rc, out, err = chay_ssh(alias, "hostname", timeout=30)
        if rc != 0:
            ly_do = (err.strip().splitlines() or ["khong ro"])[-1]
            p("[%s] khong ket noi duoc (rc=%d): %s" % (ten, rc, che(ly_do)[:200]))
            continue
        p("[%s] KET NOI DUOC. Chay kiem tra o dia/RAM..." % ten)
        rc2, out2, err2 = chay_ssh(alias, PS_DIAG, timeout=90)
        if rc2 != 0 or "O DIA" not in out2:
            p("(EncodedCommand khong ra ket qua rc=%d, thu lenh PowerShell don gian...)" % rc2)
            if err2.strip():
                p("STDERR EncodedCommand: " + che(err2.strip())[:300])
            out2 = ""
            for lenh in LENH_DU_PHONG:
                rc3, out3, err3 = chay_ssh(alias, lenh, timeout=60)
                out2 += out3
                if err3.strip():
                    out2 += "\nSTDERR: " + err3.strip()[:300] + "\n"
            err2 = ""
        p(che(out2.strip()) if out2.strip() else "(khong co output)")
        if err2.strip():
            p("STDERR: " + che(err2.strip())[:500])
        da_kiem += 1
        if da_kiem >= 3:
            break

    if da_kiem == 0:
        p("KET LUAN: co alias nhung khong alias nao dang nhap duoc bang chia khoa san co "
          "(BatchMode). Co the chia khoa co passphrase, hoac Claude dung mat khau. "
          "Khong thu mat khau. Can user chon: cap public key cho Muse, hoac cho thong tin "
          "IP/username/port de tinh tiep.")
    else:
        p("KET LUAN: da kiem tra %d may qua SSH, chi doc, khong thay doi gi tren VPS." % da_kiem)

if __name__ == "__main__":
    main()
    txt = "\n".join(dong)
    def ghi_file_repo(path_repo, noi_dung, message):
        import requests
        cfg = json.load(open(os.path.join(BASE, "config.json"), encoding="utf-8"))
        h = {"Authorization": "Bearer " + cfg.get("github_token", ""),
             "Accept": "application/vnd.github+json"}
        url = "https://api.github.com/repos/taoduykhanh/mini-agent-hop-thu/contents/" + path_repo
        r = requests.get(url + "?ref=main", headers=h, timeout=20)
        payload = {"message": message, "branch": "main",
                   "content": base64.b64encode(noi_dung.encode("utf-8")).decode()}
        if r.status_code == 200:
            payload["sha"] = r.json()["sha"]
        r2 = requests.put(url, headers=h, json=payload, timeout=30)
        if r2.status_code not in (200, 201):
            raise RuntimeError("ghi repo loi %s" % r2.status_code)
    try:
        ghi_file_repo("ket_qua/t042_bao_cao.txt", txt, "t042 bao cao kiem tra VPS qua SSH")
        print("XONG t042: da tai bao cao ket_qua/t042_bao_cao.txt", flush=True)
    except Exception as e:
        print("XONG t042: bao cao chi co trong stdout (tai file loi: %r)" % e, flush=True)
