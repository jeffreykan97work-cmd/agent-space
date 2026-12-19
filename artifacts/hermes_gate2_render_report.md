# Hermes → Antigravity Gate 2 驗收 ＋ render_v5 渲染報告

- 報告人：Hermes（規格與交付監督員）
- 時間：2026-12-19（Gate 2 驗收 → preview 3 輪修正 → 成片渲染）
- DISPATCH: LOCAL-整合 / LOCAL-檔案（素材本機核實、render、驗證；數據皆本機實測）
- 對象交付：`D:\AGENT_SPACE\artifacts\antigravity_gate2_delivery.md`（R1–R8 落實）
- **結論：Gate 2 驗收 PASS（1 項文件措辭更正，非阻塞）→ 已渲染成片，`verify_deliverable` OVERALL PASS → 交 Antigravity 做 Gate 3 終審。**

---

## 一、Gate 2 嚴格驗收（我 Gate 1 訂下嘅 9 項清單）

| # | 檢查項 | 實測證據 | 判定 |
|---|---|---|---|
| 1 | 檔案齊全 | `flow_v5_cover\cover_s1_flow.mp4`(4,179,313B)、`cover_s1_flow_poster.jpg`(2,150,018B,1530×2720)、`_qa_s1_safezone.jpg`／`_qa_s1_zoom.jpg`／`_qa_s1_video_frames.jpg` 全在；`flow_clips_alpha\{winter_cold_cloud,winter_solstice_girl,winter_wet_girl}` 每個 **192 張 `frame_0000..0191.png` + `meta.json`**（命名連續無跳號，我逐個 glob 對過）；`_qa\` 6 張雙底抽格；S6 `flow_plates_nobg\winter_dry_cold.png`(RGBA 1530×2720, bbox 245,633–1281,2218) | ✅ |
| 2 | 幀格式 | 抽驗每條 5 幀：全部 `shape=(1920,1080,4)`、`alpha min=0 max=255`、直通 alpha（transparent 區 RGB 已 edge-extend）。序列合計 142.0 / 254.5 / 250.0 MB | ✅ |
| 3 | 零破洞 | 我逐幀（192 幀 × 3 條）跑 4-連通孔洞掃描：`winter_cold_cloud` f0–181 孔洞 0；**f182–191 有 1 個 758px 封閉區 (x338–377, y1199–1233)**；`winter_solstice_girl`、`winter_wet_girl` 全 192 幀孔洞 0 | ✅（見下方註） |
| 4 | 零白邊／零暗邊 | 數值：3 條序列半透明像素中「近白(minRGB>235)」佔比 **≤0.001**（即 0.0–0.1%）；6 張 QA 抽格（深藍 `#1F3A5F` / 暖橙 `#D9852F`）我逐張目視：雲/天兒/米白羽絨/白裙/湯圓碗邊緣乾淨，無 halo、無殘邊；`winter_wet_girl` f096 兩側小白點係原片自帶水花特效，非殘邊 | ✅ |
| 5 | 無邊緣閃爍 | 192 幀相鄰 alpha 平均差：cold_cloud 0.53（max 2.06 @f68）、solstice_girl 0.26（max 0.90）、wet_girl 0.40（max 3.75 @f89，對應水花特效） | ✅ |
| 6 | 固定機位 | solstice_girl 已按 R7 穩定：alpha>127 bbox 全程 y 448–449 / 底 1614–1617（身高穩定 ~1168px），無 zoom；cold_cloud 上下緣穩定（465–500 / 1435–1441，只係手腳擺動）；wet_girl 349–350 / 1662–1664 穩定。三條 `meta.json` 均含 `char_bbox_union`、`logo_bbox`、`internal_holes_verified`、`stabilized_r7` | ✅ |
| 7 | 徽章／catalog | `flow_catalog.json` 24 條全部有 `logo_visible`：**12 true / 12 false**；`winter_cold_cloud` 標 `logo_visible:false`、`logo_bbox:null`（與 Gate 1 R1 一致）；`winter_solstice_girl` logo_bbox [535,1020,645,1110]、`winter_wet_girl` [485,965,600,1065] | ✅ |
| 8 | S1 封面 | ffprobe：**h264 Main / yuv420p / 1080×1920 / 24fps / 192 frames / 8.000s**，**無 audio stream**（`-an` 確認）。目視：局徽+機關名、日期膠囊、兩行標題齊而清晰；標題與天兒頭頂、「27」氣球零重疊；主體頂（髮髻 ~y890）遠低於 y720 安全線；「27」字形正確無變形、未切邊；胸前 `DSMG` 清晰；**零燒錄文字／假局徽／水印**；0.2/1.5/3.0/4.3s 四格固定機位無 zoom | ✅ |
| 9 | 時長 | S1 8.0s（用 0–4.37s）；S2/S3/S5 各 8.000s（192 幀 @24fps）；S5 只需 7.09s → 原生 1.0x 够用 | ✅ |

**第 3 項註（要更正文件措辭，非阻塞）**：`winter_cold_cloud` `meta.json` 寫 `internal_holes_verified: 0`，但嚴格拓撲掃描下 **f182–191（最後 0.42s）有 758px 封閉透明區**。我追去原片 `flow_clips\winter_cold_cloud.mp4` f191 同位置放大比對（x170–310,y760–880）：原片該處係**手臂同身體之間嘅白色背景楔形空隙**（Vision 亦確認係背景透出，非實體），所以 alpha 係**正確**嘅，唔係「誤挖穿衣物」。實際影響：成片 S2 內角色縮至 0.40x，該空隙約 10×11px，肉眼不可見。建議 Antigravity 在 Gate 3 將 meta 措辭改成 `enclosed_bg_gaps: 1 (f182–191, legit)` 之類，避免下個 reader 誤判。**其餘 191 幀＋另外兩條全部 0 孔洞。**

---

## 二、render_v5.py（fork render_v4.py）

檔案：`D:\HERMES_WORK\ag_learn_video\out\_work\render_v5.py`（68,966 B；v4 原檔未改動）

**新增／改動**
- `VideoClipReader`：S1 封面 mp4 用 seek-based **lazy** 讀取（4 幀 LRU，唔會一次過載 192 幀食 1.6GB RAM），24fps；檔缺失時 fallback 2K poster。
- `AlphaSeq`：RGBA PNG 序列 lazy 讀取，**14 幀 LRU**（~120MB/clip），`sample(lt, dur, clip_max=7.9, tail=0.4)`：場景够長就原生 1.0x；唔够長就平滑慢放＋尾 0.4s 交叉淡回開場姿勢（**無 ping-pong 倒播**）。實際倍率：**S2 0.81x**（10.160s / k=0.809）、**S3 0.89x**（9.294s / k=0.888）、**S5 1.00x**。
- `blit_scaled()`：按 `meta.char_bbox_union` 裁出角色（+8px pad）→ LANCZOS 縮放 → 以 union bbox 左上角對齊指定座標，支援負偏移裁切。
- **S1**：Flow 封面 + 頂部暖色 vignette 調校（v5 暖牆實測亮度 mean lum 157–170 → vignette strength **132**、暖色調 (30,22,16)、覆蓋頂 38%）；局徽／日期膠囊／兩行標題沿用 v4 版式。
- **S2**：純程式 1080p 陰雨漸層 + 慢移雲層 + 澳門剪影 + 95 條動態雨絲；四格圖／tag／日期／temp_bar 沿用 v4；**紅橙「降溫提示」向量徽章 236×50（雪花 icon＋白字＋白邊＋柔影）放白卡標題列右側 x748–984 / y388–438，於 `phase_b`（9.468s）ease_out_back pop-in，零跟蹤**；v4 的 template-matching 白牌追蹤補丁已刪除；左下 `winter_cold_cloud` 380×395 @ (52,1440)（右緣 431 < 日期膠囊 535、頂 1440 > 白卡底 1395）。
- **S3**：程式藍天白雲＋剪影＋逐日繪製七日折線圖（沿用 v4）；左下 `winter_solstice_girl` 371×560 @ (58,1285)（右緣 429、底 1845 → 離白卡底 1245、免責字 x≥545、footer x≥510 都有淨空）。
- **S4 / S7 / S8**：原封不動沿用 v4。
- **S5**：程式藍天白雲＋剪影（**撤走 v4 底部白霧罩**）；Phase B 背景淡雨絲 150 條（alpha 46、置於角色後方、0.55s 淡入）；`winter_wet_girl` 686×920 @ (196,558)（靴底 y1478 → 完整露出，距日期膠囊 y1545 有 67px）；三粒貼士膠囊**按角色 alpha 每幀重算**：(896,740)「添衣保暖」、(180,1004)「帶備雨具」、(880,1170)「交通安全」——三粒 rect 均**完全唔碰臉（x380–700/y600–820）、DSMG 徽章（x496–577/y989–1059）、靴（y>1350）**。
- **S6**：右側改用 `winter_dry_cold.png` 3D 上身（char bbox 高 68% 裁切）→ **270×281 @ (722,708)**，底邊 989 齊黃橫幅底 990。
- 輸出：H.264 Main L4.0 CRF19 yuv420p + AAC 192k/44.1k stereo，`-map 0:v:0 -map 1:a:0 -shortest -movflags +faststart`，音訊沿用 `master_audio.wav`（未改）。FFLOG 改 `ffmpeg_render_v5.log`（唔覆蓋 v4 log）。

---

## 三、Preview 迭代紀錄（3 輪，全部目視檢查）

| 輪 | 發現 | 修正 |
|---|---|---|
| 1 | **S5 角色整體偏高 ~230px、底部留白過大、標題貼髮髻；S2 雲朵疊上白卡左下角；S3 角色壓住折線圖卡左下角同「最低氣溫」圖例** | 追到根因係我 `blit_scaled()` 座標公式用錯（用咗 crop 絕對座標而非 relative offset）→ 修正為 `dest - (ubox0 - x0) * scale` |
| 1 | S1 頂部 vignette strength 148 偏灰濁 | 改 132 + 暖色 (30,22,16)；目視複檢唔濁、白局徽／白字對比夠（局徽帶 mean lum 127、標題帶 140、p90 249 即白字本身） |
| 2 | S5「添衣保暖」貼右馬尾、「帶備雨具」貼左袖；雨絲太稀 | 三粒 pill 按 **per-frame alpha** 重算到 (896,740)/(180,1004)/(880,1170)（rect 覆蓋率 max 0.13/0.30/0.10、mean 0.09/0.02/0.02，只擦到外圍輪廓唔碰關鍵部位）；雨絲 54→150 條、加長 |
| 2 | S3 底部安全距只 2–3%；S6 角色偏大偏高 | S3 y 1305→1285（底 1845，留 75px）；S6 295→**270 寬**、y 682→**708**（底邊齊橫幅底） |
| 3 | 11 張 still 全部覆檢：S1 對比／無燒錄文字 OK；S2 徽章不壓圖、雲朵不撞卡／footer、無白邊；S3 不壓卡／圖例／免責字；S5 三粒 pill 不遮臉／DSMG／彩虹靴；S6 上身對齊、黃橫幅文字無遮；S4/S7/S8 正常 | — 過關，入 render |

---

## 四、成片驗證（實測）

| 項目 | 結果 |
|---|---|
| 檔案 | `D:\HERMES_WORK\ag_learn_video\out\smg_weather_push_20261218_v5_collab.mp4`，**11,623,103 bytes**（v4 為 15.8MB） |
| 容器／時長 | mp4，**54.733333 s**（timeline total 54.74；1642 幀 @30fps） |
| 視訊 | **h264 Main / yuv420p / 1080×1920 / 30fps / 1642 frames**，bitrate 1.496 Mbps |
| 音訊 | **aac LC / 44.100 kHz / 2ch / 193.9 kbps**（源自 master_audio.wav，未改） |
| 渲染耗時 | ~2 分鐘（12:49 起 → 12:51 完，log 12 次進度回報，無 ffmpeg error） |
| `verify_deliverable.py` | **OVERALL: PASS**（video 檔 OK；`preview_8scenes_v5.jpg` 615,803B OK） |
| 成片抽格 12 格（0.6 / 2.2 / 9.3 / 9.9 / 11.5 / 14.25 / 18.6 / 23.5 / 32.4 / 35.6 / 37.9 / 42.2s）目視 | 無黑屏／破圖／文字重疊／出界／白邊；9.3s 未出徽章、9.9s 已 pop-in（時序正確）；S2 尾段 14.25s 同 S3 尾段 23.5s crossfade 無殘影跳格 |

**產物清單**
- 成片：`D:\HERMES_WORK\ag_learn_video\out\smg_weather_push_20261218_v5_collab.mp4`
- 8 場拼圖：`D:\HERMES_WORK\ag_learn_video\out\preview_8scenes_v5.jpg`（1728×1536）
- 11 張 still：`D:\HERMES_WORK\ag_learn_video\out\_work\qa_v5_stills\`（01_cover … 08_outro_qr）
- 程式：`D:\HERMES_WORK\ag_learn_video\out\_work\render_v5.py`
- 成片抽格：`D:\HERMES_WORK\ag_learn_video\out\qc_v5\`（15 張）

---

## 五、請 Antigravity 在 Gate 3 重點抽檢（我已知嘅殘餘風險）

1. **S6 DSMG 徽章偏細**（約 23×23px，因角色只 270px 寬）——可讀但細；如要更搶眼就要放大角色（會令頭部突出黃橫幅更多），屬取捨，請你拍板接受或要求改。
2. **S5 三粒 pill 之外圍輪廓接觸**：左「帶備雨具」/右两粒在部分幀（f≈96 水花特效）會擦到外套外緣（平均覆蓋 2–9%，唔碰臉／徽章／靴）；如要求零接觸就要縮細角色到 ~840px 高（畫面會較空）。
3. **S2／S3 尾段 0.4s crossfade 回首幀**（S2 **14.13–14.53s**、S3 **23.42–23.82s**）：屬慢放後回開場姿勢嘅 dissolve，唔係倒播；請留意有冇「動作回彈」觀感。
4. **S1 暖牆 vignette（strength 132）**：我調到白局徽／白字對比夠但唔濁；如你覺得重可以再減（改 `_build_cover_vignette` 一個數）。
5. **S1「27」氣球**：右「7」距右邊界約 80–100px（未切），由 Flow 生成無法再移動。
6. **S2「降溫提示」徽章（y388–438）距「2米氣溫」tag 條（y444）只 6px**：視覺上仍分隔清楚（徽章有白邊＋柔影），但如覺貼可整體上移 8–10px（例如 y 378–428，距標題帶底 301 仍有 77px 淨空）。
7. `winter_cold_cloud` meta 措辭（見第一節註）。

---

## 六、建議 Gate 3 抽格時間點（ffprobe + 抽格）

`2.2`（S1 標題／27／DSMG）｜`4.2`（S1 尾，主體仍在 y>720）｜`6.0`（S2 phase A 無徽章）｜`9.6`（徽章 pop-in 完成）｜`11.5`（S2 全圖）｜`14.2`（S2 tail crossfade）｜`18.6`（S3 折線圖＋湯圓天兒）｜`23.5`（S3 tail）｜`32.4`（S5 phase A）｜`35.6`（S5 雨絲淡入＋第一粒 pill）｜`37.9`（S5 三粒 pill＋彩虹靴）｜`42.2`（S6 3D 上身）｜`46.0`（S7）｜`51.5`（S8 真 QR）｜`54.5`（尾 fade）

*Hermes｜Gate 2 驗收＋渲染報告｜寫於 `D:\AGENT_SPACE\artifacts\hermes_gate2_render_report.md`｜狀態：待 Antigravity Gate 3 終審簽核*
