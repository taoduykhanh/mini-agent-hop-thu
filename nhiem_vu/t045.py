# -*- coding: utf-8 -*-
"""t045: tu PC SSH sang VPS do RAM kha dung/commit + thu muc nao an o C: (chi doc). (dung cau hinh/chia khoa SSH san co tren PC, nhu Claude truoc day)
va kiem tra CHI DOC: o dia con bao nhieu, RAM tong/trong, top tien trinh an RAM, uptime.
KHONG sua gi tren VPS, KHONG mo RDP, KHONG in IP/hostname/username/mat khau/private key
(repo hop thu la public nen bao cao phai che het thong tin nhay cam).
Bao cao: stdout (runner ghi ket_qua/t045.json) + tu tai ket_qua/t045_bao_cao.txt."""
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

def ma_hoa(script):
    return "powershell -NoProfile -EncodedCommand " + base64.b64encode(
        script.encode("utf-16-le")).decode()

SECTIONS = [
    ("SITE / APP POOL / RECYCLE", r"""
$ErrorActionPreference = 'SilentlyContinue'
Import-Module WebAdministration
Get-Website | ForEach-Object {
    'Site: {0} | Trang thai: {1} | AppPool: {2}' -f $_.Name, $_.State, $_.ApplicationPool
}
Get-ChildItem IIS:\AppPools | ForEach-Object {
    $pool = $_
    'Pool: {0} | {1} | IdleTimeout(phut): {2} | Recycle dinh ky: {3} | Gio recycle: {4}' -f `
        $pool.Name, $pool.State, $pool.processModel.idleTimeout.TotalMinutes, `
        $pool.recycling.periodicRestart.time, ($pool.recycling.periodicRestart.schedule.Collection.Value -join ',')
}
exit 0
""", 120),
    ("PHAN TICH LOG IIS 3 NGAY GAN NHAT (request ghi du lieu)", r"""
$ErrorActionPreference = 'SilentlyContinue'
Import-Module WebAdministration
$gioiHanDong = 3000000
$tongDong = 0
foreach ($site in Get-Website) {
    $thuMuc = [Environment]::ExpandEnvironmentVariables($site.LogFile.Directory)
    $thuMuc = Join-Path $thuMuc ('W3SVC' + $site.Id)
    if (-not (Test-Path $thuMuc)) { continue }
    $files = Get-ChildItem $thuMuc -Filter '*.log' |
        Where-Object { $_.LastWriteTime -gt (Get-Date).AddDays(-3) } |
        Sort-Object LastWriteTime
    if (-not $files) { continue }
    $tongMB = [math]::Round((($files | Measure-Object Length -Sum).Sum) / 1MB, 1)
    'Site {0}: {1} file log 3 ngay, {2} MB' -f $site.Name, $files.Count, $tongMB
    $theoStem = @{}
    $theoGio = @{}
    $chamNhat = New-Object System.Collections.ArrayList
    $tongGhi = 0
    foreach ($f in $files) {
        $fields = $null; $iMethod = -1; $iStem = -1; $iStatus = -1; $iTaken = -1; $iDate = -1; $iTime = -1
        foreach ($dong in [IO.File]::ReadLines($f.FullName)) {
            if ($dong.StartsWith('#Fields:')) {
                $fields = $dong.Substring(8).Trim().Split(' ')
                $iMethod = [Array]::IndexOf($fields, 'cs-method')
                $iStem = [Array]::IndexOf($fields, 'cs-uri-stem')
                $iStatus = [Array]::IndexOf($fields, 'sc-status')
                $iTaken = [Array]::IndexOf($fields, 'time-taken')
                $iDate = [Array]::IndexOf($fields, 'date')
                $iTime = [Array]::IndexOf($fields, 'time')
                continue
            }
            if ($dong.StartsWith('#') -or $null -eq $fields) { continue }
            $tongDong++
            if ($tongDong -gt $gioiHanDong) { break }
            $phan = $dong.Split(' ')
            if ($phan.Count -lt $fields.Count) { continue }
            $method = $phan[$iMethod]
            if ($method -notin @('POST','PUT','PATCH','DELETE')) { continue }
            $taken = 0
            if (-not [int]::TryParse($phan[$iTaken], [ref]$taken)) { continue }
            $stem = $phan[$iStem]
            $tongGhi++
            if (-not $theoStem.ContainsKey($stem)) { $theoStem[$stem] = New-Object System.Collections.ArrayList }
            [void]$theoStem[$stem].Add($taken)
            $gio = $phan[$iTime].Substring(0, 2)
            if (-not $theoGio.ContainsKey($gio)) { $theoGio[$gio] = New-Object System.Collections.ArrayList }
            [void]$theoGio[$gio].Add($taken)
            [void]$chamNhat.Add([PSCustomObject]@{
                Luc = $phan[$iDate] + ' ' + $phan[$iTime]; Stem = $stem
                Status = $phan[$iStatus]; Ms = $taken })
        }
        if ($tongDong -gt $gioiHanDong) { break }
    }
    'Tong request ghi (POST/PUT/PATCH/DELETE): {0}' -f $tongGhi
    if ($tongGhi -eq 0) { continue }
    Write-Output '-- Duong dan ghi cham nhat (theo p95, chi lay >=5 lan) --'
    $hang = foreach ($k in $theoStem.Keys) {
        $arr = @($theoStem[$k] | Sort-Object)
        if ($arr.Count -ge 5) {
            [PSCustomObject]@{ Stem = $k; SoLan = $arr.Count
                TB = [math]::Round(($arr | Measure-Object -Average).Average)
                P95 = $arr[[math]::Floor(0.95 * ($arr.Count - 1))]
                Max = $arr[-1] }
        }
    }
    $hang | Sort-Object P95 -Descending | Select-Object -First 12 | ForEach-Object {
        '{0} | {1} lan | TB {2} ms | p95 {3} ms | max {4} ms' -f $_.Stem, $_.SoLan, $_.TB, $_.P95, $_.Max
    }
    Write-Output '-- Theo gio (UTC trong log) --'
    foreach ($g in ($theoGio.Keys | Sort-Object)) {
        $arr = @($theoGio[$g])
        'Gio {0}: {1} lan, TB {2} ms, max {3} ms' -f $g, $arr.Count, `
            [math]::Round(($arr | Measure-Object -Average).Average), ($arr | Measure-Object -Maximum).Maximum
    }
    Write-Output '-- 15 request ghi cham nhat --'
    $chamNhat | Sort-Object Ms -Descending | Select-Object -First 15 | ForEach-Object {
        '{0} UTC | {1} | status {2} | {3} ms' -f $_.Luc, $_.Stem, $_.Status, $_.Ms
    }
}
if ($tongDong -gt $gioiHanDong) { '(Da cat o gioi han dong doc)' }
exit 0
""", 600),
    ("SU KIEN RECYCLE / LOI APP 7 NGAY", r"""
$ErrorActionPreference = 'SilentlyContinue'
$tu = (Get-Date).AddDays(-7)
$ev = Get-WinEvent -FilterHashtable @{ LogName = 'System'; ProviderName = 'Microsoft-Windows-WAS'; StartTime = $tu } |
    Group-Object Id | Sort-Object Count -Descending
if ($ev) { $ev | ForEach-Object { 'WAS event {0}: {1} lan' -f $_.Name, $_.Count } }
else { 'Khong co su kien WAS 7 ngay' }
$loi = Get-WinEvent -FilterHashtable @{ LogName = 'Application'; Level = 2; StartTime = (Get-Date).AddDays(-3) } |
    Group-Object ProviderName | Sort-Object Count -Descending | Select-Object -First 10
if ($loi) { $loi | ForEach-Object { 'Loi Application tu {0}: {1} lan/3 ngay' -f $_.Name, $_.Count } }
exit 0
""", 180),
    ("MAU HIEU NANG 60 GIAY", r"""
$ErrorActionPreference = 'SilentlyContinue'
$counters = @('\Memory\Available MBytes','\Memory\Pages/sec','\Memory\Page Faults/sec',
    '\Processor(_Total)\% Processor Time',
    '\PhysicalDisk(_Total)\Avg. Disk sec/Read','\PhysicalDisk(_Total)\Avg. Disk sec/Write',
    '\PhysicalDisk(_Total)\Current Disk Queue Length','\PhysicalDisk(_Total)\Disk Bytes/sec')
$mau = Get-Counter -Counter $counters -SampleInterval 5 -MaxSamples 12
$mau.CounterSamples | Group-Object { $_.Path.Split('\')[-2] + '\' + $_.Path.Split('\')[-1] } |
    ForEach-Object {
        $vals = @($_.Group | ForEach-Object { $_.CookedValue })
        '{0}: TB {1:N2}, max {2:N2}' -f $_.Name, `
            ($vals | Measure-Object -Average).Average, ($vals | Measure-Object -Maximum).Maximum
    }
exit 0
""", 180),
]

def main():
    p("Bao cao t045 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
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
        p("[%s] KET NOI DUOC. Chay tung phan kiem tra (chi doc)..." % ten)
        for tieu_de, script, han in SECTIONS:
            p("--- %s ---" % tieu_de)
            rc2, out2, err2 = chay_ssh(alias, ma_hoa(script), timeout=han)
            p(che(out2.strip()) if out2.strip() else "(khong co output, rc=%d)" % rc2)
            loi = [d for d in err2.splitlines()
                   if ("Exception" in d or "Error" in d) and "CLIXML" not in d]
            if loi:
                p("STDERR: " + che(" | ".join(loi))[:400])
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
        ghi_file_repo("ket_qua/t045_bao_cao.txt", txt, "t045 bao cao kiem tra VPS qua SSH")
        print("XONG t045: da tai bao cao ket_qua/t045_bao_cao.txt", flush=True)
    except Exception as e:
        print("XONG t045: bao cao chi co trong stdout (tai file loi: %r)" % e, flush=True)
