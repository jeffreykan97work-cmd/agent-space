# DSMG 2026-12-18 天氣推送片 — v6 廣告公司級導演剪輯版（Agency Director's Cut）總體藍圖

> **發起人**：Jeffrey 正式批准由 0 重構「廣告公司級數」版本  
> **協作雙方**：Antigravity（創意分鏡＋Google Flow 澳門實景微縮電影鏡頭＋Remotion 60fps 玻璃擬態動態設計）× Hermes（4 層電影級聲音設計／Foley／UI 微音效／−14 LUFS 混音母帶＋官方氣象數據與規格監督）  
> **目標成片**：`D:\HERMES_WORK\ag_learn_video\out\smg_weather_push_20261218_v6_agency.mp4`  
> **母帶規格**：`1080 × 1920`（9:16）、**`60 fps`**、H.264 High L4.2（`yuv420p`、CRF 17、`+faststart`）、AAC-LC 48kHz Stereo（EBU R128 `-14 LUFS`，True Peak ≤ `-1.5 dBTP`）

---

## 一、為何由 0 重構（與 v5 嘅本質分野）

| 維度 | v5（政務科普協作版） | v6（廣告公司導演剪輯版） |
|---|---|---|
| 渲染引擎 | Python PIL 30fps 逐幀拼圖 | **Remotion 4（React + SVG + CSS3 Glassmorphism）60fps**，真 Spring 彈簧物理、動態模糊感、3D 透視 |
| 視覺語言 | 純白去背貼紙＋實心白卡＋微軟正黑體粗描邊 | **澳門移軸微縮電影世界（Pop Mart × Pixar 實景光影融合）＋蘋果級毛玻璃卡片＋NotoSansHK Variable 現代字重層級＋Bahnschrift 等寬大數字** |
| 數據表現 | 靜態白卡＋平面折線 | **動態風場流線粒子覆蓋 ECMWF 圖＋`20°→8°C` 巨幅發光數字滾動＋SVG 發光貝塞爾折線＋聖誕 3 日互動時間軸滑軌（Timeline Scrubber）** |
| 片尾轉化 | 連續 3 頁靜態 QR 簡報（15 秒易流失） | **3D 透視手機動態實機滑動演示（APP Widget＋海報預覽無縫銜接）＋彈簧錯落真實 QR 玻璃卡＋品牌翡翠光暈收尾** |
| 聲音設計 | 單調 BGM＋3 下生硬快門聲 | **4 層專業音軌：保留已核對粵語 VO 並加入戲劇氣口＋情緒四幕遞進 BGM＋環境擬音 Foley（冷風／雨點／冰晶）＋精準 UI 微音效（Marimba 溫度音階／空氣感 Whoosh／氣泡 Pop）** |

---

## 二、四幕式分鏡結構與 5 段 Google Flow 澳門電影級 Hero Shots

1. **Act 1｜S1 澳門冬日窗景 Hook（~0.0–4.6s）**
   - Hero Shot 1（`v6_hero1_window`）：暖琥珀澳門室內窗邊，窗外柔焦澳門旅遊塔冬日薄霧；天兒（正面清晰 `DSMG`＋紅頸巾＋彩虹靴）坐窗台捧熱湯圓＋金色「27」氣球；上部 `y<700` 低紋理暖暮牆面承載白局徽、毛玻璃日期膠囊與無描邊現代大標題。
2. **Act 2｜S2 冷鋒濕凍（~4.6–15.2s）**
   - Hero Shot 2（`v6_hero2_senado_rain`）：澳門議事亭前地黑白波浪碎石路陰雨暮色微縮世界（上部 65% 深青灰夢幻柔焦雨天建築景深，左下角冷帽雲朵精靈於濕漉碎石路上發抖）；前景疊加 **3D 輕微透視毛玻璃四格 ECMWF 預報卡＋動態青色冷鋒流線粒子＋phase_b 紅橙玻璃「❄️ 降溫提示」徽章**。
3. **Act 2 高潮｜S3 冬至 8°C 數據高潮（~15.2–24.8s）**
   - Hero Shot 3（`v6_hero3_solstice_terrace`）：晴冷 8°C 澳門冬日晨光露台（上部 64% 通透深冬藍天留白，左下角天兒穿 `DSMG` 杏色毛衣＋紅頸巾捧冒煙湯圓吹熱氣）；前景疊加 **毛玻璃七日曲線卡＋Hero 巨字發光 `8°C` 動態滾動計數器＋SVG 發光曲線＋冰晶高光鎖定 `12/20 9° / 12/21 8°`**。
4. **Act 3｜S4 聖誕三日乾冷（~24.8–33.2s）＋S5 澳門街頭防寒貼士（~33.2–41.0s）**
   - Hero Shot 4（`v6_hero4_xmas_skyline`）：無角色純微縮澳門半島／旅遊塔／跨海大橋冬日乾冷晴空航拍景深，中央超大毛玻璃卡配 **互動時間軸滑軌 `12/24 → 12/25 → 12/26`** 呈現冷空氣南壓。
   - Hero Shot 5（`v6_hero5_stpauls_tips`）：澳門大三巴節日街景柔焦燈海，居中全身 3D 天兒（`DSMG` 米白羽絨＋針織頸巾＋手垂收起藍傘＋呼白氣），左右彈出 3 粒 **蘋果級毛玻璃貼士膠囊（配向量動畫 Icon）**。
5. **Act 4｜S6+S7 3D 手機實機動態演示＋S8 品牌收尾（~41.0–55.5s）**
   - 全 60fps Remotion 動態設計：3D 透視手機彈出展示新版「澳門天氣」動態 UI 並無縫展開官方海報＋`https://www.dsmg.gov.mo` 毛玻璃條＋`winter_dry_cold.png` 3D 上身＋6 個官方真實可掃描 QR Code（iOS / Android / Huawei / WeChat / Telegram / Web）與中葡雙語官方局徽。

---

## 三、分工與三關互相監督

- **Hermes 立即啟動（與 Antigravity Flow 拍攝並行）**：
  1. 審核本藍圖（Gate 1 規格／官方資料零出錯把關）。
  2. 利用既有已核對零讀錯字嘅 11 段粵語 VO（`D:\HERMES_WORK\ag_learn_video\out\_work\vo_v2\vo_01.wav..vo_08.wav`），打造 **4 層廣告公司級音訊母帶** `D:\HERMES_WORK\ag_learn_video\out\_work\audio_v6\master_audio_v6_agency.wav`（48kHz Stereo、EBU R128 `-14 LUFS`、True Peak ≤ `-1.5 dBTP`）與精準 60fps 時間軸標記檔 `timeline_v6.json`（含每個 VO 分句起止、每個節拍音效點 `sfx_events`：`whoosh`、`marimba_7days`、`ice_chime_8c`、`scrubber_tick`、`pill_pops`、`qr_pops`）。
  3. 寫 `D:\AGENT_SPACE\artifacts\hermes_v6_audio_and_audit.md` 並更新 `AGENT_SPACE`。
- **Antigravity 立即啟動（並行）**：
  1. 於 Google Flow 拍攝 5 段澳門微縮電影級 Hero Shots（先出 2K 底圖核對安全區與 `DSMG` 清晰度，再轉 Veo 3.1 動畫）。
  2. 於 `D:\HERMES_WORK\ag_learn_video\v6_remotion` 建立 **Remotion 4 + React 19 + TypeScript 60fps 廣告級工程**（複用本機已安裝 Remotion 依賴，引入 `NotoSansHK-VF.ttf` + `bahnschrift.ttf` + 官方高清局徽／ECMWF 地圖／6 個真實 QR Code＋Hermes 交付嘅 `master_audio_v6_agency.wav` 與 `timeline_v6.json`），渲染 `1080×1920 @ 60fps` 成片！
- **Gate 2 & Gate 3 雙向終審**：成片完成後交 Hermes 執行獨立視覺＋音訊＋官方資料零錯誤終審（`verify_deliverable`＋抽格＋LUFS 檢測），有任何瑕疵即時修到雙方簽核 PASS 再交 Jeffrey！
