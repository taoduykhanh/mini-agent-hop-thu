# -*- coding: utf-8 -*-
"""t046: tu PC SSH sang VPS do RAM kha dung/commit + thu muc nao an o C: (chi doc). (dung cau hinh/chia khoa SSH san co tren PC, nhu Claude truoc day)
va kiem tra CHI DOC: o dia con bao nhieu, RAM tong/trong, top tien trinh an RAM, uptime.
KHONG sua gi tren VPS, KHONG mo RDP, KHONG in IP/hostname/username/mat khau/private key
(repo hop thu la public nen bao cao phai che het thong tin nhay cam).
Bao cao: stdout (runner ghi ket_qua/t046.json) + tu tai ket_qua/t046_bao_cao.txt."""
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
    txt = re.sub(r"(?i)(password|pwd)\s*=\s*[^;\s]+", r"\1=***", txt)
    txt = re.sub(r"'(?:[^']|'')*'", "'?'", txt)
    txt = re.sub(r"\b\d{7,}\b", "<so>", txt)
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
    ("DICH VU / TIEN TRINH / CONG DB", r"""
$ErrorActionPreference = 'SilentlyContinue'
Get-Service | Where-Object { $_.Name -match 'postgres|mssql|sql' -or $_.DisplayName -match 'PostgreSQL|SQL Server' } |
    ForEach-Object { 'Service: {0} | {1} | StartType: {2}' -f $_.Name, $_.Status, $_.StartType }
Get-CimInstance Win32_Process -Filter "Name='postgres.exe' OR Name='sqlservr.exe'" |
    Select-Object -First 6 | ForEach-Object {
        $cl = $_.CommandLine
        if ($cl -and $cl.Length -gt 300) { $cl = $cl.Substring(0, 300) }
        '{0} PID {1}: {2}' -f $_.Name, $_.ProcessId, $cl
    }
Get-NetTCPConnection -State Listen |
    Where-Object { $_.LocalPort -in @(5432, 1433, 1434) } | ForEach-Object {
        $ten = (Get-Process -Id $_.OwningProcess).ProcessName
        'Nghe cong {0} boi {1} (PID {2})' -f $_.LocalPort, $ten, $_.OwningProcess
    }
exit 0
""", 120),
    ("POSTGRES: KET NOI THU + SLOW QUERY / KHOA", r"""
$ErrorActionPreference = 'SilentlyContinue'
$env:PGCONNECT_TIMEOUT = '5'
$psql = Get-ChildItem 'C:\Program Files\PostgreSQL\*\bin\psql.exe' |
    Sort-Object FullName -Descending | Select-Object -First 1
if (-not $psql) { Write-Output 'Khong tim thay psql.exe'; exit 0 }
'psql: {0}' -f $psql.FullName
$proc = Get-CimInstance Win32_Process -Filter "Name='postgres.exe'" |
    Where-Object { $_.CommandLine -match '-D' } | Select-Object -First 1
$dataDir = $null
if ($proc -and $proc.CommandLine -match '-D\s+"([^"]+)"') { $dataDir = $Matches[1] }
elseif ($proc -and $proc.CommandLine -match '-D\s+(\S+)') { $dataDir = $Matches[1] }
'Data dir: {0}' -f $dataDir
function Chay-Psql($db, $sql) {
    $out = & $psql.FullName -h 127.0.0.1 -U postgres -w -d $db -t -A -F ' | ' -c $sql 2>&1
    return @($LASTEXITCODE, ($out -join "`n"))
}
$rc, $out = Chay-Psql 'postgres' 'select version();'
if ($rc -ne 0) {
    'Khong ket noi duoc bang user postgres khong mat khau (rc={0}):' -f $rc
    Write-Output ($out.Substring(0, [math]::Min(500, $out.Length)))
    if ($dataDir) {
        $hba = Join-Path $dataDir 'pg_hba.conf'
        if (Test-Path $hba) {
            Write-Output '-- pg_hba.conf (dong hieu luc) --'
            Get-Content $hba | Where-Object { $_ -match '\S' -and $_ -notmatch '^\s*#' } |
                Select-Object -First 15
        }
    }
} else {
    Write-Output $out
    Write-Output '-- Cau hinh quan trong --'
    $rc, $out = Chay-Psql 'postgres' "select name, setting, coalesce(unit,'') from pg_settings where name in ('shared_buffers','work_mem','maintenance_work_mem','effective_cache_size','max_connections','log_min_duration_statement','checkpoint_timeout','max_wal_size','autovacuum','random_page_cost') order by name;"
    Write-Output $out
    Write-Output '-- Database theo dung luong --'
    $rc, $out = Chay-Psql 'postgres' "select datname, pg_size_pretty(pg_database_size(datname)) from pg_database where not datistemplate order by pg_database_size(datname) desc;"
    Write-Output $out
    $dbLonNhat = ($out -split "`n")[0].Split('|')[0].Trim()
    Write-Output '-- Phien dang chay theo trang thai/cho --'
    $rc, $out = Chay-Psql 'postgres' "select coalesce(state,'?'), coalesce(wait_event_type,'-'), coalesce(wait_event,'-'), count(*) from pg_stat_activity group by 1,2,3 order by 4 desc;"
    Write-Output $out
    Write-Output '-- Query dang chay tren 2 giay --'
    $rc, $out = Chay-Psql 'postgres' "select pid, datname, state, coalesce(wait_event_type,'-'), coalesce(wait_event,'-'), round(extract(epoch from now()-query_start)) as giay, left(query,160) from pg_stat_activity where state <> 'idle' and query_start < now() - interval '2 seconds' order by query_start limit 20;"
    Write-Output $out
    Write-Output '-- Khoa cho nhau hien tai --'
    $rc, $out = Chay-Psql 'postgres' "select blocked.pid, blocking.pid, blocked.datname, left(blocked.query,120), left(blocking.query,120) from pg_stat_activity blocked join pg_stat_activity blocking on blocking.pid = any(pg_blocking_pids(blocked.pid));"
    if ($out.Trim()) { Write-Output $out } else { Write-Output '(khong co khoa cho nhau luc do)' }
    Write-Output '-- pg_stat_statements (db postgres) --'
    $rc, $out = Chay-Psql 'postgres' "select calls, round(total_exec_time) as tong_ms, round(mean_exec_time) as tb_ms, rows, left(query,160) from pg_stat_statements order by total_exec_time desc limit 15;"
    if ($rc -ne 0) {
        $rc, $out = Chay-Psql 'postgres' "select calls, round(total_time) as tong_ms, round(mean_time) as tb_ms, rows, left(query,160) from pg_stat_statements order by total_time desc limit 15;"
    }
    if ($rc -ne 0) { Write-Output '(chua co pg_stat_statements hoac khong doc duoc)' }
    else { Write-Output $out }
    if ($dbLonNhat) {
        '== Database lon nhat: {0} ==' -f $dbLonNhat
        Write-Output '-- Bang lon nhat --'
        $rc, $out = Chay-Psql $dbLonNhat "select relname, pg_size_pretty(pg_total_relation_size(relid)), n_live_tup, n_dead_tup, seq_scan, idx_scan, coalesce(to_char(last_autovacuum,'YYYY-MM-DD HH24:MI'),'-'), coalesce(to_char(last_autoanalyze,'YYYY-MM-DD HH24:MI'),'-') from pg_stat_user_tables order by pg_total_relation_size(relid) desc limit 15;"
        Write-Output $out
        Write-Output '-- Bang quet toan bo nhieu nhat (seq_scan) --'
        $rc, $out = Chay-Psql $dbLonNhat "select relname, seq_scan, seq_tup_read, idx_scan, n_live_tup from pg_stat_user_tables where seq_scan > 0 order by seq_tup_read desc limit 10;"
        Write-Output $out
    }
}
if ($dataDir) {
    $logDir = Join-Path $dataDir 'log'
    if (Test-Path $logDir) {
        Write-Output '-- Log Postgres gan nhat --'
        $logs = Get-ChildItem $logDir -File | Sort-Object LastWriteTime -Descending | Select-Object -First 5
        $logs | ForEach-Object { '{0}: {1} MB, sua {2}' -f $_.Name, [math]::Round($_.Length/1MB,1), $_.LastWriteTime }
        $ganDay = $logs | Where-Object { $_.LastWriteTime -gt (Get-Date).AddDays(-3) }
        $durations = New-Object System.Collections.ArrayList
        $dongCham = New-Object System.Collections.ArrayList
        $soKhoa = 0
        foreach ($f in $ganDay) {
            foreach ($dong in [IO.File]::ReadLines($f.FullName)) {
                if ($dong -match 'duration: ([\d.]+) ms') {
                    $ms = [double]$Matches[1]
                    [void]$durations.Add($ms)
                    if ($ms -ge 1000) {
                        [void]$dongCham.Add([PSCustomObject]@{ Ms = $ms; Dong = $dong })
                    }
                }
                if ($dong -match 'still waiting for|deadlock detected') { $soKhoa++ }
            }
        }
        'So dong duration trong log 3 ngay: {0}; tren 1 giay: {1}; dong cho khoa/deadlock: {2}' -f `
            $durations.Count, $dongCham.Count, $soKhoa
        if ($durations.Count -eq 0) {
            Write-Output '(Log khong ghi duration: log_min_duration_statement dang tat hoac chua co query cham nao duoc ghi)'
        } else {
            'Duration max: {0} ms' -f [math]::Round(($durations | Measure-Object -Maximum).Maximum)
            $dongCham | Sort-Object Ms -Descending | Select-Object -First 10 | ForEach-Object {
                $d = $_.Dong
                if ($d.Length -gt 220) { $d = $d.Substring(0, 220) }
                Write-Output $d
            }
        }
    }
}
exit 0
""", 600),
    ("SQL SERVER: KET NOI THU + WAIT / KHOA / QUERY CHAM", r"""
$ErrorActionPreference = 'SilentlyContinue'
$sqlcmd = Get-Command sqlcmd | Select-Object -First 1
if (-not $sqlcmd) {
    $f = Get-ChildItem 'C:\Program Files\Microsoft SQL Server\*\Tools\Binn\SQLCMD.EXE' |
        Sort-Object FullName -Descending | Select-Object -First 1
    if ($f) { $sqlcmd = $f.FullName }
}
if (-not $sqlcmd) { Write-Output 'Khong tim thay sqlcmd'; exit 0 }
'sqlcmd: {0}' -f $sqlcmd
function Chay-Sql($sql) {
    $out = & $sqlcmd -S localhost -E -l 5 -h -1 -W -s ' | ' -Q "SET NOCOUNT ON; $sql" 2>&1
    return @($LASTEXITCODE, ($out -join "`n"))
}
$rc, $out = Chay-Sql "SELECT @@VERSION;"
if ($rc -ne 0) {
    'Khong ket noi SQL Server bang Windows auth (rc={0}):' -f $rc
    Write-Output ($out.Substring(0, [math]::Min(500, $out.Length)))
    exit 0
}
Write-Output ($out.Substring(0, [math]::Min(200, $out.Length)))
Write-Output '-- Database theo dung luong --'
$rc, $out = Chay-Sql "SELECT DB_NAME(database_id), CAST(SUM(size)*8/1024 AS VARCHAR)+' MB' FROM sys.master_files GROUP BY database_id ORDER BY SUM(size) DESC;"
Write-Output $out
Write-Output '-- Wait stats cao nhat (tu luc khoi dong) --'
$rc, $out = Chay-Sql "SELECT TOP 15 wait_type, waiting_tasks_count, wait_time_ms, signal_wait_time_ms FROM sys.dm_os_wait_stats WHERE wait_type NOT LIKE 'SLEEP%' AND wait_type NOT IN ('BROKER_TASK_STOP','CLR_AUTO_EVENT','DISPATCHER_QUEUE_SEMAPHORE','FT_IFTS_SCHEDULER_IDLE_WAIT','HADR_FILESTREAM_IOMGR_IOCOMPLETION','HADR_WORK_QUEUE','LAZYWRITER_SLEEP','LOGMGR_QUEUE','ONDEMAND_TASK_QUEUE','REQUEST_FOR_DEADLOCK_SEARCH','RESOURCE_QUEUE','SERVER_IDLE_CHECK','SLEEP_SYSTEMTASK','SQLTRACE_BUFFER_FLUSH','WAITFOR','XE_DISPATCHER_JOIN','XE_DISPATCHER_WAIT','XE_TIMER_EVENT','BROKER_EVENTHANDLER','CHECKPOINT_QUEUE','DBMIRROR_EVENTS_QUEUE','SQLTRACE_INCREMENTAL_FLUSH_SLEEP','WAIT_XTP_HOST_WAIT','WAIT_XTP_OFFLINE_CKPT_NEW_LOG') ORDER BY wait_time_ms DESC;"
Write-Output $out
Write-Output '-- Khoa cho nhau hien tai --'
$rc, $out = Chay-Sql "SELECT session_id, blocking_session_id, wait_type, wait_time, DB_NAME(database_id) FROM sys.dm_exec_requests WHERE blocking_session_id <> 0;"
if ($out.Trim()) { Write-Output $out } else { Write-Output '(khong co khoa cho nhau luc do)' }
Write-Output '-- Query cham nhat theo thoi gian trung binh (plan cache) --'
$rc, $out = Chay-Sql "SELECT TOP 15 qs.execution_count, qs.total_elapsed_time/1000 AS tong_ms, (qs.total_elapsed_time/qs.execution_count)/1000 AS tb_ms, qs.total_logical_reads, SUBSTRING(st.text,1,160) FROM sys.dm_exec_query_stats qs CROSS APPLY sys.dm_exec_sql_text(qs.sql_handle) st WHERE qs.execution_count >= 5 ORDER BY tb_ms DESC;"
Write-Output $out
Write-Output '-- Query Store bat o database nao --'
$rc, $out = Chay-Sql "SELECT name, is_query_store_on FROM sys.databases;"
Write-Output $out
exit 0
""", 300),
    ("DUNG LUONG THU MUC DB", r"""
$ErrorActionPreference = 'SilentlyContinue'
function Do-ThuMuc($duong) {
    if (-not (Test-Path $duong)) { return $null }
    $out = robocopy $duong 'C:\__muse_khong_ton_tai__' /L /S /BYTES /NJH /NDL /NFL /XJ /R:0 /W:0
    foreach ($dong in $out) {
        if ($dong -match 'Bytes\s*:\s*([\d,]+)') {
            return [double]($Matches[1] -replace ',', '')
        }
    }
    return $null
}
foreach ($duong in @('C:\Program Files\PostgreSQL','C:\Program Files\Microsoft SQL Server',
                     'C:\Program Files (x86)\Microsoft SQL Server')) {
    $b = Do-ThuMuc $duong
    if ($b -ne $null) { '{0}: {1} GB' -f $duong, [math]::Round($b / 1GB, 2) }
}
Get-ChildItem 'C:\Program Files\Microsoft SQL Server\MSSQL*\MSSQL\DATA' -Directory |
    ForEach-Object {
        $b = Do-ThuMuc $_.FullName
        if ($b -ne $null) { '{0}: {1} GB' -f $_.FullName, [math]::Round($b / 1GB, 2) }
    }
exit 0
""", 300),
]

def main():
    p("Bao cao t046 luc %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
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
        ghi_file_repo("ket_qua/t046_bao_cao.txt", txt, "t046 bao cao kiem tra VPS qua SSH")
        print("XONG t046: da tai bao cao ket_qua/t046_bao_cao.txt", flush=True)
    except Exception as e:
        print("XONG t046: bao cao chi co trong stdout (tai file loi: %r)" % e, flush=True)
