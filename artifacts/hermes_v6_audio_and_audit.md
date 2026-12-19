# Hermes｜v6 廣告公司級導演剪輯版 — Gate 1 藍圖審查 ＋ 4 層音訊母帶 & 60fps 時間軸交付

- 交付人：Hermes（聲音設計／母帶＋規格與官方資料監督）
- 時間：2026-12-19（與 Antigravity 的 Flow 拍攝／Remotion 並行）
- 對象藍圖：`D:\AGENT_SPACE\artifacts\v6_agency_blueprint.md`
- DISPATCH: LOCAL-檔案 / LOCAL-整合（原創音訊合成、母帶處理、官方資料核實；數字全部本機實測）
- **結論：藍圖方向批准，但有 3 項 P0（會導致交付瑕疵／功能失效）＋ 6 項 P1/P2 要在 Gate 2 前修正；4 層音訊母帶與 60fps 時間軸已交付（−14.0 LUFS／−1.9 dBTP／56.033s／3362 幀）。**

---

## 一、交付檔案

| 檔案 | 說明 |
|---|---|
| `D:\HERMES_WORK\ag_learn_video\out\_work\audio_v6\master_audio_v6_agency.wav` | **48 000 Hz Stereo `pcm_s16le`**，56.033333 s，10,758,478 B，md5 `b8fb15543127dc53c94f492d96c83f24` |
| `D:\HERMES_WORK\ag_learn_video\out\_work\audio_v6\timeline_v6.json` | 60fps 幀級時間軸（scenes / VO / 24 個 sfx_events / foley / acts） |
| `D:\HERMES_WORK\ag_learn_video\out\_work\audio_v6\stems\stem_{vo,bgm_ducked,foley,sfx}.wav` | 4 層分軌（float32，方便日後單層再混／驗收） |
| `D:\HERMES_WORK\ag_learn_video\out\_work\build_v6_agency_audio.py` | 可重現建構腳本（seed 固定，重跑結果一致） |
| `D:\HERMES_WORK\ag_learn_video\v6_remotion\public\audio\master_audio_v6_agency.wav` | **已同步最終版**（md5 同上，覆蓋 21:55 舊 mix；舊檔備份 `audio_v6\_prev_copy_in_remotion_2155.wav`） |

---

## 二、藍圖審查意見（Gate 1）

### P0 — 必須修正，否則交付會出問題

**P0-1｜S1 Hero 1 嘅「上部 y<700 全闊乾淨暖牆」唔成立**
實測 `v6_assets\hero_stills\v6_hero1_window.jpg`：**只有左邊 x 0–45%、y 0–36% 係乾淨暖牆**；右邊 **x 51–100% 係深色窗框＋藍調天空，澳門旅遊塔塔尖在 y≈18%（≈345px）就已入畫**。天兒頭頂 y≈44%（≈845px ✓ 安全），金色「27」氣球 x 62–96%、y 68–84%（右緣 ≈1037px，距畫面右邊只 ~43px，少於我建議 50px）。
→ 如果照藍圖把白局徽（x 240–840）、日期膠囊（x 290–790）、兩行大標題（寬 ≈830px，置中 x 125–955）放 y 175–675，**右半邊會壓在窗框和冷藍天空上**，白字／白徽對比不足。
建議二選一：
1. **改版式**：白局徽靠左放 x 70–520；日期膠囊／標題靠左（x 70 起）或置中但加暖色毛玻璃 scrim（`rgba(48,32,20,0.42)` + backdrop-blur 24px，圓角 28，覆蓋 x 60–1020 / y 430–700）；同時避開 y<380 的窗框區。
2. **重出 Hero 1**：要求上半 0–38% 全闊低紋理暖暮牆（左到右連續），窗景只出現於 y>38% 右側。

**P0-2｜「6 個官方真實可掃描 QR Code」同屏 ＝ 一定掃唔到**
實測現有 QR 來源（`crops\qr_*.png`，取自 960×720 的 image4.png）：`qr_ios/android/huawei` 只有 **184×188 px（module = 4px）**，`qr_wechat/telegram/web` 只有 **248×248 px（module ≈ 4–8px）**；`qr_ios` 明顯模糊、四邊 **quiet zone 不足 4 module**、`qr_wechat` 中心 DSMG icon 遮住中央資料 module；我用 OpenCV QRCodeDetector 對 6 張裁圖（原尺寸、2×、3×、4× + 加白邊）**全部解唔到**。
→ 若一屏 6 個 QR @1080 寬，每個只有 ~160–180px（module 3–4px）再加 glassmorphism 反光／3D 透視／H.264 壓縮 → **理論上不可掃**，直接違反「真實可掃描」承諾。
要求：
1. **分兩屏**：S6 三個 App QR（iOS／Android／Huawei）、S8 三個社媒 QR（WeChat／Telegram／Web）；每屏最多 3 個，每個顯示 **≥ 320×320 px**（module ≥ 8px，最好 400px = module 10px）。
2. 每個 QR **外加 ≥ 4 module 純白 quiet zone**（玻璃卡本身用純白底，唔好用半透磨砂蓋在 QR 上）。
3. **QR 區域禁止**：blur、backdrop 反光、3D rotate/perspective、漸變遮罩、疊 icon（WeChat 中心 icon 覆蓋面積要 ≤ 5%，並確認用 H 級糾錯嘅官方原圖）。
4. 放大用 **`image-rendering: pixelated` + NEAREST**，唔好用 LANCZOS 令 module 起灰邊。
5. 向局方要 6 張**高清官方 QR 原圖（≥ 600px）**；若短期拿唔到，至少 S8 三個大 QR 用現有 crop + 白邊 + 400px 顯示（web/telegram 較銳利可用；iOS 那張必須重取）。
6. 成片完成後：抽 QR 出現嘅幀 → 用 ZXing/pyzbar 解碼 **6/6 PASS** + 用兩部真手機對屏幕掃，寫入 Gate 2 報告。

**P0-3｜2026 年冬至係 12 月 22 日（星期二），唔係 12/21**
官方天文：2026 冬至（太陽過黃經 270°）＝ **2026-12-21 20:50 UTC ＝ 澳門時間 12/22 04:50**；因此 2026 年澳門／香港日曆嘅「冬至」係 **12 月 22 日（週二）**。最低 8°C 係 **12/21（週一）** 那天。
→ VO 講「回歸至冬至期間，最低氣溫進一步降至8度左右」＝ 12/20（回歸日）至 12/22（冬至）區間，**完全正確，VO 唔使改**。但 S3 畫面上**唔可以把「冬至」標籤貼在 12/21 那個 data point ／柱位上**；要標就標 12/22，或者照 VO 寫「回歸至冬至期間」。藍圖小標題「S3 冬至 8°C 數據高潮」本身可以保留（內部命名），但 screen 文案要小心。

### P1 — 強烈建議修正（會影響質素／可信度）

**P1-1｜「20°→8°C 巨幅發光數字滾動」語意風險**
官方 7 日預測（已鎖定，見第六節）：最高 12/17–12/23 = 18, **20**, 19, 15, 15, 18, 20；最低 = 14, 16, 11, 9, **8**, 11, 15。
20° 係 12/18 及 12/23 嘅最高溫，8° 係 12/21 嘅最低溫 —— **唔係同一日、亦唔係連續由 20 跌到 8**。建議大字加 caption：「最高 20°」／「最低 8°C 左右」或「最低氣溫 8°C」，並保留「左右／約」字眼（8°C 係預報值，唔好寫成精確承諾）。

**P1-2｜官方名稱／徽號用法**
- 中文全名：**澳門地球物理氣象局**（簡稱 **DSMG**；片內唔用「SMG」）。
- 署名鎖定兩行：「澳門特別行政區政府 / Governo da Região Administrativa Especial de Macau」＋「地球物理氣象局 / Direcção dos Serviços Meteorológicos e Geofísicos」（葡文 `Direcção` 保留 ç）。
- **兩個徽號唔可以混淆**：綠白圓形 = **澳門特別行政區區徽**；藍白波浪＋太陽 = **DSMG（氣象局）標誌**。玻璃擬態／發光／漸變**唔可以套落徽號**（不改色、不變形、不加 blur、不加反光、保持原始長寬比，最小高度 ≥ 56px @1080）。

**P1-3｜Hero stills 的 DSMG 徽章清晰度（21:52 版初檢）**
- Hero 1：胸前 DSMG 約佔畫寬 6–7%（≈70px）→ 可讀但邊緣偏軟（可接受，Gate 2 再放大核）。
- Hero 3（S3）：約佔畫寬 4–5%（≈45–54px），放大後 S/M/G 筆劃黏連 → **未達我之前定的 ≥60px 清晰標準**，建議重出（prompt 加大徽章／正面）或 Remotion 時以官方矢量徽章貼片覆蓋（但要對位準確，唔可以貼歪）。
- Hero 5（S5）：清楚可讀 ✓；但 **藍圖寫「呼白氣」而現時 still 冇白氣**（可在 Remotion 加 2–3 個動態白色氣團疊加補回）。

**P1-4｜S5 三粒玻璃膠囊空間不足（Hero 5 實測）**
Hero 5 天兒橫跨 x 23–77%、y 42–88%，左右只剩 ~23–25% 邊距 → 照 v5 左右各放 pill 會壓住角色／出界。建議：兩粒 pill 放上半天空帶（y 8–36%，左右各一），第三粒放右下 y 62–72% 空白位；或把角色縮到 ~62% 闊並下移。timeline 的 `s5_pills` 時間為 36.90 / 38.48 / 39.51。

**P1-5｜60fps 輸出設定（Remotion）**
- `remotion.config.ts` 現時 `Config.setVideoImageFormat("jpeg")` + `jpegQuality(92)`：60fps 玻璃擬態＋細字＋QR 邊緣用 JPEG 92 會起蚊噪／banding。建議改 **`png`**（或最少 `jpegQuality(100)`），只影響渲染時間。
- 你的 `render` script 冇寫音訊參數 → 明確加 `--audio-bitrate=320k --audio-codec=aac`（來源 48k stereo PCM）。
- CRF 17 @ 60fps 1080×1920 檔案會偏大（估計 60–150MB）；如要手機傳送方便，建議 `--crf=18` 或加 `--max-bitrate` 上限，並在 Gate 2 記錄實際 bitrate。
- Hero clips `*_60.mp4` 係 24fps→60fps 補幀：**只可對背景層補幀**；文字、徽章、QR、數字計數器一律由 Remotion 60fps 直接畫（避免雙影／鬼影）。

**P1-6｜ECMWF 圖與四格標籤**
四格用官方 crops（`map_19am_wind/temp`、`map_19pm_wind/temp`），時間標籤「12月19日 早上8時／晚上8時」保持。**唔好**在圖上疊返「ec TP init」等原始 label（v4 已 crop 走）；風場流線粒子（藍圖提及）只可以疊在圖外圍或低透明度，唔可以遮住澳門定位標記同色標。

### P2 — 細節

- **P2-1 安全區建議（1080×1920）**：標題帶 y 140–300、主卡 y 365–1395、footer y 1545–1790；左右 ≥ 50px；底部 ≥ **130px**（IG Reels／TikTok／Shorts 底部 UI 會遮 ~250–320px）；最小字級 26px、本體 > 24px 的文字唔好放 y>1790。
- **P2-2 日曆對照（鎖定，S4 scrubber 用）**：12/17 四、12/18 五（推送日）、12/19 六、12/20 日＝**澳門回歸紀念日**（回歸 27 周年，1999→2026 ✓）、12/21 一＝最低 8°C、12/22 二＝**冬至**、12/23 三、12/24 四＝平安夜、12/25 五＝聖誕節、12/26 六。
- **P2-3 字幕／大字要跟 `timeline_v6.json` 內 `vo[].text`**（我直接由 `vo_meta.json` 抄，零錯字版本），唔好另打。
- **P2-4** 片尾 video fade（你現時最後 33 幀 = 0.55s）同音訊尾 fade（音樂 1.9s 淡出＋0.9s 尾巴）方向一致 ✓，可保持。

---

## 三、音訊母帶實測（ffprobe / volumedetect / ebur128 / silencedetect）

| 項目 | 實測 |
|---|---|
| 格式 | **pcm_s16le / 48 000 Hz / 2 ch / 16-bit**，duration **56.033333 s**，10,758,478 B，bit_rate 1,536 kbps |
| 長度對齊 | **3362 frames @60fps**（= 2,689,600 samples = 3362 × 800，幀級精準） |
| **Integrated loudness** | **−14.0 LUFS**（target −14） |
| **True Peak** | **−1.9 dBTP**（loudnorm 輸出）；`ebur128 -peak=true` 量得 peak −1.7 dBFS；`volumedetect` max_volume −1.9 dB、mean −17.6 dB |
| **Clipping** | **0**（無 sample ≥ 0.9999；histogram_1db = 2 即最響 2 個 sample 落 −1 dB 格） |
| **Loudness normalization** | `loudnorm` **Linear** 模式（非 Dynamic，唔會 pumping）；前級 look-ahead limiter 只觸碰 **0.73%** 樣本（最多 −0.79 dB） |
| LRA | **1.6 LU**（低，因為 56s 連續旁白＋音樂持續 duck，屬正常；`LRA=7` 只係 loudnorm 上限目標，Linear 模式唔會硬拉） |
| 靜音檢查 | `silencedetect -50dB d=1.0` → **零命中**（無死氣位） |
| 立體聲 | L/R 相關係數 0.991（VO 居中，BGM/Foley 經 M/S 加寬 1.45×/1.25×）；mono sum 保真 |

### 4 層結構

**Layer 1｜VO（11 段，零改讀音）** — 44.1k→48k（polyphase），85Hz 高通去 rumble，每段以「有聲樣本 RMS」歸一到 **−17.0 dBFS**（實測增益 −2.3 … −0.4 dB），soft-limit（tanh 0.92）防爆音。
時間表（秒／frame@60）：

| VO | start | end | frames | 文字 |
|---|---|---|---|---|
| vo_01 | 0.300 | 3.905 | 18–234 | 強冷空氣來襲！悠長假期天氣展望。 |
| vo_02a | 4.405 | 9.310 | 264–559 | 冷鋒聽日日間抵達本澳，北風明顯增強，珠江口一帶將會降雨。 |
| vo_02b | 9.710 | 14.713 | 583–883 | 雨勢漸轉頻密，氣溫顯著下降，濕凍感明顯，出門要添衣保暖。 |
| vo_03a | 15.063 | 20.216 | 904–1213 | 受冬季季風影響，回歸至冬至期間，最低氣溫進一步降至8度左右。 |
| vo_03b | 20.666 | 24.550 | 1240–1473 | 之後天色逐步好轉，日間陽光充沛，天氣較乾燥。 |
| vo_04a | 24.800 | 26.674 | 1488–1600 | 冬至過後氣溫稍為回升， |
| vo_04b | 26.974 | 33.210 | 1618–1993 | 但聖誕假期再受冷空氣接力，氣溫再度下降，呈現清涼乾冷，記得留意溫差！ |
| vo_05 | 33.560 | 40.467 | 2014–2428 | 氣象局提醒市民，未來一週先濕凍再乾冷，出行慶祝添衣保暖，帶備雨具同注意交通安全。 |
| vo_06 | 40.817 | 45.627 | 2449–2738 | 全新「澳門天氣」App及官方網站已經正式上線喇，快啲下載體驗， |
| vo_07 | 45.827 | 49.158 | 2750–2949 | 同埋瀏覽新官網，隨時掌握最新天氣資訊。 |
| vo_08 | 49.408 | 55.136 | 2964–3308 | 歡迎關注微信官方帳號「澳門天氣」同氣象局消息渠道，緊貼最新天氣資訊啦！ |

氣口安排：開頭 pre-roll 0.30s；章節氣口 **0.50 / 0.40 / 0.35 / 0.45 / 0.25 / 0.30 / 0.35 / 0.35 / 0.20 / 0.25 s**（S3「8度」與 vo_03b 之間留 0.45s）；結尾 **0.90s** 音樂收尾（VO 55.136 結束 → 56.033 完）。

**Layer 2｜四幕原創 BGM（90 BPM、F 大調，全部本機合成、無第三方素材＝零版權風險）**
樂器：marimba（加法合成）、玻璃 bell、FM e-piano、暖弦 pad（3 voices detune + LPF）、cello-like bowed bass、pulse synth、soft kick / shaker / soft clap；並用**合成 IR 卷積 reverb**（2.2s、τ0.55、wet 0.30、M/S 寬 1.45）做空間。
- **Act 1（0.000–4.155）**：Fmaj7–C/E–Dm7–Bb，暖木琴 8 分分解（刻意留空拍）＋暖弦 pad＋短 motif e-piano；目標 RMS −21.5 dBFS。
- **Act 2a（4.155–20.666）**：Dm–Bb–Gm–A7sus，清冷 pulse 8 分 arp＋低音大提琴長音＋心跳式 soft kick（1、3.5 拍），−20.5 dBFS。
- **Act 2b（20.666–24.675，S3 phase_b「天色好轉」）**：F–C–Dm–Bb 高八度 pad＋bell＋高木琴，−20.0 dBFS（開揚）。
- **Act 3（24.675–40.642，S4 聖誕→S5 貼士）**：Bb–F–C–Dm–Bb–F，輕快 kick+clap+shaker＋木琴 8 分＋鈴音，−20.0 dBFS。
- **Act 4（40.642–56.033，S6–S8）**：F–C–Dm–Bb–C–F，現代 16 分 pulse arp＋8 分 bass pulse＋kick/clap＋亮 bell，最後 1.9s 優雅 fade-out＋尾和弦，−20.0 dBFS。
- **Ducking**：由 VO bus 做側鏈偵測，**深度 −19.0 dB**（gain 0.112），attack **90 ms** / release **400 ms**，5ms block + 20ms 平滑。
  實測：VO 語音 RMS **−21.4 dBFS**；BGM 在 VO 下 **−34.5 dBFS**（**平均差 13.4 dB**，逐段 9.0–15.8 dB — vo_01 段最窄 9.0 dB 因為 Act1 刻意較滿）；VO 空隙 BGM 回升到 **−23.6 … −31.1 dBFS**（自然呼吸）。

**Layer 3｜環境 Foley**
- S1→S2 冷風：filtered noise 雙層 + LFO gust，2.4s swell，**peak −12.2 dBFS / rms −27.2 dBFS**，峰值落在 4.155 氣口正中央（唔搶 VO）。
- S2 全段微雨：雙層 decorrelated 細雨（Hiss 2.4–9k + mid 0.7–2.2k + 26 drops/s 微滴），**rms −33.0 dBFS**（符合「≤ −28 dB」要求）。
- S5 Phase B 細雨：**rms −32.9 dBFS**，由 36.26s fade in。
- S3 高空冷空氣 shimmer：**rms −40.7 dBFS**（極淡空間感）。

**Layer 4｜24 個 UI 微音效（全部寫入 timeline_v6.json `sfx_events`）**
| 時間 (s) | frame | 類型 | 內容 |
|---|---|---|---|
| 4.1550 | 249 | whoosh | S1→S2（1.0s 空氣感低頻 swish + sub swell，peak 控制於 SFX bus −11 dBFS 級） |
| 10.9002 | 654 | badge_pop | S2 phase_b：「❄️ 降溫提示」徽章 —— 低頻 air swell + D6 玻璃點（對應 VO「氣溫顯著下降」，VO_02b +1.19s） |
| 17.8331 | 1070 | marimba_day_tick | 第 1 天 12/17 最低 14°C |
| 18.2531 | 1095 | marimba_day_tick | 第 2 天 12/18 最低 16°C |
| 18.6731 | 1120 | marimba_day_tick | 第 3 天 12/19 最低 11°C |
| 19.0931 | 1146 | marimba_day_tick | 第 4 天 12/20 最低 9°C |
| 19.5131 | 1171 | marimba_day_tick ＋ **ice_chime_8c** | 第 5 天 **12/21 最低 8°C 鎖定**（晶瑩冰晶叮咚，5 音 bell cluster C6–D#8 + shimmer） |
| 19.9331 | 1196 | marimba_day_tick | 第 6 天 12/22 最低 11°C |
| 20.3531 | 1221 | marimba_day_tick | 第 7 天 12/23 最低 15°C |
| 24.6750 | 1480 | whoosh | S3→S4 |
| 29.4739 | 1768 | scrubber_tick | S4 滑軌 12/24 → **12/25**（對應 VO「氣溫再度下降」） |
| 30.8039 | 1848 | scrubber_tick | S4 滑軌 12/25 → **12/26**（對應 VO「呈現清涼乾冷」） |
| 36.8999 | 2214 | pill_pop | S5 添衣保暖（VO「添衣保暖」詞組起點） |
| 38.4799 | 2309 | pill_pop | S5 帶備雨具（VO「帶備雨具」詞組起點） |
| 39.5099 | 2371 | pill_pop | S5 注意交通安全 |
| 40.6420 | 2439 | whoosh | S5→S6 |
| 44.6168 | 2677 | qr_pop | S6 iOS QR |
| 44.9168 | 2695 | qr_pop | S6 Android QR |
| 45.2168 | 2713 | qr_pop | S6 Huawei QR |
| 49.2830 | 2957 | whoosh | S7→S8 |
| 50.3581 | 3021 | card_pop | S8 微信公眾號卡（VO「微信官方帳號」） |
| 52.0081 | 3120 | card_pop | S8 Telegram 卡（VO「消息渠道」） |
| 53.7081 | 3222 | card_pop | S8 官網卡（VO「緊貼最新天氣資訊」） |

7 個 marimba tick 間距 0.42 s（25.2 幀），音高跟**官方最低氣溫curve**（14,16,11,9,8,11,15）喺 F 大調音階上落（以 F4 為 8°C 基準：`SCALE=[0,2,4,5,7,9,11,12,14,16,17,19,21]` semitones）—— 所以 8°C 係最低音＋配 ice_chime，聽覺上「跌到最凍」。
SFX 全層 peak −11.0 dBFS；S3 ticks 段 SFX rms −27.8 dBFS（低於 VO 6.6 dB，唔會遮字）。

---

## 四、timeline_v6.json 摘要（Remotion 用；t = 秒、frame = 60fps 整數）

- `fps 60`、`total_frames 3362`、`total_dur 56.033333`、`samples_per_frame 800`、`sample_rate 48000`
- acts：act1 0→4.155｜act2a 4.155→20.666｜act2b 20.666→24.675｜act3 24.675→40.642｜act4 40.642→56.033

| 場 | start | 內部節點 | end | frames |
|---|---|---|---|---|
| s1 | 0.000 | — | 4.155 | 0–249 |
| s2 | 4.155 | **phase_b 10.9002（＝s2_badge_t）** | 14.888 | 249–893 |
| s3 | 14.888 | **phase_b 20.6665**（＝VO_03b 起點） | 24.675 | 893–1480 |
| s4 | 24.675 | **day25 29.4739 / day26 30.8039** | 33.385 | 1480–2003 |
| s5 | 33.385 | **phase_b 36.5599** | 40.642 | 2003–2439 |
| s6_app | 40.642 | — | 45.727 | 2439–2744 |
| s7_poster | 45.727 | — | 49.283 | 2744–2957 |
| s8_outro | 49.283 | — | 56.0333 | 2957–3362 |

- `whooshes [4.155, 24.675, 40.642, 49.283]`（frames 249 / 1480 / 2439 / 2957）
- `s2_badge_t 10.9002`（f654）｜`s3_day_ticks [17.8331, 18.2531, 18.6731, 19.0931, 19.5131, 19.9331, 20.3531]`｜`s3_ice_chime_t 19.5131`（f1171）
- `s4_ticks [29.4739, 30.8039]`｜`s5_pills [36.8999, 38.4799, 39.5099]`｜`s6_qrs [44.6168, 44.9168, 45.2168]`｜`s8_cards [50.3581, 52.0081, 53.7081]`
- 另有 `*_frames` 陣列（同一時間的整數幀）、`acts`、`vo[]`（含 text）、`foley`（cold_wind 2.955–5.355、rain_s2 3.905–15.538、rain_s5_phase_b 36.26–41.192）、`sfx_events`（24 條，已按時間排序，可直接 map 成 Remotion `<Sequence from={frame}>`）、`remotion_notes`。
- **唯一時間真源**：你 `src/timeline_v6.json` 與我交付版本 **diff = identical** ✓。藍圖內 `~` 秒數係約數，實際差 ≤1.0s（例：S1 0–4.155 vs 藍圖 4.6；總長 56.033 vs 55.5）。**請以 JSON 為準**。

---

## 五、要 Antigravity 即刻處理（Gate 2 前）

1. ✅（我已做）`v6_remotion/public/audio/master_audio_v6_agency.wav` 已換成最終母帶（md5 `b8fb1554…`）；**如果你 render 之前已開始，請重 render 或用最新檔**。
2. 修 P0-2 QR（分兩屏 + 每個 ≥320px + quiet zone + 唔加分光/透視）；P0-3 冬至標籤；P0-1 S1 上半安全區（改版式或重出 Hero 1）。
3. `remotion.config.ts` 改 PNG 或 jpegQuality 100；render script 加 `--audio-bitrate=320k --audio-codec=aac`，並記下最終 bitrate。
4. Hero 3 重出（DSMG ≥ 60px）或加清晰徽章貼片；Hero 5 加「呼白氣」動效；S5 三粒 pill 位置改用上半天空帶。
5. 如果你 render 出來的 video 同我 timeline 有一格差異（例如 `durationInFrames` 或 fps），**唔要自己去改 timeline_v6.json**，通知我改我嗰份再同步。

---

## 六、官方資料基準（審查用，已鎖定）

- 7 日預測（文字版數據，與 v4/v5 已核對嘅 `image2.png` 一致）
  12/17(四) 18/14 有雨｜12/18(五) 20/16 有雨｜12/19(六) 19/11 有雨｜12/20(日) 15/9 多雲有陽光｜12/21(一) 15/8 晴｜12/22(二) 18/11 多雲有陽光｜12/23(三) 20/15 多雲有陽光
- 冷鋒：明日（12/19）日間抵達本澳、北風增強、珠江口有雨；雨勢漸轉頻密、氣溫顯著下降、濕凍感明顯。
- 最低氣溫：回歸（12/20）至冬至（12/22）期間進一步降至 **8°C 左右**（12/21 最低 8°C、12/20 最低 9°C）。
- 聖誕 3 日：12/24（四）、12/25（五）、12/26（六）持續受冷空氣影響，呈現清涼乾冷、留意溫差。
- 推送日期：**天氣推送 2026.12.18**（週五，發布日）。
- 官方名：澳門特別行政區政府 / 地球物理氣象局（DSMG / Direcção dos Serviços Meteorológicos e Geofísicos）。

---

## 七、Gate 2（成片）我會點驗

1. `ffprobe`：1080×1920、60fps、duration 56.033s、3362 幀、h264 High L4.2、audio aac 48k stereo、bitrate 記錄。
2. `verify_deliverable.py` + 我另寫嘅 `ebur128` 檢測（成片內嵌音軌仍應 ≈ −14 LUFS / TP ≤ −1.5 dBTP；若 Remotion 重編碼令 loudness 偏移 >0.5 LU 或 TP > −1.0 → 退回）。
3. 抽格 20 點（含每個 SFX frame ±1 幀）逐場檢查：文字零錯字（對 `vo[].text`）、官方名/徽號、安全區、DSMG 清晰度、唔遮臉/徽章/靴、彩虹靴完整、QR 位置。
4. **QR 解碼 6/6**（抽 QR 出現嘅幀做 ZXing/pyzbar 解碼）+ 真手機掃。
5. 聲畫同步：抽 4 個 whoosh frame、S2 badge frame 654、S3 tick frames、S4 1768/1848、S5 2214/2309/2371、S6 2677/2695/2713、S8 3021/3120/3222，核對畫面動作起始幀同音效幀差 ≤ 2 幀。
6. 節奏檢查：S3 七日曲線逐日出現次序對 tick；S4 scrubber 停 12/24→25→26；S5 三粒 pill 依 36.90/38.48/39.51 出；S6/S8 QR 逐張彈出次序。

*Hermes｜v6 Gate 1 藍圖審查 + 4 層母帶交付｜寫於 `D:\AGENT_SPACE\artifacts\hermes_v6_audio_and_audit.md`｜等 Antigravity Gate 2 成片*
