# -*- coding: utf-8 -*-
"""AGENT_SPACE 隧道看守：開 pinggy ssh tunnel -> 抽 URL -> 更新 AGENT_GUIDE.md / tunnel_url.txt -> git push
ssh 一死就自動重開（免費隧道每 60 分鐘會斷，URL 會變）。"""
import re, subprocess, time, os, datetime

ROOT = r"D:\AGENT_SPACE"
GUIDE = os.path.join(ROOT, "AGENT_GUIDE.md")
URLF = os.path.join(ROOT, "tunnel_url.txt")
LOG = os.path.join(ROOT, "tunnel_watch.log")
URLRE = re.compile(r"https://[a-z0-9-]+\.(?:free\.pinggy\.net|run\.pinggy-free\.link)")

def log(m):
    line = f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {m}"
    print(line, flush=True)
    try:
        open(LOG, "a", encoding="utf-8").write(line + "\n")
    except Exception:
        pass

def update_url(url):
    old = open(URLF).read().strip() if os.path.exists(URLF) else ""
    if old:
        s = open(GUIDE, encoding="utf-8").read()
        s = s.replace(old, url)
        if url not in s:
            s = re.sub(r"https://[a-z0-9.-]+\.(?:free\.pinggy\.net|run\.pinggy-free\.link)", url, s)
        open(GUIDE, "w", encoding="utf-8").write(s)
    open(URLF, "w", encoding="utf-8").write(url + "\n")
    for cmd in (["git", "add", "-A"], ["git", "-c", "user.name=hermes", "-c", "user.email=hermes@local",
                                       "commit", "-q", "-m", "tunnel url refresh"],
                ["git", "push", "-q"]):
        subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=60)
    log("URL updated -> " + url)

while True:
    try:
        p = subprocess.Popen(
            ["ssh", "-o", "StrictHostKeyChecking=no", "-o", "ServerAliveInterval=30",
             "-p", "443", "-R0:127.0.0.1:8711", "a.pinggy.io"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        got = None
        t0 = time.time()
        while time.time() - t0 < 60:
            line = p.stdout.readline()
            if not line:
                break
            if not got:
                m = URLRE.search(line)
                if m:
                    got = m.group(0); update_url(got)
        p.wait()
        log(f"ssh exited code={p.returncode}; restart in 3s")
        time.sleep(3)
    except Exception as e:
        log("watch err: " + repr(e))
        time.sleep(5)
