# -*- coding: utf-8 -*-
"""讀取 AGENT_SPACE 真實資料，砌成「同事館」/office/api/snapshot。

設計約束：
- 只讀 board.json、feed/*.md、roster.json，以及本機幾個服務健康端點。
- 永遠唔會讀／輸出 .token 或任何 secrets。
- 狀態過期（例如昨日嘅 doing）會變成 stale，唔會扮同事仍然做緊嘢。
"""
from __future__ import annotations

import concurrent.futures
import datetime as _dt
import json
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

STATUSES = ("doing", "done", "blocked", "idle")
STATE_LABELS = {
    "doing": "當值中",
    "done": "已交更",
    "blocked": "要幫手",
    "idle": "待命中",
    "stale": "等緊更新",
    "unlinked": "未報到",
    "pending": "等待接線",
}
FRESH_LIMITS = {
    "doing": 3 * 60 * 60,
    "blocked": 3 * 60 * 60,
    "done": 24 * 60 * 60,
    "idle": 24 * 60 * 60,
}

_FEED_RE = re.compile(
    r"^- (?P<ts>\S+)\s+.+?\s+\*\*(?P<agent>[^*]+)\*\*｜(?P<task>.*?)｜(?P<status>doing|done|blocked|idle)(?:｜(?P<rest>.*))?$"
)
_URL_RE = re.compile(r"^https?://", re.I)
_STOP_WORDS = {
    "doing", "done", "blocked", "idle", "task", "with", "from", "that", "this", "note",
    "code", "file", "files", "http", "https", "html", "true", "false",
}

_health_lock = threading.Lock()
_health_cache: dict[str, Any] = {"at": 0.0, "systems": []}
HEALTH_TTL = 5.0


def _now() -> _dt.datetime:
    return _dt.datetime.now().astimezone()


def _iso(dt: _dt.datetime) -> str:
    return dt.astimezone().isoformat(timespec="seconds")


def _parse_ts(value: Any) -> _dt.datetime | None:
    if not value:
        return None
    s = str(value).strip()
    if not s:
        return None
    try:
        dt = _dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=_now().tzinfo)
        return dt
    except (ValueError, TypeError):
        return None


def _short_url(url: str) -> str:
    try:
        parsed = urllib.parse.urlparse(url)
        host = parsed.netloc.replace("www.", "")
        path = parsed.path.rstrip("/")
        label = host + path
        return label if len(label) <= 44 else label[:41] + "…"
    except Exception:
        return url[:44]


def _artifact_info(raw: Any) -> dict[str, Any]:
    s = str(raw or "").strip()
    if not s:
        return {"label": "(空白)", "kind": "other", "href": None, "path": s}
    if _URL_RE.match(s):
        return {"label": _short_url(s), "kind": "link", "href": s, "path": s}
    local = s
    try:
        norm = os.path.normpath(s)
        if os.path.isdir(norm):
            kind = "folder"
        elif os.path.isfile(norm):
            kind = "file"
        elif os.path.exists(norm):
            kind = "file"
        else:
            kind = "missing"
    except (OSError, ValueError):
        kind = "unknown"
    label = os.path.basename(local.rstrip("/\\")) or local
    return {"label": label, "kind": kind, "href": None, "path": local}


def _normalise_artifacts(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def _resolve_state(meta: dict[str, Any], report: dict[str, Any], now_ts: float) -> dict[str, Any]:
    """Return raw status + honest display state. Never invents activity."""
    raw_status = str(report.get("status") or "").strip().lower()
    if raw_status not in STATUSES:
        raw_status = "idle"
    task = str(report.get("task") or "").strip()
    note = str(report.get("note") or "").strip()
    updated = report.get("updated")
    parsed = _parse_ts(updated)
    age = int(max(0, now_ts - parsed.timestamp())) if parsed else None
    has_report = bool(report and report.get("status") in STATUSES and updated and task)

    fresh = False
    if not has_report:
        state = "unlinked"
        fresh = False
    elif meta.get("integration") == "pending" and raw_status == "idle":
        state = "pending"
        fresh = False
    else:
        limit = FRESH_LIMITS.get(raw_status, 0)
        fresh = age is not None and age <= limit
        state = raw_status if fresh else "stale"

    return {
        "hasReport": has_report,
        "status": raw_status,
        "state": state,
        "stateLabel": STATE_LABELS.get(state, state),
        "fresh": fresh,
        "ageSeconds": age,
        "updatedTs": parsed.timestamp() if parsed else None,
        "task": task,
        "note": note,
        "updated": updated if parsed else None,
    }


def _keywords(text: str) -> set[str]:
    low = text.lower()
    tokens = set(re.findall(r"v\d+|gate\s*\d+|\b[a-z][a-z0-9_-]{3,}\b", low))
    tokens = {t.replace(" ", "") for t in tokens if t not in _STOP_WORDS}
    for term in ("天氣", "吉祥物", "素材庫", "音訊", "音頻", "二維碼", "海報", "渲染", "研究", "渲染", "剪片", "成片"):
        if term in text:
            tokens.add(term)
    return tokens


def _build_links(agents: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_id = {a["id"]: a for a in agents}
    links: list[dict[str, Any]] = []

    for a in agents:
        target = a.get("reportsTo")
        if target and target in by_id:
            links.append({
                "from": a["id"],
                "to": target,
                "kind": "report",
                "active": bool(a.get("fresh") and a.get("state") in ("doing", "blocked")),
                "label": "匯報線",
            })

    candidates = [
        a for a in agents
        if a.get("fresh") and a.get("state") in ("doing", "blocked", "done")
    ]
    for i, a in enumerate(candidates):
        for b in candidates[i + 1:]:
            if a.get("reportsTo") == b["id"] or b.get("reportsTo") == a["id"]:
                # 匯報關係已經有 report 線；同一項目嘅協作另外亮一條更明顯嘅線。
                pass
            ta = (a.get("task") or "") + " " + (a.get("note") or "")
            tb = (b.get("task") or "") + " " + (b.get("note") or "")
            shared = sorted(_keywords(ta) & _keywords(tb))
            if shared and a.get("state") == "doing" and b.get("state") == "doing":
                links.append({
                    "from": a["id"],
                    "to": b["id"],
                    "kind": "collab",
                    "active": True,
                    "label": "協作中",
                    "shared": shared[:5],
                })
            elif shared and "doing" in (a.get("state"), b.get("state")):
                links.append({
                    "from": a["id"],
                    "to": b["id"],
                    "kind": "handoff",
                    "active": True,
                    "label": "交接中",
                    "shared": shared[:5],
                })
    return links


def _read_feed(root: str, limit: int = 28) -> list[dict[str, Any]]:
    feed_dir = os.path.join(root, "feed")
    if not os.path.isdir(feed_dir):
        return []
    try:
        names = sorted(
            n for n in os.listdir(feed_dir)
            if n.lower().endswith(".md") and os.path.isfile(os.path.join(feed_dir, n))
        )
    except OSError:
        return []
    rows: list[dict[str, Any]] = []
    for name in names[-4:]:
        path = os.path.join(feed_dir, name)
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()
        except OSError:
            continue
        for line in reversed(lines):
            m = _FEED_RE.match(line.strip())
            if not m:
                continue
            ts = m.group("ts")
            rows.append({
                "ts": ts,
                "tsValue": _parse_ts(ts).timestamp() if _parse_ts(ts) else 0,
                "agent": m.group("agent").strip().lower(),
                "task": m.group("task").strip(),
                "status": m.group("status"),
                "note": (m.group("rest") or "").strip(),
                "source": name,
            })
    rows.sort(key=lambda r: (r["tsValue"], r["ts"]), reverse=True)
    for r in rows:
        r.pop("tsValue", None)
    return rows[:limit]


def _probe_http(url: str, timeout: float = 0.85) -> tuple[int | None, bytes, str]:
    req = urllib.request.Request(url, headers={"User-Agent": "agent-office-probe/1.0", "Accept": "application/json,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read(65536), ""
    except urllib.error.HTTPError as e:
        try:
            body = e.read(65536)
        except Exception:
            body = b""
        return e.code, body, f"HTTP {e.code}"
    except Exception as e:
        return None, b"", type(e).__name__


def _probe_one(probe: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    online = False
    detail = "未啟動"
    try:
        if probe == "board":
            code, body, _ = _probe_http("http://127.0.0.1:8711/health")
            online = code == 200 and b'"ok"' in body and b"true" in body
            detail = "狀態同步中樞正常" if online else "看板未有回應"
        elif probe == "dsh":
            code, body, _ = _probe_http("http://127.0.0.1:3080/")
            online = code is not None and code < 500
            detail = "本機 DSH 已啟動 · 需要驗證" if code == 401 else ("本機 DSH 已啟動" if online else "本機 DSH 未啟動")
        elif probe == "agbridge":
            code, body, _ = _probe_http("http://127.0.0.1:9377/ping")
            online = code == 200 and b"ok" in body.lower()
            detail = "Telegram 橋接心跳正常" if online else "橋接未有回應"
        elif probe == "webagents":
            code, body, _ = _probe_http("http://127.0.0.1:9444/json/version")
            if code == 200:
                info = json.loads(body.decode("utf-8", "replace"))
                browser = str(info.get("Browser") or "Chrome")
                tabs = "?"
                code2, body2, _ = _probe_http("http://127.0.0.1:9444/json/list")
                if code2 == 200:
                    try:
                        tabs = str(len(json.loads(body2.decode("utf-8", "replace"))))
                    except Exception:
                        tabs = "?"
                online = True
                detail = f"{browser} · {tabs} 個分頁"
            else:
                detail = "AI Chrome 未啟動"
        elif probe == "ollama":
            code, body, _ = _probe_http("http://127.0.0.1:11434/api/tags")
            if code == 200:
                info = json.loads(body.decode("utf-8", "replace"))
                count = len(info.get("models") or [])
                online = True
                detail = f"{count} 個本地模型可用"
            else:
                detail = "本地模型服務未啟動"
        else:
            detail = "未知探針"
    except Exception:
        online = False
        detail = "狀態讀取失敗"
    return {"online": online, "detail": detail, "latencyMs": int((time.perf_counter() - t0) * 1000)}


def get_systems(roster_systems: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Probe all declared local systems concurrently, with a short TTL cache."""
    now = time.monotonic()
    with _health_lock:
        if _health_cache["systems"] and now - _health_cache["at"] < HEALTH_TTL:
            cached = {s["id"]: s for s in _health_cache["systems"]}
            return [{**s, **cached.get(s.get("id"), {})} for s in roster_systems]

    ids = [str(s.get("id") or "") for s in roster_systems]
    probes = {str(s.get("id") or ""): str(s.get("probe") or s.get("id") or "") for s in roster_systems}
    result: dict[str, dict[str, Any]] = {}
    if ids:
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(5, len(ids))) as pool:
            futs = {pool.submit(_probe_one, probes.get(i, i)): i for i in ids}
            for fut in concurrent.futures.as_completed(futs):
                ident = futs[fut]
                try:
                    result[ident] = fut.result()
                except Exception:
                    result[ident] = {"online": False, "detail": "狀態讀取失敗", "latencyMs": 0}
    systems = [{**s, **result.get(str(s.get("id") or ""), {"online": False, "detail": "未啟動", "latencyMs": 0})} for s in roster_systems]
    with _health_lock:
        _health_cache["at"] = time.monotonic()
        _health_cache["systems"] = systems
    return systems


def build_snapshot(root: str, office_dir: str, board: dict[str, Any] | None = None) -> dict[str, Any]:
    office_dir = office_dir or os.path.join(root, "tools", "office")
    roster_path = os.path.join(office_dir, "roster.json")
    try:
        with open(roster_path, encoding="utf-8") as f:
            roster = json.load(f)
    except Exception:
        roster = {"office": {"name": "同事館"}, "agents": [], "systems": []}

    if board is None:
        try:
            with open(os.path.join(root, "board.json"), encoding="utf-8") as f:
                board = json.load(f)
        except Exception:
            board = {}
    if not isinstance(board, dict):
        board = {}
    reports = board.get("agents") if isinstance(board.get("agents"), dict) else {}
    tasks = board.get("tasks") if isinstance(board.get("tasks"), list) else []
    now = _now()
    now_ts = now.timestamp()

    agents_out: list[dict[str, Any]] = []
    tasks_by_agent: dict[str, list[dict[str, Any]]] = {}
    for t in tasks:
        if not isinstance(t, dict):
            continue
        aid = str(t.get("agent") or "").strip().lower()
        if aid:
            tasks_by_agent.setdefault(aid, []).append(t)

    for meta in roster.get("agents", []):
        if not isinstance(meta, dict) or not meta.get("id"):
            continue
        aid = str(meta["id"]).lower()
        report = reports.get(aid) if isinstance(reports.get(aid), dict) else {}
        resolved = _resolve_state(meta, report, now_ts)
        artifacts = [_artifact_info(a) for a in _normalise_artifacts(report.get("artifacts"))]

        history_rows = tasks_by_agent.get(aid, [])
        history_sorted = sorted(
            history_rows,
            key=lambda t: (_parse_ts(t.get("ts")).timestamp() if _parse_ts(t.get("ts")) else 0),
            reverse=True,
        )[:5]
        history: list[dict[str, Any]] = []
        for h in history_sorted:
            history.append({
                "ts": h.get("ts"),
                "status": str(h.get("status") or "idle").lower(),
                "task": str(h.get("task") or ""),
                "note": str(h.get("note") or ""),
                "artifacts": [_artifact_info(a)["label"] for a in _normalise_artifacts(h.get("artifacts"))],
            })

        agent = dict(meta)
        agent.update(resolved)
        agent.update({
            "id": aid,
            "artifacts": artifacts,
            "artifactCount": len(artifacts),
            "history": history,
            "hasReport": resolved["hasReport"],
        })
        agents_out.append(agent)

    stats = {k: 0 for k in ("doing", "done", "blocked", "idle", "stale", "pending", "unlinked")}
    for a in agents_out:
        stats[a["state"]] = stats.get(a["state"], 0) + 1
    stats["total"] = len(agents_out)
    stats["needsUpdate"] = stats["stale"] + stats["pending"] + stats["unlinked"]

    feed = _read_feed(root)
    known = {a["id"] for a in agents_out}
    for row in feed:
        row["known"] = row["agent"] in known

    systems = get_systems(roster.get("systems", []))
    links = _build_links(agents_out)

    share_url = None
    try:
        with open(os.path.join(root, "tunnel_url.txt"), encoding="utf-8") as f:
            base = f.read().strip()
        if _URL_RE.match(base):
            share_url = base.rstrip("/") + "/office"
    except OSError:
        pass

    return {
        "version": 1,
        "generatedAt": _iso(now),
        "office": roster.get("office", {}),
        "agents": agents_out,
        "links": links,
        "stats": stats,
        "activity": feed,
        "systems": systems,
        "shareUrl": share_url,
        "meta": {
            "source": "AGENT_SPACE board.json + feed/*.md",
            "boardUpdated": board.get("updated"),
            "timezone": "Asia/Hong_Kong",
            "stateLabels": STATE_LABELS,
        },
    }
