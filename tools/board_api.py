# -*- coding: utf-8 -*-
"""AGENT_SPACE HTTP board API + 同事館 /office。

啟動（正式）: D:\\.hermes\\venv\\Scripts\\python.exe D:\\AGENT_SPACE\\tools\\board_api.py
本機開發: 設定 AGENT_SPACE_ROOT、AGENT_SPACE_OFFICE_DIR、AGENT_SPACE_PORT。
Auth: header X-Space-Token: <token> 或 ?token=<token>（只有寫入 /post 需要）
"""
from __future__ import annotations

import datetime
import json
import os
import re
import secrets
import tempfile
import threading
from flask import Flask, abort, jsonify, request, send_from_directory

from office_runtime import build_snapshot

ROOT = os.environ.get("AGENT_SPACE_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOARD = os.path.join(ROOT, "board.json")
FEED_DIR = os.path.join(ROOT, "feed")
ART = os.path.join(ROOT, "artifacts")
TOKEN_FILE = os.path.join(ROOT, ".token")
OFFICE_DIR = os.environ.get("AGENT_SPACE_OFFICE_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "office")
PORT = int(os.environ.get("AGENT_SPACE_PORT", "8711"))
os.makedirs(FEED_DIR, exist_ok=True)
os.makedirs(ART, exist_ok=True)

if not os.path.exists(TOKEN_FILE):
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        f.write(secrets.token_urlsafe(24))
with open(TOKEN_FILE, encoding="utf-8") as f:
    TOKEN = f.read().strip()

ICON = {"doing": "🔄", "done": "✅", "blocked": "⛔", "idle": "⚪"}
AGENT_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,47}$")
_LOCK = threading.RLock()

app = Flask(__name__)
try:
    app.json.ensure_ascii = False
except Exception:
    pass


def now() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def _empty_board() -> dict:
    return {"updated": now(), "agents": {}, "tasks": []}


def load() -> dict:
    with _LOCK:
        if not os.path.exists(BOARD):
            return _empty_board()
        try:
            with open(BOARD, encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                return _empty_board()
            return data
        except (OSError, ValueError):
            return _empty_board()


def save(d: dict) -> None:
    """原子寫入，避免多個 agent 同時 post 時 board.json 半寫爛。"""
    with _LOCK:
        d["updated"] = now()
        fd, tmp = tempfile.mkstemp(prefix=".board-", suffix=".tmp", dir=ROOT)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
                json.dump(d, f, ensure_ascii=False, indent=1)
                f.write("\n")
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, BOARD)
        finally:
            if os.path.exists(tmp):
                try:
                    os.remove(tmp)
                except OSError:
                    pass


def auth() -> None:
    t = request.headers.get("X-Space-Token") or request.args.get("token")
    if t != TOKEN:
        abort(403, "bad token")


def _safe_artifacts(data: dict) -> list[str]:
    arts = data.get("artifacts")
    if arts is None and data.get("artifact"):
        arts = [data["artifact"]]
    if isinstance(arts, str):
        arts = [x.strip() for x in arts.split(";") if x.strip()]
    if not isinstance(arts, list):
        return []
    return [str(x).strip() for x in arts if str(x).strip()][:24]


@app.after_request
def office_headers(response):
    if request.path.startswith("/office"):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        if not request.path.startswith("/office/assets/"):
            response.headers["Cache-Control"] = "no-store"
        if request.path in ("/office", "/office/", "/office.html"):
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
                "script-src 'self'; connect-src 'self'; font-src 'self'; base-uri 'none'; "
                "frame-ancestors 'none'; form-action 'none'"
            )
    return response


@app.route("/health")
def health():
    return jsonify({"ok": True, "time": now()})


@app.route("/board")
def board():
    return jsonify(load())


@app.route("/agents/<name>")
def agent(name):
    return jsonify(load().get("agents", {}).get(name, {}))


@app.route("/feed")
def feed():
    with _LOCK:
        files = sorted(n for n in os.listdir(FEED_DIR) if n.lower().endswith(".md"))
    n = max(1, min(int(request.args.get("lines", 40)), 200))
    if not files:
        return jsonify({"lines": []})
    with open(os.path.join(FEED_DIR, files[-1]), encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    return jsonify({"file": files[-1], "lines": lines[-n:]})


@app.route("/post", methods=["POST"])
def post():
    auth()
    data = request.get_json(force=True, silent=True) or {}
    name = str(data.get("agent") or "").strip().lower()
    status = str(data.get("status") or "").strip().lower()
    task = str(data.get("task") or "").strip()[:500]
    note = str(data.get("note") or "").strip()[:6000]
    arts = _safe_artifacts(data)
    if not AGENT_RE.match(name) or status not in ICON or not task:
        return jsonify({"ok": False, "error": "need valid agent, status(doing|done|blocked|idle), task"}), 400
    with _LOCK:
        d = load()
        if not isinstance(d.get("agents"), dict):
            d["agents"] = {}
        if not isinstance(d.get("tasks"), list):
            d["tasks"] = []
        ag = d["agents"].setdefault(name, {})
        if not isinstance(ag, dict):
            ag = {}
            d["agents"][name] = ag
        ag.update({"status": status, "task": task, "note": note, "updated": now()})
        if arts:
            ag["artifacts"] = arts
        if status != "idle":
            d["tasks"].append({
                "ts": now(), "agent": name, "status": status, "task": task,
                "note": note, "artifacts": arts,
            })
            d["tasks"] = d["tasks"][-300:]
        save(d)

        feed_path = os.path.join(FEED_DIR, datetime.date.today().isoformat() + ".md")
        new_file = not os.path.exists(feed_path)
        with open(feed_path, "a", encoding="utf-8", newline="\n") as f:
            if new_file:
                f.write(f"# {datetime.date.today().isoformat()} AGENT_SPACE feed\n\n")
            f.write(f"- {now()} {ICON[status]} **{name}**｜{task}｜{status}" +
                    (f"｜{note}" if note else "") + (f"｜artifact: {arts}" if arts else "") + "\n")
    return jsonify({"ok": True, "agent": name})


@app.route("/", methods=["GET"])
def index():
    d = load()
    out = [f"# AGENT_SPACE board（updated {d.get('updated')}）\n"]
    for n, a in (d.get("agents") or {}).items():
        if not isinstance(a, dict):
            continue
        out.append(f"{ICON.get(a.get('status'), '')} **{n}** [{a.get('status')}] {a.get('task', '')} ({a.get('updated')})")
        if a.get("note"):
            out.append(f"   - {a['note']}")
    return "\n".join(out), 200, {"Content-Type": "text/plain; charset=utf-8"}


# ── 同事館 /office ─────────────────────────────────────────────────────────
@app.route("/office")
@app.route("/office/")
@app.route("/office.html")
def office():
    if not os.path.isfile(os.path.join(OFFICE_DIR, "index.html")):
        return "(office index.html missing)", 404
    return send_from_directory(OFFICE_DIR, "index.html", max_age=0)


@app.route("/office/assets/<path:filename>")
def office_assets(filename):
    return send_from_directory(os.path.join(OFFICE_DIR, "assets"), filename, max_age=3600)


@app.route("/office/<path:filename>")
def office_static(filename):
    # 只准 serve 同事館自己嘅靜態檔，避免變成任意檔案下載端點。
    if filename not in ("office.css", "office.js", "roster.json"):
        abort(404)
    return send_from_directory(OFFICE_DIR, filename, max_age=0)


@app.route("/office/api/snapshot")
def office_snapshot():
    with _LOCK:
        data = load()
    return jsonify(build_snapshot(ROOT, OFFICE_DIR, data))


if __name__ == "__main__":
    print(f"board_api listening on http://127.0.0.1:{PORT} (token in {TOKEN_FILE})", flush=True)
    app.run(host="0.0.0.0", port=PORT, threaded=True)
