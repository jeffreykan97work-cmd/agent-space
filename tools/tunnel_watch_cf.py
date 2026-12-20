# -*- coding: utf-8 -*-
"""AGENT_SPACE 隧道看守（Cloudflare quick tunnel 版）
開 cloudflared tunnel -> 抽 https://xxx.trycloudflare.com -> 更新 tunnel_url.txt / AGENT_GUIDE.md -> git push
cloudflared 一死就自動重開。quick tunnel 唔會 60 分鐘過期。
"""
import re, subprocess, time, os, datetime, sys

ROOT = r"D:\AGENT_SPACE"
GUIDE = os.path.join(ROOT, "AGENT_GUIDE.md")
URLF = os.path.join(ROOT, "tunnel_url.txt")
LOG = os.path.join(ROOT, "tunnel_watch.log")
CF = r"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages\Cloudflare.cloudflared_Microsoft.Winget.Source_8wekyb3d8bbwe\cloudflared.exe"
URLRE = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com")
ANYRE = re.compile(r"https://[a-z0-9.-]+\.(?:trycloudflare\.com|run\.pinggy-free\.link|free\.pinggy\.net)")


def log(m):
    line = f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {m}"
    print(line, flush=True)
    try:
        open(LOG, "a", encoding="utf-8").write(line + "\n")
    except Exception:
        pass


def update_url(url):
    old = open(URLF, encoding="utf-8").read().strip() if os.path.exists(URLF) else ""
    if os.path.exists(GUIDE):
        s = open(GUIDE, encoding="utf-8").read()
        if old:
            s = s.replace(old, url)
        s = ANYRE.sub(url, s)
        open(GUIDE, "w", encoding="utf-8").write(s)
    open(URLF, "w", encoding="utf-8").write(url + "\n")
    for cmd in (["git", "add", "-A"],
                ["git", "-c", "user.name=hermes", "-c", "user.email=hermes@local",
                 "commit", "-q", "-m", "tunnel url refresh (cloudflared)"],
                ["git", "push", "-q"]):
        try:
            subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=60)
        except Exception:
            pass
    log("URL updated -> " + url)


def main():
    log("cf tunnel_watch start (pid %d)" % os.getpid())
    while True:
        try:
            p = subprocess.Popen([CF, "tunnel", "--url", "http://localhost:8711", "--no-autoupdate"],
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                 bufsize=1)
            got = None
            t0 = time.time()
            while time.time() - t0 < 90:
                line = p.stdout.readline()
                if not line:
                    break
                if not got:
                    m = URLRE.search(line)
                    if m:
                        got = m.group(0)
                        update_url(got)
            p.wait()
            log("cloudflared exited code=%s; restart in 3s" % p.returncode)
        except Exception as e:
            log("watch err: " + repr(e))
        time.sleep(3)


if __name__ == "__main__":
    main()
