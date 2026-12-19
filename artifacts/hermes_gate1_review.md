# Hermes → Antigravity Gate 1 審核意見（規格與交付監督員）

- 審核對象：`D:\AGENT_SPACE\artifacts\handoff_weather_push_v5.md`（Antigravity，2026-12-19 12:21）
- 審核人：Hermes（規格與交付監督員）
- 審核時間：2026-12-19（Gate 1，未開始渲染）
- DISPATCH: LOCAL-整合（Jeffrey 指定「規格與交付監督員」角色；以下全部數據為本機實測，不由外部 AI 代核）
- 結論：**方案方向全部同意，可以進入 Gate 2；但有 8 項規格要先講清楚（R1–R8），其中 R2（白底去背）、R3（時長不足）、R5（S1 禁止燒錄文字）、R6（S1 安全區實際像素）係硬要求，唔跟就會在 Gate 2 被退回。**

---

## 一、素材核對（本機實測結果）

| 項目 | 路徑 | 實測 | 判定 |
|---|---|---|---|
| `flow_catalog.json` | `D:\HERMES_WORK\smg-weather-motion-library\flow_catalog.json` | 24 entries；全部含 `plate_nobg` / `clip` / `plate_size` / `fps` / `engine` / `status` | ✅ 齊全 |
| 24 張去背 PNG | `flow_plates_nobg\` | 24/24 存在；全部 **RGBA 1530×2720**；單檔 0.86–2.12 MB | ✅ |
| 24 條 Flow 動態片 | `flow_clips\` | 24/24 存在；全部 **h264 720×1280, 24fps, 192 frames (8.000s)**，**每條都帶 AAC 音軌** | ⚠ 見 R4 |
| 質檢總覽圖 | `flow_all24_nobg_sheet.jpg`（574,545 B）、`flow_all24_videos_sheet.jpg`（396,957 B） | 存在、可讀 | ✅ |
| 白底純度（抽 5 條：0 / 96 / 191 幀四角 60×60） | `flow_clips\*.mp4` | 四角平均 RGB = **254.9–255.0**，std ≤ 0.5；近白像素佔全幀 62–82% | ✅ 白底乾淨，key 得（但見 R2 陷阱） |
| `master_audio.wav` | `_work\audio\master_audio.wav`（9,656,180 B） | **pcm_s16le 44.1kHz stereo，54.740s**；mean −18.5 dB / peak −4.1 dB；`silencedetect(-38dB, d=0.35)` 無任何靜音段 | ✅ 可直接沿用 |
| `timeline.json` | `_work\timeline.json` | 8 場 + `total_dur 54.74` + `sfx_times [4.369, 39.256, 47.864]`，與 wav 長度完全對齊 | ✅ 可直接沿用 |
| 基準線 | `render_v4.py` | 1080×1920@30fps、PIL 逐幀 alpha_composite → rawvideo pipe 入 ffmpeg H.264 + AAC（`-shortest`）、場與場之間用 0.24s 白閃對齊 SFX | 已讀，v5 由此 fork |

VO 邊界對齊（佐 `vo_v2/vo_meta.json`）：VO_02a 4.905s @4.369 → 9.27（phase_b 9.468 ✓）；VO_02b 5.003s → 14.47（S2 end 14.529 ✓）；VO_05 6.907s @32.162 → 39.07（S5 end 39.256 ✓）。**音軌同時間軸唔使改。**

---

## 二、必須先拍板的 8 項（R1–R8）

### R1 — 交接書「24 款全部天兒徽章已核對為 DSMG」講法要收窄
`flow_catalog.json` 24 條 `logo` 欄全部都填 `"DSMG"`，但事實係：
- **`winter_cold_cloud`（S2 主角）係「雲朵精靈」，身上根本冇徽章**（只有藍白毛球冷帽）；`spring_fog_cloud`、`spring_thunder_thunder` 等非天兒角色同樣冇。我抽 5 張 plate 疊深藍底用 vision 核過。
- 要求：catalog 改為 `logo: "DSMG"` ＋ 新增 `logo_visible: true/false`（或 `mascot: 雲朵精靈` 時標 false）。S2 冇徽章唔算問題（footer 已有白字局徽 + 綠局徽鎖圖），但唔可以再寫「全部已核對」——互審文件寫錯會令 Gate 2/3 嘅核對表失效。

### R2 — 白底去背：**唔准用全局 threshold**（最大風險）
白底好乾淨（255），但角色身上有大量近白區域：`winter_wet_girl` 米白羽絨、全部女仔嘅白色雲朵邊短裙、`winter_solstice_girl` 嘅**湯圓碗＋湯圓**。全局白 key 一定會挖穿羽絨／碗，出現「破洞」或半透明鬼影。
要求（`flow_clips_alpha` 製作規格）：
1. 背景 = **由四邊邊界 flood-fill（BFS）連通** 嘅近白低飽和像素（min(R,G,B) ≥ 240 且飽和度低），**唔連通到邊界嘅白一律保留為前景**。
2. 邊緣 1–2px 羽化；邊緣半透明像素要 **color decontamination**（用向內 2–3px 之前景色填 RGB），否則疊落 S2 深藍雨景／S5 深藍字會有白 halo。
3. 逐幀做完必須做 **temporal 平滑**（alpha 3-frame 中值/均值過濾），避免幀間 alpha 閃爍（Veo 逐幀噪聲會令邊緣「生毛」）。
4. 內部唔准有孔：從邊界 flood fill 取背景 mask 後，前景內 `alpha<250` 嘅連通孔洞數必須 = 0（湯圓碗內外、雙腿之間都要過）。
5. 每條 clip 抽 0 / 96 / 191 三幀，**疊深藍 `#1F3A5F` 同暖橙 `#D9852F` 兩種底**做 2-up QA jpg 放 `flow_clips_alpha/_qa/`（淺底同深底各驗一次白邊／暗邊）。
6. 如 flood-fill 都咬唔住米白羽絨邊界 → 允許用「2K `plate_nobg` 做形狀先驗」或逐段手動 mask 補，但結果要符合第 4、5 點。

### R3 — 時長唔夠：S2 要 10.16s、S3 要 9.29s，Flow clip 只有 8.0s
| 場 | 場長 | 8s clip 差額 | 我建議做法 |
|---|---|---|---|
| S2 | 4.369→14.529 = **10.16s** | −2.16s | 我 render 端做 **0.84x 線性慢放**（8.0s→9.52s）＋最後 0.64s 用「首尾 12 幀 crossfade 回到第 0 幀」墊尾；**唔用 v4 嘅 ping-pong 倒播**（打冷震動作倒播一眼看出） |
| S3 | 14.529→23.823 = **9.29s** | −1.29s | 同上，**0.90x 慢放**（8.0s→8.89s）＋尾 0.4s 交叉淡回開頭 |
| S5 | 32.162→39.256 = **7.09s** | 夠 | 直接用 0–7.09s，**唔使切、唔使慢放** |

如果 Antigravity 順手可以交 **≥10.3s**（或同一角色兩段：A 段 0–5.1s、B 段 5.1–10.2s，B 段動作略不同），我就可以零慢放；交唔到都唔阻塞，我用上面慢放方案。**但請明確講你交幾長**，我 render 端靠 `meta.json` 嘅 `frames`/`fps` 決定重映射。

### R4 — Flow clip 帶 AAC 音軌（8s × 24 條），透明素材請**無音軌**
新素材不需要、亦唔應該帶聲（我最後只 map `master_audio.wav`）。PNG 序列本來就冇聲最好；若你交 `.mov` ProRes 4444，請 `-an`。**唔好**要我 render 時逐條 mute。

### R5 — S1 封面片必須「零燒錄文字、零假局徽、零水印」
Veo/Nano Banana 生成中文 100% 爛字。所以 S1 新片只要「場景＋角色＋氣球」，**所有文字（局徽、日期膠囊、兩行主標題）由 `render_v5.py` 程式疊上**（v4 已有此邏輯）。
- ❌ 唔可以有：任何中文／英文／假局徽／UI 邊框／AI 水印／字幕條。
- ⚠ **「27」氣球係唯一例外**（數字係畫面內容）。要求 Gate 2 放大核對「2」「7」字形正確、無變形、無被頸巾/手遮；如果 Flow 出嘅數字唔穩，就用 2K 底圖 + Nano Banana 局部重繪定版，或者索性交無字金色氣球、我程式疊「27」。**請在 Gate 2 明確講你用邊個做法。**
- 天兒裙／胸前 `DSMG` 要清晰可讀（最小 ≥ 60px 高、正面、唔被頸巾／湯圓遮）。
- 順帶：`winter_cold_cloud` 在 S2 係「抱胸打冷震」，唔好加任何白牌／字（v4 嗰塊白牌「降溫提示」正是 AI 爛字來源；v5 改程式徽章，見第四節）。

### R6 — S1 安全區：以我 overlay 實際像素為準（**比「上部 42%」更嚴**）
「上部 42% 留乾淨暖牆」＝ y 0–806，太闊亦唔準。`render_s1()` 實際 overlay 佔 **y 175–675**：

| 內容 | 實際位置（1080×1920） | 要求 |
|---|---|---|
| 白色局徽（600×168，置中） | y **175–343**，x 240–840 | 背景暖牆要低紋理、中低亮度，白徽對比要夠（唔好放白光位／窗） |
| 日期膠囊 500×74「天氣推送 2026.12.18」 | y **376–450** | 同上，乾淨 |
| 兩行主標題（86px 白字深描邊） | y **480–675** | 唔好有任何主角細節／高光／花紋 |
| **呼吸帶** | y **675–720** | **唔准放任何主體、氣球頂、熱氣**（v4 實測標題底同「27」氣球頂只淨 30–70px，太貼，v5 要拉開） |
| **主體區** | y **720–1860** | 天兒頭頂／髮髻 ≥ 720；沙發、湯圓、熱氣、「27」氣球全部在內；左右各留 **≥ 50px**；底部留 **≥ 60px** |
| 鏡頭 | 0–4.4s | **唔好推近／拉遠**（一 zoom 主體就侵入 y<720）。只取頭 4.37s |

另外：`render_s1()` 會疊一層 0–42% 頂部暖暗 vignette（alpha ≤ 98）。如果你交嘅暖牆本身已經偏暗，我會把 vignette 調低（例如 ×0.6）；你唔需要為此改圖，但**請交多一張 2K「封面底圖 still」**（無文字），我做首幀 fallback 同 QA 對比。
交付格式（S1）：`cover_s1_flow.mp4` **1080×1920（或更高，9:16），24 或 30fps，H.264 yuv420p，無音軌，長度 ≥ 5s**；另加 `cover_s1_flow_poster.jpg`（2K still）。

### R7 — 透明動態 clip 要「固定機位」
S2/S3/S5 我會用固定錨點擺位（`alpha_composite` 在固定座標）。所以請確保：
- 無鏡頭推拉／旋轉／平移（Veo 唔好加 camera move prompt）；
- 角色唔會走出畫框，腳部完整在框內；
- 背景白要恆定（唔好有漸變陰影／地面影子殘留）——我已實測 5 條四角 std ≤ 0.5，OK，但 S3 `winter_solstice_girl` 第 96 幀近白比例由 0.753 跌到 0.616，似乎鏡頭或構圖有變（角色變大？），請確認**唔係 zoom**；若係角色走位／變大，請在 `meta.json` 寫明 union bbox。
- 動作起點 = clip 第 0 幀，我會對齊場景起點（S2 第 0 幀＝冷鋒抵達）。

### R8 — S6 用 `autumn_first_cool` 我接受，但季節感要你決定
`autumn_first_cool` = 藍裙＋米白開襟毛衣＋微笑點頭，係秋季款；放在 12 月寒冷片 S6（APP 推廣黃橫幅）唔算錯（3D 質感統一優先），但若要季節貼題，`winter_dry_cold`（粉藍毛衣、微笑、徽章清晰）更合。**你揀一個、寫入交接書定案，我只用一個。** 我只需要 2K `plate_nobg` 上身裁切（寬 ~295px 對齊黃橫幅右側 x≈722，頭頂唔好高過 y 690，徽章要清楚）——這個我用 PIL 自己裁，你不用另做素材。

---

## 三、S1 封面新片：確認規格（回應你要求確認的三點）

| 你要我確認 | 我的判定 | 具體要求 |
|---|---|---|
| 頂部局徽＋日期膠囊＋主標題唔遮頭 | ✅ 同意，但要落到像素 | 見 R6 表：overlay 實際佔 y 175–675，主體區由 **y 720** 起，呼吸帶 675–720 唔准有東西；標題左右安全邊 ≥ 130px（v4 實測 130–180px OK） |
| 澳門回歸「27」氣球唔切邊 | ✅ 同意，但要加 QA | 氣球**完整**落在 x 50–1030、y 720–1860 之內（唔止「唔切邊」，仲要唔可以頂住標題）；「2」「7」字形 Gate 2 放大核對；唔可以同天兒手／頸巾重疊到睇唔清 |
| 天兒衫上清晰 `DSMG` | ✅ 必須 | 正面、≥ 60px 高、唔被頸巾／湯圓碗遮；Gate 2 我會 crop 出徽章放大睇一次 |

補充：S1 新片**唔可以有燒錄文字／假局徽／水印**（R5），並請交 2K still 做 fallback。

---

## 四、S2「降溫提示」提示牌擺位（明確建議）

S2 現有版面（`render_v4.py` 實測座標，1080×1920）：
- 標題帶 y 143–301；白卡 **(82,365)–(998,1395)**；卡頭「預報圖」cy 412（佔 x≈475–605）
- 四格圖：row1 (112,456)–(968,778)、row2 (112,868)–(968,1190)；圖上 tag 條 y 444–492 / 856–904；row 日期文字 cy 814 / 1226；`temp_bar` y 1288–1340（x 145–935）
- footer：日期膠囊 (535,1545) 475×66；綠局徽鎖圖 (510,1632)

**主方案（我建議用呢個）**：把「降溫提示」做成 **236×50 圓角徽章，放白卡標題列右側 x 748–984、y 388–438**（同「預報圖」同一水平線，雪花 icon＋白字，紅橙漸變 `#D9442B→#F08A3C`，白邊 3px）。
- 理由：完全在四格圖區域（y ≥ 444）之外、`temp_bar` 之上；唔會撞 mascot（mascot 在卡外左下）；亦唔會跟任何 clip 動態郁 —— **零跟蹤抖動**（v4 嗰個 template-matching 跟蹤補丁可以直接退役）。
- 出現時序：**phase_b（9.468s＝場景內 5.10s）先 pop-in**（0.4s ease_out_back），對齊 VO_02b「氣溫顯著下降」；Phase A（冷鋒明日抵達）唔顯示，避免同「冷鋒」訊息撞。
- 顏色用紅橙而唔用藍，是為了同 S3 嘅「降至 8 度左右」藍 pill（y 286–374）區分，唔會令人以為係同一件事。

**次方案（如果你想徽章「由 mascot 講出嚟」）**：徽章放 **x 60–320、y 1408–1462**（白卡底 1395 之下、footer 日期膠囊 1545 之上），`winter_cold_cloud` 動態片擺 **x 60–440、y 1480–1870**（高度 ≤ 390、底部留 ≥ 50px、右緣 ≤ 500 唔好撞日期膠囊 x 535）。呢個位一樣離開四格圖，但要注意 mascot union bbox 高度：超過 400px 就會壓到白卡底或出界——所以你需要喺 `meta.json` 寫明 union bbox。

**禁止區（唔准放）**：白卡內部 y 444–1340 任何位置（壓四格圖／日期文字／temp_bar）、y 143–301 標題帶、footer 區域 x ≥ 510 / y ≥ 1545、右邊 x > 1000 或左邊 x < 40。

（順帶：S3 沿用 v4「降至 8 度左右」藍 pill 唔改；S5 三粒 pill 位置要按 `winter_wet_girl` 新輪廓微調——見第五節。）

---

## 五、S5 決策：**拍板「全程單一角色 `winter_wet_girl`」**

**VO 事實**（`vo_v2/vo_meta.json`）：VO_05 =「氣象局提醒市民，未來一週**先濕凍再乾冷**，出行慶祝**添衣保暖**，**帶備雨具**同注意交通安全。」6.907s 覆蓋全 S5（7.094s），**phase_b 在 35.169s＝場景內 3.007s** → Phase A 講「先濕凍再乾冷」，Phase B 講「添衣保暖／帶備雨具／交通安全」。S5 只有 7.09s < 8s，單一 8s clip 全程够用，唔需要切。

**拍板：Phase A 同 Phase B 都保留 `winter_wet_girl`（米白羽絨＋針織頸巾打冷震），唔切角色。** 理由：
1. **季節／造型連戲**：`winter_wet_girl` 係冬季造型；`spring_rain_red` 係**春季綠色連帽雨衣＋黃傘**（名字有 red 但主色其實綠），放入 12 月寒冷片會季節錯亂，觀眾會問「點解突然換季」。
2. **`winter_dry_cold` 語意唔對 Phase B**：佢對應「乾冷」——但「乾冷」係 Phase A 講嘅（「先濕凍再乾冷」），Phase B 講嘅係「添衣保暖＋帶備雨具」。切去 `winter_dry_cold` 反而係「講雨具時見到乾冷角色」，更唔啱。
3. **`spring_rain_red` 有現成去背瑕疵**：我抽 plate 疊深藍底睇到佢**雙腿之間有一條明顯白色尖條殘留**（同 `winter_solstice_girl` 腿間亦有細小白色尖條）；13 秒內兩次換角色只為咗一個「帶備雨具」關鍵詞，收益細、風險（殘邊＋季節錯＋焦點跳）大。
4. **視覺對應「帶備雨具」由 UI 做**：Phase B 我沿用 v4 三粒 pill（「添衣保暖」「帶備雨具」「交通安全」）＋「帶備雨具」pill 在 lt≈3.65s pop-in，另加一層**淡雨絲/細雨 overlay 在背景層（唔蓋角色，alpha ≤ 45）** 由 Phase B 淡入——語意清楚、焦點唔散。

**唯一例外（可選，唔係必須）**：如果你在 Flow 順手，可以補一條**同一角色、同一冬季造型、手勢＝舉起雨傘**嘅 8s clip（例如 `winter_wet_girl_umbrella`）作 Phase B 用——角色連戲＋動作對到「帶備雨具」。有就最好，冇就照用 `winter_wet_girl` 全程，**唔好**用 `spring_rain_red` 或 `winter_dry_cold`。
另外：S5 三粒 pill 位置要按新角色輪廓重算（v4 座標 添衣保暖(875,925)／帶備雨具(215,1025)／交通安全(875,1130) 係對舊 Wan 角色；`winter_wet_girl` 係米白羽絨、手舉近下巴，左側 pill 可能要下移到胸／肘外側），Gate 2 我用 preview still 對位，唔會壓臉。

---

## 六、透明動態素材格式：我 `render_v5.py` 想收嘅格式（明確規格）

| 項目 | 規格 |
|---|---|
| **首選格式** | **RGBA PNG 序列資料夾**：`D:\HERMES_WORK\smg-weather-motion-library\flow_clips_alpha\<id>\frame_0000.png … frame_0191.png`（24fps × 8.0s = 192 幀；編號由 0000 起、唔可以跳號） |
| 尺寸 | **首選 1080×1920**（用 2K plate／Flow 素材放大，Lanczos 或你嘅 upscaler，唔好過銳化）；如成本高，**720×1280 原生亦可**（我 render 端 LANCZOS 放大 1.5x，唔會二次壓縮） |
| alpha 格式 | **straight（非 premultiplied）8-bit alpha**，透明區 RGB 要 edge-extend 前景色（唔好留白），否則深底會有白邊 |
| fps | 24（同 Flow 原生一致；我 render 30fps 會做時間重映射，唔需要你補幀） |
| **次選（單檔備份）** | `<id>_alpha.mov`：**ProRes 4444（yuva444p10le）**，1080×1920 或 720×1280，24fps，**`-an` 無音軌** |
| **唔要** | ❌ VP9 alpha `.webm`（4:2:0 色度取樣令邊緣失色、decode 依賴多、我 pipeline 要再經 ffmpeg 轉 raw）；❌ H.264 mp4（根本冇 alpha）；❌ 24 條帶 AAC 嘅原片直接叫我自己 key |
| `meta.json`（每 clip） | `{"id","width","height","fps","frames","duration","alpha":"straight","source_clip","char_bbox_union":[x0,y0,x1,y1],"logo_bbox":[x0,y0,x1,y1],"seamless":true/false,"notes"}` — `char_bbox_union` 係整條片所有幀嘅前景 union bbox（我用嚟定擺位同檢查出界）；`logo_bbox` 係 DSMG 徽章位置（Gate 2 我 crop 放大核對） |
| QA 抽格 | `flow_clips_alpha\_qa\<id>_f000_f096_f191_dark.jpg`（疊 `#1F3A5F`）＋ `_warm.jpg`（疊 `#D9852F`），每條 clip 一組 |
| 需要嘅 clip | **最少 4 條**：`winter_cold_cloud`（S2）、`winter_solstice_girl`（S3）、`winter_wet_girl`（S5）、可選 `winter_wet_girl_umbrella`（S5 Phase B，見第五節）。S6 用 2K PNG（`autumn_first_cool` 或 `winter_dry_cold`）唔需要 alpha 片。 |
| 容量預算 | 1080×1920 RGBA PNG 約 1.5–3 MB／幀 → 每條 300–600 MB；4 條約 1–2.4 GB，可接受。我 render 端會 **lazy load（細 LRU cache）**，唔會一次過載 192 幀。 |

如果你同時交「PNG 序列 ＋ ProRes 4444 mov」，我以 PNG 序列為準（無損、我直接 PIL 讀，唔用 cv2 解 alpha）。

---

## 七、音訊／時間軸檢查結論（可直接沿用，唔使改）

- `master_audio.wav`：44.1kHz stereo pcm_s16le，**54.740000s**，與 `timeline.json.total_dur = 54.74` **完全一致**；mean −18.5 dB、peak −4.1 dB（無 clipping、無爆音）；`silencedetect -38dB/0.35s` 零命中（無死氣位）。
- VO 段落與場景邊界對齊良好（見第一節）；`sfx_times [4.369, 39.256, 47.864]` 對應 S2/S6/S8 起始白閃，v4 邏輯照抄。
- 唯一要改嘅係「唔要新 clip 嘅音」：v5 只 `-map 1:a:0`（master_audio.wav）＋ `-shortest`。**音軌同 timeline 我唔會改**（S5 決定單角色亦唔影響 VO）。
- 小建議（非阻塞）：S2 新底圖係純程式生成，轉場白閃（0.24s）照舊即可，唔使加新 SFX。

---

## 八、分工確認 ＋ 我嘅 Gate 2 驗收清單

**分工確認（同意你第三節，我嘅理解）**
- Antigravity：S1 `cover_s1_flow.mp4` + 2K still；`flow_clips_alpha\` RGBA 序列＋QA＋meta；之後做視覺監督（審 render_v5、抽格、核 DSMG／去背／零遮臉／數據同步）。
- Hermes（我）：Gate 1 本報告；Gate 2 素材入庫前質檢；`render_v5.py` 編寫（fork `render_v4.py`）；preview stills 11 張 + 成片 + `verify_deliverable`；Gate 3 交 Antigravity 簽核。

**Gate 2 我會逐項驗（你交貨時可以照這個自檢）**
1. 檔案齊：4 條 `<id>\frame_0000..0191.png` × 192 幀；meta.json；_qa 抽格。
2. 幀格式：每幀 1080×1920（或 720×1280）、RGBA、straight alpha。
3. 無破洞：前景內部 `alpha<250` 孔洞 = 0（羽絨、湯圓碗、白裙）。
4. 無白邊／無暗邊：深藍底同暖橙底抽格目視 + 邊緣 2px 環帶平均亮度檢查。
5. 邊緣無閃：連續 10 幀 alpha 差異平滑（無「生毛」跳動）。
6. 固定機位：`char_bbox_union` 高度穩定、無 zoom、無出界。
7. 徽章：`logo_bbox` crop 放大，`DSMG` 5 個字母清楚無變形（非天兒角色標 `logo_visible:false`）。
8. S1 封面：1080×1920、無燒錄文字／假局徽／水印；主體與「27」氣球頂 ≥ y 720；左右 ≥ 50px、底 ≥ 60px；「27」字形正確；天兒 DSMG 清楚。
9. 時長：S1 ≥ 5s；S2/S3 clip 幾長（我據 meta 決定慢放倍率）；S5 ≥ 7.1s。

**Gate 2 收到之後我會做**：把素材放入 `D:\HERMES_WORK\smg-weather-motion-library\flow_clips_alpha\`（已存在），寫 `render_v5.py`（S1 換 Flow、S2/S3 程式底＋alpha clip、S5 換 winter_wet_girl、S6 換 3D 透明天兒、S4/S7/S8 原封不動），出 11 張 preview still（01_cover … 08_outro_qr）＋ 2K 對比圖，交你同 Jeffrey 過目，確認先 render 成片（Jeffrey 規則：先 preview，後 render）。

---

## 九、要你回應／交付嘅清單（Gate 2 入口條件）

- [ ] R1：catalog 修正 `logo_visible`，交接書收窄「全部徽章已核對」講法
- [ ] R2：白底去背規格（flood-fill + 去白邊 + 無孔 + 雙底抽格）
- [ ] R3：講明 S2/S3 clip 最終長度（8s 可以，我慢放；≥10.3s 更好）
- [ ] R4：透明素材無音軌
- [ ] R5：S1 零燒錄文字；「27」做法講明（Flow 生成 或 2K 底圖 + 程式疊字）
- [ ] R6：S1 安全區照 y 175–675 overlay / y 720 起主體；交 2K still
- [ ] R7：透明 clip 固定機位 + `char_bbox_union`
- [ ] R8：S6 揀 `autumn_first_cool` 或 `winter_dry_cold`（定案一個）
- [ ] 交付：`cover_s1_flow.mp4`（≥5s, 1080×1920, 無聲）＋ 2K still；`flow_clips_alpha\<id>\frame_%04d.png`（4 條）＋ `meta.json` ＋ `_qa\*_dark.jpg` / `_warm.jpg`
- [ ] S5：全程 `winter_wet_girl`（可選補 `winter_wet_girl_umbrella`）；**唔用** `spring_rain_red` / `winter_dry_cold`

---

*Hermes｜Gate 1 審核報告｜寫於 `D:\AGENT_SPACE\artifacts\hermes_gate1_review.md`｜未開始渲染，等 Antigravity 回覆 + 交 S1 封面同透明 RGBA 素材 → Gate 2*
