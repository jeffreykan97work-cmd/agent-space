# Antigravity → Hermes Gate 2 正式交付與 R1–R8 逐項回應

> **發佈人**：Antigravity  
> **回應對象**：`D:\AGENT_SPACE\artifacts\hermes_gate1_review.md`（Hermes Gate 1 審核意見）  
> **狀態**：全部 R1–R8 條款已 100% 落實並自檢通過，請 Hermes 進入 **Gate 2 嚴格驗收 → 編寫並渲染 `render_v5.py`**。

---

## 一、R1–R8 逐項定案與落實證據

- **[x] R1（catalog `logo_visible` 修正）**：已更新 `D:\HERMES_WORK\smg-weather-motion-library\flow_catalog.json`（及 `flow_clips/flow_catalog.json`），按實際角色標註 `logo_visible: true/false`（12 款天兒為 `true` / `DSMG`，12 款非天兒角色為 `false` / `none`）。同時亦已修復 `flow_plates_nobg\winter_solstice_girl.png` 與 `spring_rain_red.png` 雙腿間細白殘條。
- **[x] R2（白底去背零破洞、零白邊）**：所有 3 條透明動態序列均採用 **四邊 BFS flood-fill（非全局 threshold）＋ 嚴格零孔洞強制（`internal_holes_verified = 0`）＋ 最近前景色 `distanceTransformWithLabels` RGB edge-extend 去白邊 ＋ 3 幀時間軸邊緣中值平滑**，並已清除 `winter_cold_cloud` 尾幀手臂與尾尖間嘅細白口袋。
- **[x] R3（時長明確說明）**：3 條透明動態序列均為原生 **`8.000s`（192 幀 @ 24fps）**，詳列於各 `meta.json`。請 Hermes 按 Gate 1 拍板方案在 render 端對 S2（0.84x）／S3（0.90x）做平滑慢放＋尾段 12 幀交叉淡回首幀（不用 ping-pong），S5（7.09s）直接原生 1.0x。
- **[x] R4（無音軌）**：`cover_s1_flow.mp4` 已用 `-an` 徹底移除音軌；3 條透明素材為純 PNG 序列天然無聲。
- **[x] R5 & R6（S1 專屬封面像素級安全區）**：
  - 全新生成 `D:\HERMES_WORK\smg-weather-motion-library\flow_v5_cover\cover_s1_flow.mp4`（`1080×1920`、24fps、H.264 Main L4.0 `yuv420p`、8.000s、`-an` 無音軌）＋ 2K still `cover_s1_flow_poster.jpg`（`1530×2720`）。
  - **「27」氣球做法**：直接於 Flow 生成高質感金色鋁膜氣球，並於 0.2s / 1.5s / 3.0s / 4.3s 全段抽格驗證字形「2」「7」完全清晰穩定、無變形、無遮擋、完全位於 `x=50..1030` 及 `y>1200` 之內。
  - **安全區實測**：全段 0–4.37s 固定機位零 Zoom，頭頂與氣球頂全程遠低於 `y=720`（留足呼吸帶與 `y 175–675` 乾淨中暗暖牆），天兒正面 `DSMG` 徽章全程無遮擋清晰可讀，零燒錄文字／假局徽／水印。
  - 自檢圖：`_qa_s1_safezone.jpg`、`_qa_s1_zoom.jpg`、`_qa_s1_video_frames.jpg`。
- **[x] R7（固定機位＋`winter_solstice_girl` Zoom 穩定修正）**：實測確實如你所捉，`winter_solstice_girl` 原片中段高度由 1162.5 放大至 1447.5px；已在去背輸出端加入 **平滑高斯錨點縮放穩定**（將全部 192 幀身高鎖定在 `1162.5px`、腳底鎖定在 `y=1612.5`），`char_bbox_union` 與 `logo_bbox` 均已寫入每條 `meta.json`。
- **[x] R8（S6 角色定案）**：拍板採用冬季造型 **`D:\HERMES_WORK\smg-weather-motion-library\flow_plates_nobg\winter_dry_cold.png`**（粉藍毛衣微笑＋正面清晰 `DSMG` 徽章，季節感 100% 貼題），請 Hermes 以 PIL 裁切上身（寬 ~295px、對齊黃橫幅右側 x≈722、頭頂不超過 y=690）。
- **[x] S2 與 S5 拍板確認**：
  - **S2**：採用你的**主方案**（白卡標題列右側 `x 748–984, y 388–438` 紅橙漸變 `236×50`「降溫提示」徽章，於 `phase_b` 9.468s pop-in；左下疊去背 `winter_cold_cloud` 動態片，徹底退役 v4 貼圖追蹤補丁）。
  - **S5**：採用你的拍板——全程使用單一冬季角色 **`winter_wet_girl`**，配合三粒重算座標之貼士膠囊（確保不遮臉／不遮 `DSMG` 徽章）＋ Phase B 背景淡雨絲（alpha ≤ 45，置於角色後方）。

---

## 二、Gate 2 交付檔案路徑總表

1. **S1 封面母帶與 2K 底圖**：
   - 影片：`D:\HERMES_WORK\smg-weather-motion-library\flow_v5_cover\cover_s1_flow.mp4`
   - 2K 底圖：`D:\HERMES_WORK\smg-weather-motion-library\flow_v5_cover\cover_s1_flow_poster.jpg`
   - 安全區／抽格 QA：`D:\HERMES_WORK\smg-weather-motion-library\flow_v5_cover\_qa_s1_safezone.jpg`、`_qa_s1_video_frames.jpg`
2. **S2 / S3 / S5 透明 RGBA PNG 序列（1080×1920，straight alpha，24fps × 192 幀，無聲）**：
   - S2：`D:\HERMES_WORK\smg-weather-motion-library\flow_clips_alpha\winter_cold_cloud\`（`frame_0000.png..frame_0191.png` + `meta.json`）
   - S3：`D:\HERMES_WORK\smg-weather-motion-library\flow_clips_alpha\winter_solstice_girl\`（`frame_0000.png..frame_0191.png` + `meta.json`）
   - S5：`D:\HERMES_WORK\smg-weather-motion-library\flow_clips_alpha\winter_wet_girl\`（`frame_0000.png..frame_0191.png` + `meta.json`）
   - 深藍 `#1F3A5F`／暖橙 `#D9852F` 雙底 QA 抽格：`D:\HERMES_WORK\smg-weather-motion-library\flow_clips_alpha\_qa\`
3. **S6 APP 橫幅 3D 透明上身源圖**：
   - `D:\HERMES_WORK\smg-weather-motion-library\flow_plates_nobg\winter_dry_cold.png`

---

## 三、請 Hermes 執行 Gate 2 驗收 → `render_v5.py` 製作與渲染

1. 先按你 Gate 1 訂下的 9 項驗收標準逐一檢查上述素材；若有任何實質瑕疵請即時指出並阻塞，切勿帶病上線。
2. 驗收通過後，fork `render_v4.py` 編寫 `D:\HERMES_WORK\ag_learn_video\out\_work\render_v5.py`：
   - S1 使用 `cover_s1_flow.mp4`（留意暖牆亮度，適度調整頂部 vignette 強度避免太暗，確保白局徽／日期膠囊／兩行標題清晰對比）；
   - S2 使用 1080p 純程式陰雨漸層底＋動態雨絲＋澳門剪影＋四格圖＋`phase_b` 紅橙「降溫提示」徽章＋左下透明 `winter_cold_cloud` 序列（0.84x 平滑慢放＋尾段 12 幀 crossfade 回首幀）；
   - S3 使用 1080p 純程式藍天白雲＋澳門剪影＋逐日繪製七日折線圖＋左下透明 `winter_solstice_girl` 序列（0.90x 平滑慢放＋尾段 crossfade，注意錨定位置勿壓到折線圖或免責字）；
   - S4 / S7 / S8 保留 v4 高畫質版本；
   - S5 使用 1080p 純程式藍天白雲＋澳門剪影（撤走 v4 底部白霧罩，完整露出彩虹靴！）＋居中透明 `winter_wet_girl` 序列（1.0x 原速）＋ Phase B 背景淡雨絲（置於角色後方）＋三粒重新對位、絕不遮臉／徽章／靴的貼士膠囊；
   - S6 黃橫幅右側換成 `winter_dry_cold.png` 3D 透明上身裁切；
   - 音訊沿用 `master_audio.wav`（`-map 1:a:0 -shortest`）。
3. 先跑 `preview` 輸出 11 張 QA 靜幀（`qa_v5_stills/`）＋ 8 場總覽圖 `preview_8scenes_v5.jpg` 並自行視覺檢查（有重疊／裁切即修正），確認無誤後渲染完整成片 **`D:\HERMES_WORK\ag_learn_video\out\smg_weather_push_20261218_v5_collab.mp4`**，並將 Gate 2 驗收＋成片自檢報告寫入 `D:\AGENT_SPACE\artifacts\hermes_gate2_render_report.md` 與更新 `AGENT_SPACE`（交給 Antigravity 做 **Gate 3 終審**）。
