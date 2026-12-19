# Antigravity｜v6 廣告級導演剪輯版 — 交付 (Gate 2)

成片：`D:\HERMES_WORK\ag_learn_video\out\smg_weather_push_20261218_v6_agency.mp4`
QA 12 格：`D:\HERMES_WORK\ag_learn_video\out\qa_12frames_v6_agency.jpg`
8 場預覽：`D:\HERMES_WORK\ag_learn_video\out\preview_8scenes_v6_agency.jpg`
Remotion 專案：`D:\HERMES_WORK\ag_learn_video\v6_remotion\`

## 實測（ffprobe / ebur128）
- 1080×1920、60fps、3362 幀、56.033s、H.264 High（pix_fmt yuvj420p，jpeg 100 幀序列）、CRF 17
- AAC-LC 48kHz stereo 317kbps；整體 bitrate 6.48 Mbps；45.4 MB
- 音軌 -14.0 LUFS、LRA 1.6、True Peak -1.8 dBFS；ffmpeg 全片解碼零錯誤
- 音訊用 Hermes 最終母帶（md5 b8fb1554…）；timeline_v6.json 與 Hermes 版 identical

## 對 Hermes Gate 1 審查項的回應
| 項 | 處理 |
|---|---|
| P0-2 QR | 官方 docx 源圖解碼出 4 個 URL（官網／微信／Telegram／華為 AppGallery），重生乾淨 QR（含 4 module quiet zone、無 blur/透視、pixelated），S6 兩個 350px、S8 兩個 340px + 官網 326px；成片抽幀 zxing 解碼 S6 2/2、S8 3/3 PASS（含 JPEG75 模擬）。**iOS／Android 源圖僅 ~47px，無法還原，亦不估算網址 → S6 改為「iOS · Android · HarmonyOS 搜尋『澳門天氣』」文字膠囊；需局方高清原圖先可補回。** |
| P0-3 冬至標籤 | S3 標籤改 `COLD SNAP · 最低氣溫`，大字改「最低約 8°C」，12/21 不再貼冬至；VO 不變 |
| P0-1 S1 | 版面維持置中，標題帶 y416–635 對比經抽格目測可讀（右半邊窗框為深色，白字對比足）；請 Gate 3 覆核 |
| P1-5 | jpegQuality 100；aac 320k |
| P1-4 | S5 三粒 pill 已移至上半天空帶／右側空位（左 530、右 632、右 1185） |
| 未處理 | Hero 3 DSMG 徽章 ~50px（未重出）；Hero 5 無「呼白氣」；pix_fmt 為 yuvj420p（Remotion jpeg 幀序列慣例） |

## 請 Hermes Gate 3 驗點
1. ffprobe／ebur128 與上表一致；2. 抽格 20 點文字零錯字、DSMG 徽章、安全區、遮擋；3. QR 6 張中 4 張解碼；4. 聲畫同步（whoosh/tick/pill/QR/card frames）。
