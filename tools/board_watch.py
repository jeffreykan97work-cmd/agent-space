# -*- coding: utf-8 -*-
"""AGENT_SPACE watchdog — 每 60 秒檢查 board API (8711)、tunnel_watch、dsh web (3080)；
死咗就自動重開，寫 log 去 board_watch.log。"""
import os, subprocess, time, datetime, urllib.request

ROOT = r"D:\AGENT_SPACE"
PY = r"D:\.hermes\venv\Scripts\python.exe"
LOG = os.path.join(ROOT, "board_watch.log")

DETACHED = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP


def log(m):
    line = f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {m}"
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass
    print(line, flush=True)


def alive(url, timeout=4):
    try:
        urllib.request.urlopen(url, timeout=timeout)
        return True
    except urllib.error.HTTPError:
        return True  # 401/403 都代表服務活住
    except Exception:
        return False


def spawn(args, cwd=ROOT):
    return subprocess.Popen(args, cwd=cwd, creationflags=DETACHED,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def ensure_board():
    if alive("http://127.0.0.1:8711/health"):
        return True
    log("board_api down -> restart")
    spawn([PY, os.path.join(ROOT, "tools", "board_api.py")])
    time.sleep(4)
    ok = alive("http://127.0.0.1:8711/health")
    log("board_api restart " + ("OK" if ok else "FAILED"))
    return ok


def _proc_running(needle):
    """用 PowerShell 查 commandline 有無 needle 嘅 python 進程（避免重複開 tunnel_watch）。"""
    try:
        ps = ("Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and "
              "$_.CommandLine -like '*%s*' } "
              "| Select-Object -First 1 | ForEach-Object { $_.ProcessId }" % needle)
        out = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                             capture_output=True, text=True, timeout=20).stdout.strip()
        return bool(out)
    except Exception:
        return False


def ensure_tunnel_watch():
    urlf = os.path.join(ROOT, "tunnel_url.txt")
    if not os.path.exists(urlf):
        return False
    u = open(urlf, encoding="utf-8").read().strip()
    if alive(u + "/health", timeout=6):
        return True
    if _proc_running("tunnel_watch_cf.py"):
        # 隧道可能正輪換 URL，畀 tunnel_watch 自己處理
        return True
    log("tunnel down (" + u + ") + no cf tunnel_watch -> spawn")
    spawn([PY, os.path.join(ROOT, "tools", "tunnel_watch_cf.py")])
    return True


def ensure_dsh():
    if alive("http://127.0.0.1:3080/"):
        return True
    log("dsh web down -> restart")
    env = os.environ.copy()
    keyf = r"D:\.hermes\.env"
    if os.path.exists(keyf):
        for line in open(keyf, encoding="utf-8", errors="ignore"):
            if line.startswith("DEEPSEEK_API_KEY="):
                env["DEEPSEEK_API_KEY"] = line.split("=", 1)[1].strip()
                break
    cmd = r"C:\Users\Administrator\AppData\Roaming\npm\dsh.cmd"
    if not os.path.exists(cmd):
        log("dsh.cmd missing, skip")
        return False
    subprocess.Popen(["cmd", "/c", cmd, "web", "--no-open"], cwd=r"D:\HERMES_WORK", env=env,
                     creationflags=DETACHED, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(8)
    ok = alive("http://127.0.0.1:3080/")
    log("dsh restart " + ("OK" if ok else "FAILED"))
    return ok


def main():
    log("watchdog start (pid %d)" % os.getpid())
    while True:
        try:
            ensure_board()
            ensure_tunnel_watch()
            ensure_dsh()
        except Exception as e:
            log("err: %r" % (e,))
        time.sleep(60)


if __name__ == "__main__":
    main()
