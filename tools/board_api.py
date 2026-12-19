# -*- coding: utf-8 -*-
"""AGENT_SPACE HTTP board API — 任何 AI（Meta Muse / Antigravity / 其他）都可以讀寫共用看板。
啟動: python board_api.py
Auth: header X-Space-Token: <token>  或  ?token=<token>
"""
import json, os, datetime, secrets
from flask import Flask, request, jsonify, abort

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOARD = os.path.join(ROOT, "board.json")
FEED_DIR = os.path.join(ROOT, "feed")
ART = os.path.join(ROOT, "artifacts")
TOKEN_FILE = os.path.join(ROOT, ".token")
os.makedirs(FEED_DIR, exist_ok=True); os.makedirs(ART, exist_ok=True)

if not os.path.exists(TOKEN_FILE):
    open(TOKEN_FILE, "w").write(secrets.token_urlsafe(24))
TOKEN = open(TOKEN_FILE).read().strip()
ICON = {"doing": "🔄", "done": "✅", "blocked": "⛔", "idle": "⚪"}

app = Flask(__name__)


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def load():
    if not os.path.exists(BOARD):
        return {"updated": now(), "agents": {}, "tasks": []}
    return json.load(open(BOARD, encoding="utf-8"))


def save(d):
    d["updated"] = now()
    json.dump(d, open(BOARD, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def auth():
    t = request.headers.get("X-Space-Token") or request.args.get("token")
    if t != TOKEN:
        abort(403, "bad token")


@app.route("/health")
def health():
    return {"ok": True, "time": now()}


@app.route("/board")
def board():
    return jsonify(load())


@app.route("/agents/<name>")
def agent(name):
    return jsonify(load()["agents"].get(name, {}))


@app.route("/feed")
def feed():
    files = sorted(os.listdir(FEED_DIR))
    n = int(request.args.get("lines", 40))
    if not files:
        return {"lines": []}
    lines = open(os.path.join(FEED_DIR, files[-1]), encoding="utf-8").read().splitlines()
    return {"file": files[-1], "lines": lines[-n:]}


@app.route("/post", methods=["POST"])
def post():
    auth()
    data = request.get_json(force=True, silent=True) or {}
    name = (data.get("agent") or "").strip().lower()
    status = (data.get("status") or "").strip().lower()
    task = (data.get("task") or "").strip()
    note = data.get("note") or ""
    arts = data.get("artifacts") or ([data["artifact"]] if data.get("artifact") else [])
    if not name or status not in ICON or not task:
        return jsonify({"ok": False, "error": "need agent, status(doing|done|blocked|idle), task"}), 400
    d = load()
    ag = d["agents"].setdefault(name, {})
    ag.update({"status": status, "task": task, "note": note, "updated": now()})
    if arts:
        ag["artifacts"] = arts
    if status != "idle":
        d["tasks"].append({"ts": now(), "agent": name, "status": status, "task": task,
                           "note": note, "artifacts": arts})
        d["tasks"] = d["tasks"][-300:]
    save(d)
    p = os.path.join(FEED_DIR, datetime.date.today().isoformat() + ".md")
    with open(p, "a", encoding="utf-8") as f:
        f.write(f"- {now()} {ICON[status]} **{name}**｜{task}｜{status}" +
                (f"｜{note}" if note else "") + (f"｜artifact: {arts}" if arts else "") + "\n")
    return jsonify({"ok": True, "agent": name})


@app.route("/", methods=["GET"])
def index():
    d = load()
    out = [f"# AGENT_SPACE board（updated {d.get('updated')}）\n"]
    for n, a in d.get("agents", {}).items():
        out.append(f"{ICON.get(a.get('status'),'')} **{n}** [{a.get('status')}] {a.get('task','')} ({a.get('updated')})")
        if a.get("note"):
            out.append(f"   - {a['note']}")
    return "\n".join(out), 200, {"Content-Type": "text/plain; charset=utf-8"}


@app.route("/office")
@app.route("/office.html")
def office():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "office.html")
    if not os.path.exists(p):
        return "(office.html missing)", 404
    return open(p, encoding="utf-8").read(), 200, {"Content-Type": "text/html; charset=utf-8"}


if __name__ == "__main__":
    print("token:", TOKEN)
    app.run(host="0.0.0.0", port=8711, threaded=True)
