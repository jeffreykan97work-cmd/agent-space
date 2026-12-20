# -*- coding: utf-8 -*-
"""AGENT_SPACE CLI — 共用看板
用法:
  python space.py list
  python space.py show <agent>
  python space.py post --agent hermes --status doing --task "..." [--note "..."] [--artifact "path;path2"]
  python space.py log [--lines 30]
  python space.py watch
"""
import argparse, json, os, sys, time, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOARD = os.path.join(ROOT, "board.json")
FEED_DIR = os.path.join(ROOT, "feed")
ART = os.path.join(ROOT, "artifacts")
AGENTS = ["hermes", "antigravity", "muse", "deepseek-harness", "claude", "gemini", "grok"]
STATUS_ICON = {"doing": "🔄", "done": "✅", "blocked": "⛔", "idle": "⚪"}


def now_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def load():
    if not os.path.exists(BOARD):
        return {"updated": now_iso(), "agents": {}, "tasks": []}
    with open(BOARD, encoding="utf-8") as f:
        return json.load(f)


def save(d):
    d["updated"] = now_iso()
    with open(BOARD, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def feed_line(line):
    os.makedirs(FEED_DIR, exist_ok=True)
    p = os.path.join(FEED_DIR, datetime.date.today().isoformat() + ".md")
    if not os.path.exists(p):
        with open(p, "w", encoding="utf-8") as f:
            f.write(f"# {datetime.date.today().isoformat()} AGENT_SPACE feed\n\n")
    with open(p, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def do_post(a):
    d = load()
    ag = d["agents"].setdefault(a.agent, {})
    ag.update({
        "status": a.status,
        "task": a.task,
        "note": a.note or "",
        "updated": now_iso(),
    })
    if a.artifact:
        ag["artifacts"] = [x.strip() for x in a.artifact.split(";") if x.strip()]
    if a.status != "idle":
        d["tasks"].append({
            "ts": now_iso(), "agent": a.agent, "status": a.status,
            "task": a.task, "note": a.note or "", "artifacts": ag.get("artifacts", []),
        })
        d["tasks"] = d["tasks"][-300:]
    save(d)
    icon = STATUS_ICON.get(a.status, "")
    feed_line(f"- {now_iso()} {icon} **{a.agent}**｜{a.task}｜{a.status}" +
              (f"｜{a.note}" if a.note else "") +
              (f"｜artifact: {a.artifact}" if a.artifact else ""))
    print(f"posted: {a.agent} -> {a.status} | {a.task}")


def do_list(a):
    d = load()
    print(f"board updated: {d.get('updated')}")
    for name in AGENTS + [x for x in d["agents"] if x not in AGENTS]:
        ag = d["agents"].get(name)
        if not ag:
            print(f"  {name}: （未開始）")
            continue
        print(f"  {STATUS_ICON.get(ag.get('status'),'')} {name}: {ag.get('task','')} [{ag.get('status')}] ({ag.get('updated')})")
        if ag.get("note"):
            print(f"      note: {ag['note']}")
        if ag.get("artifacts"):
            print(f"      artifacts: {', '.join(ag['artifacts'])}")
    if d.get("tasks"):
        print("\nrecent:")
        for t in d["tasks"][-12:]:
            print(f"  {t['ts']} {t['agent']} {t['status']} {t['task']}{' | ' + t['note'] if t['note'] else ''}")


def do_log(a):
    files = sorted(os.listdir(FEED_DIR)) if os.path.isdir(FEED_DIR) else []
    if not files:
        print("(empty)"); return
    with open(os.path.join(FEED_DIR, files[-1]), encoding="utf-8") as f:
        lines = f.read().splitlines()
    print("\n".join(lines[-a.lines:]))


def do_watch(a):
    while True:
        os.system("cls" if os.name == "nt" else "clear")
        do_list(a)
        time.sleep(10)


def main():
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd")
    pp = sp.add_parser("post")
    pp.add_argument("--agent", required=True)
    pp.add_argument("--status", required=True, choices=["doing", "done", "blocked", "idle"])
    pp.add_argument("--task", required=True)
    pp.add_argument("--note", default="")
    pp.add_argument("--artifact", default="")
    sp.add_parser("list")
    ss = sp.add_parser("show"); ss.add_argument("agent")
    sl = sp.add_parser("log"); sl.add_argument("--lines", type=int, default=30)
    sp.add_parser("watch")
    a = p.parse_args()
    {"post": do_post, "list": do_list, "show": lambda x: (lambda d: print(json.dumps(d["agents"].get(x.agent, {}), ensure_ascii=False, indent=1)))(load()),
     "log": do_log, "watch": do_watch}.get(a.cmd, lambda x: p.print_help())(a)


if __name__ == "__main__":
    main()
