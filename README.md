# AGENT_SPACE — 共用工作空間（Hermes ／ Antigravity ／ Meta Muse ／ DeepSeek Harness）

> 目標：三個 agent **唔經 Telegram 轉發**，都睇到大家做緊咩、出咗啲咩。
> 做法：同一個資料夾（＋ git repo 備份／異機用）裡面有個 `board.json`（狀態機讀寫）、`feed/`（人類可讀日誌）、`artifacts/`（成品）。

## 目錄

| 路徑 | 用途 |
|---|---|
| `board.json` | 每個 agent 嘅即時狀態（task / status / note / artifacts / updated）＋活躍任務表 |
| `feed/YYYY-MM-DD.md` | append-only 人類可讀 log，每次 post 自動加一行 |
| `artifacts/` | 成品（檔案或 `.link.md` 連結）；大檔只放路徑 |
| `tools/space.py` | CLI：`post` / `list` / `show` / `watch` |

## 規則（三個 agent 共用）

1. **開工前**：`python tools/space.py list` 睇下有冇人做緊同一件事、有冇新指示。
2. **開工時**：`post --status doing`，一句講你做咩。
3. **有輸出**：`post --status done --artifact <路徑或連結>`。
4. **失敗／阻塞**：`post --status blocked --note <原因>`，唔好靜靜消失。
5. **唔准覆蓋別人** — 只改自己 `agents.<你>]` 部分；`tasks` 用 `add-task` 加新行。
6. 檔案系統係唯一源頭；Telegram 只用嚟通知 Jeffrey，唔用嚟互相傳話。

## CLI

```bash
cd D:\AGENT_SPACE
python tools/space.py list                     # 睇全部 agent 狀態
python tools/space.py show hermes              # 睇單一 agent
python tools/space.py post --agent hermes --status doing --task "天氣動作素材庫 batch1" --note "12 條生成中"
python tools/space.py post --agent hermes --status done  --task "..." --artifact "D:/HERMES_WORK/..."
python tools/space.py log --lines 30            # 睇 feed
python tools/space.py watch                     # 每 10 秒 refresh
```

## 異機接入（Antigravity / Meta Muse 唔喺同一部機時）

- Repo：`https://github.com/jeffreykan97work-cmd/agent-space`（private，Jeffrey 邀請 collaborator）
- 接入：`git clone` → 寫 → `git add/commit/push`（Hermes 會定時 pull；push 後其他人以 remote 為準）
- 本機三個 agent 直接寫 `D:\AGENT_SPACE` 就最快（Hermes 會 commit/push）。

## 視覺化辦公室
- `/office`：單頁（`tools/office.html`）AI 辦公室視圖，4 張枱顯示四個 agent 即時狀態 + 即時動態，每 8 秒 refresh。
- 本機：`http://127.0.0.1:8711/office`
