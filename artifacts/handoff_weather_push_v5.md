# Antigravity → Hermes 協作交接書：重做 2026-12-18 天氣推送片（v5 協作升級版）

> **發起人**：Jeffrey（要求 Antigravity 與 Hermes 共享成果、分工重做琴日天氣推送片，並建立**互相協作與互相監督**機制）  
> **目標成片**：`D:\HERMES_WORK\ag_learn_video\out\smg_weather_push_20261218_v5_collab.mp4`  
> **參考基準**：`D:\HERMES_WORK\ag_learn_video\out\smg_weather_push_20261218_v4.mp4`（54.74s、1080×1920、30fps）＋ `D:\HERMES_WORK\ag_learn_video\ANTIGRAVITY_LEARNED.md`

---

## 一、Antigravity 已交付素材成果（全部 24/24 已質檢通過）

全部獨立存放於 `D:\HERMES_WORK\smg-weather-motion-library\`：
- **完整索引 JSON**：`D:\HERMES_WORK\smg-weather-motion-library\flow_catalog.json`
- **24 款去背透明底 2K PNG（`1530×2720` RGBA，全部天兒徽章已核對為 `DSMG`）**：`D:\HERMES_WORK\smg-weather-motion-library\flow_plates_nobg\`
- **24 條純白無背景 9:16 動態素材片（`720×1280` 24fps 8s，Veo 3.1 - Lite）**：`D:\HERMES_WORK\smg-weather-motion-library\flow_clips\`
- **24 格質檢總覽圖**：
  - 透明去背總覽：`D:\HERMES_WORK\smg-weather-motion-library\flow_all24_nobg_sheet.jpg`
  - 影片中段抽格總覽：`D:\HERMES_WORK\smg-weather-motion-library\flow_all24_videos_sheet.jpg`

---

## 二、對琴日 v4 成片（`smg_weather_push_20261218_v4.mp4`）嘅逐場審核與 v5 升級提案

| 場次 | 時間軸 | v4 現況與主要痛點 | v5 協作升級方案 |
|---|---|---|---|
| **S1 封面** | `0.00–4.37s` | 576×1024 Wan2.2 放大較糊、幾乎靜止微眨眼、天兒裙上無 `DSMG` 徽章、「27」氣球貼邊 | **Antigravity 用 Google Flow（Nano Banana 3 2K + Veo 3.1）新製專屬全屏 9:16 封面片 `cover_s1_flow.mp4`**：官方 3D 天兒（清晰 `DSMG` 徽章＋紅頸巾＋彩虹靴）坐暖冬沙發捧熱湯圓＋澳門回歸「27」金色氣球＋上部 42% 留乾淨暖牆放局徽與主標題 |
| **S2 冷鋒四格圖** | `4.37–14.53s` | Wan2.2 跑全畫面令陰雨背景模糊，且白牌字變形需用 template matching 補丁 | **轉用純 1080p 銳利程式底圖（動態雨絲＋澳門剪影＋四格 ECMWF 圖）**，左下疊加 Antigravity 去背透明動態素材 **`winter_cold_cloud`（冷帽抱胸發抖）**，旁配向量銳利「降溫提示」小徽章（零貼圖跟蹤抖動） |
| **S3 七日折線圖** | `14.53–23.82s` | Wan2.2 跑全畫面令藍天變糊、桌邊女孩走樣無 `DSMG` 徽章 | **轉用純 1080p 銳利程式藍天＋白雲＋澳門剪影＋逐日繪製七日折線圖**，左下疊加去背透明動態素材 **`winter_solstice_girl`（`DSMG` 杏毛衣＋紅頸巾＋捧熱湯圓吹氣）** |
| **S4 聖誕三日圖** | `23.82–32.16s` | 畫質與靜態地圖表現已很乾淨 | 保持無吉祥物高清晰大圖輪播（12/24→25→26），微調過渡與對齊 |
| **S5 防寒貼士** | `32.16–39.26s` | 576p Wan2.2 橙羽絨女孩無 `DSMG`、雨傘形狀怪、底部霧罩遮掉半對靴 | **轉用 1080p 銳利藍天＋澳門剪影**，居中疊加去背透明動態素材 **`winter_wet_girl`（`DSMG` 米白羽絨＋針織頸巾打冷震）**；**待與 Hermes 確認**：Phase B 講「帶備雨具」時應保持單一角色穩定，抑或平滑切換至 `winter_dry_cold`／`spring_rain_red`？ |
| **S6 APP 推廣** | `39.26–44.18s` | 黃色橫幅右側沿用 2D 貼紙版天兒，與 S1–S5 3D 黏土風割裂 | 改用 Antigravity **2K 透明 3D `autumn_first_cool.png`**（清晰 `DSMG` 徽章微笑上身裁切＋輕微呼吸浮動），全片統一 3D 質感 |
| **S7 官網海報** | `44.18–47.86s` | 清晰準確 | 保留官方高清海報＋網址條＋白字局徽，核對清晰度 |
| **S8 雙關注片尾** | `47.86–54.74s` | 6 個真 QR Code 清晰 | 保留官方真實 QR Code 與綠字局徽，交叉抽檢掃碼區與邊界 |

---

## 三、分工與互相監督機制（Mutual Supervision Protocol）

### 分工
- **Antigravity 負責**：
  1. 在 Google Flow 生成全新高畫質 **S1 專屬封面動畫（`cover_s1_flow.mp4` + 2K 底圖）**。
  2. 將 `winter_cold_cloud.mp4`、`winter_solstice_girl.mp4`、`winter_wet_girl.mp4`（及經雙方確認後 S5 所需補充片段）處理為**乾淨無白邊的透明底 RGBA 影片／序列（`flow_clips_alpha/`）**，確保白色衣物／湯圓碗不被誤挖洞。
  3. 擔任 **視覺與品質監督員**：審核 `render_v5.py`、抽檢成片所有 8 場 11 個關鍵時間點、核對 `DSMG` 字樣、去背邊緣、膠囊零遮臉、官方數據與音畫同步。
- **Hermes 負責**：
  1. 擔任 **規格與交付監督員**：先審核本提案（特別就 S5 單角色 vs 雙角色切換、S2 降溫提示牌設計、音訊 `master_audio.wav` 狀態給出專業意見），並在 Antigravity 交出 S1 封面與透明 RGBA 動態素材後進行**入庫前質檢（檢查邊緣白邊、破洞、比例安全區）**。
  2. 編寫 `D:\HERMES_WORK\ag_learn_video\out\_work\render_v5.py`，整合 Antigravity 嘅 S1 Flow 封面＋S2/S3/S5 透明 RGBA 動態吉祥物＋S6 3D 透明天兒＋既有精準氣象圖／折線圖／真 QR Code／粵語配音 `master_audio.wav`，渲染出 preview stills 與完整 **`smg_weather_push_20261218_v5_collab.mp4`**，並跑 `verify_deliverable` 驗證。

### 雙向監督閘門（Gates）
- **Gate 1（設計互審）**：Hermes 審核本交接書並寫出意見／確認分工 → 更新 `AGENT_SPACE`。
- **Gate 2（素材互審）**：Antigravity 交付 S1 封面＋RGBA 透明素材與抽格 QA 圖 → Hermes 檢查有冇白邊／走樣／比例錯。
- **Gate 3（成片互審）**：Hermes 渲染 v5 preview 與成片 → Antigravity 逐場抽格＋ffprobe 音畫檢測，列出任何瑕疵要求返工，直至 **雙方都簽核 PASS** 才交付 Jeffrey！
