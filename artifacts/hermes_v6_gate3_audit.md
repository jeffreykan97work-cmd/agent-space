# Hermes｜v6 廣告級導演剪輯版 — Gate 3 獨立終審報告

- 審核對象：`D:\HERMES_WORK\ag_learn_video\out\smg_weather_push_20261218_v6_agency.mp4`（Antigravity Gate 2 交付）
- 對照文件：`antigravity_v6_delivery.md`、`hermes_v6_audio_and_audit.md`、`timeline_v6.json`（我交付版）
- 審核人：Hermes｜時間：2026-12-19
- DISPATCH: LOCAL-整合（全部數字由我自己量：ffprobe / ffmpeg decode / ebur128 / zxing-cpp / 逐幀抽格 + 目視 + 讀 Remotion 原始碼對照時間）
- **結論：FAIL（條件式）—— 技術規格全 PASS（1080×1920/60fps/3362 幀、−14.0 LUFS、TP −1.8 dBTP、零解碼錯誤、QR 5/5 可解），但有 1 項 P0（S3「最低約」巨字顯示非真實最低值）＋ 4 項 P1 要修先可以正式交 Jeffrey。全部修法都可以「音訊重切 + Remotion 局部修正」在 15–30 分鐘內完成，唔需要重做設計。**

---

## 一、客觀量測（我自己跑，唔信交付表）

| 項目 | 實測 | 判定 |
|---|---|---|
| 檔案 | 45,421,706 B（43.3 MiB），mtime 2026-12-19 22:26 | — |
| 容器 | mp4 (isom)，duration **56.085333**（video 56.033333 + audio AAC 尾墊 52ms） | ✅ |
| 影像 | **h264 High@L4.2**、**1080×1920**、**60/1 fps**、**3362 frames**、**yuvj420p**（full-range JPEG 旗標）、bitrate 6,154,392 bps | ⚠ yuvj420p（見 P2-1） |
| 音訊 | **AAC-LC 48 000 Hz stereo，317,375 bps**，nb_frames 2629，start_time 0.000 | ✅ |
| 容器 bitrate | 6,478,942 bps | ✅ |
| **全片解碼** | `ffmpeg -v error -i … -f null -` → **0 error / exit 0**（3362 幀 + 音軌完整解出） | ✅ |
| **EBU R128** | **I = −14.0 LUFS**、LRA **1.6 LU**、**True Peak −1.8 dBFS** | ✅（目標 −14.0 / TP ≤ −1.5） |
| volumedetect | mean **−17.6 dB**、max **−2.0 dB**（無 clipping） | ✅ |
| 音軌來源比對 | 解出 mp4 音軌與我交付母帶（md5 b8fb1554…）做 FFT 互相關：**corr 0.99991**、殘差 −55 dB（即同一母帶） | ✅ 內容一致，**但 offset +42.67 ms**（見 P1-1） |

---

## 二、聲畫同步（逐事件實測，frame 為 60fps）

方法：先按 timeline_v6.json 逐個 cue frame 抽格（含 ±1 幀），再用 ffmpeg 逐 4 幀掃 S5/S6/S8 做畫面變化偵測 + 讀 Remotion 原始碼 (`v6_remotion/src/scenes/*.tsx`, `components/GlassUI.tsx`) 對照。

| 事件 | timeline cue | 畫面實測 | 差值 | 判定 |
|---|---|---|---|---|
| whoosh 1（S1→S2） | f249 | 場景切換 f249（f248 仍 S1+白光） | 0 幀 | ✅ |
| whoosh 2（S3→S4） | f1480 | 切換 f1480 | 0 幀 | ✅ |
| whoosh 3（S5→S6） | f2439 | 切換 f2439 | 0 幀 | ✅ |
| whoosh 4（S7→S8） | f2957 | 切換 f2957 | 0 幀 | ✅ |
| S2 降溫提示 badge | f654 | f653 未有、f654 仍未見、**f655 出現**（spring 由 scale 0 起） | **+1 幀** | ✅（≤2） |
| S3 七日 marimba × 7 | 1070 / 1095 / 1120 / 1146 / 1171 / 1196 / 1221 | 折線第 1–7 點分別在 f1069–1070 / 1095 / 1120 / 1146 / 1171 / 1196 / 1221 出現 | 0 ~ −1 幀 | ✅ |
| S3 `ice_chime_8c` | f1171 | 8°C 鎖定（黃字發光 + 冰晶）f1171 起 | 0 幀 | ✅ |
| S4 scrubber 12/25 | f1768 | 滑軌文字切換由 f1768 起始（底塊滑動至 f1774 完成） | 0 幀 | ✅ |
| S4 scrubber 12/26 | f1848 | 同上，f1848 起 | 0 幀 | ✅ |
| S5 三粒 pill | 2214 / 2309 / 2371 | 視覺由 cue+1~3 幀起 spring 展開（f2220 已見「添衣保暖」、f2315 見「帶備雨具」、f2376 見「交通安全」；f2213/f2214 格仍近乎 0 opacity） | **+2 ~ +5 幀**（完全展開 +12~14 幀） | ⚠ 邊緣（見 P2-2） |
| **S6 三個 QR pop** | 2677 / 2695 / 2713 | QR 卡實際**彈出**時間：本地 appear=42/58 → **f2481 / f2497**（zxing 首次解到 f2484 / f2500）；cue 2677/2695 只係 already-visible 卡片嘅 **pulse 放大**（`popBeat`），cue 2713 對應底部「iOS · Android · HarmonyOS 搜尋…」膠囊（本地 264 → f2703 起） | **−196 / −198 / −10 幀** | ❌ **P1-2** |
| **S8 三個 card pop** | 3021 / 3120 / 3222 | 卡實際彈出：本地 20/38/56 → **f2977 / f2995 / f3013**（zxing 首次解到 2980/3000/3016）；cue 3021/3120/3222 只係 `beatScale()` 4.5% 放大 pulse | **−44 / −125 / −209 幀** | ❌ **P1-2** |
| 音軌整體 vs 畫面 | 0 | 解出 mp4 音軌相對母帶 **+2048 samples = +42.67 ms = 2.56 幀** | **+2.56 幀** | ❌ **P1-1** |

> 註：S5 pill 嘅 cue→視覺起始 2–5 幀係 spring easing 造成（`TipGlassPill`：`local<−1 return null`，scale 0.72→1），觀眾唔會覺得遲；我唔當缺陷，只記錄。

---

## 三、QR 解碼（zxing-cpp，直接解成片抽格，非源圖）

| 場 | 內容 | 解出結果 | 判定 |
|---|---|---|---|
| S6 | 卡 1「官方網站 · App 下載連結」 | `https://www.dsmg.gov.mo/` | ✅ |
| S6 | 卡 2「華為 AppGallery」 | `https://appgallery.huawei.com/#/app/C116495803` | ✅ |
| S8 | 卡 1「微信公眾號」 | `http://weixin.qq.com/r/aRDw6JDEwM2-rdSL90V7` | ✅ |
| S8 | 卡 2「Telegram」 | `https://t.me/s/macaosmg/117` | ✅ |
| S8 | 卡 3「氣象局官方網站」 | `https://www.dsmg.gov.mo/` | ✅ |

- 解碼喺 **23 個抽格**（f2520、f2676–f2740、f3020–f3358）全部成功；另有掃描（每 4 幀）確認首次可解碼時間 S6 f2484 / f2500、S8 f2980 / f3000 / f3016。
- **真實性核對（冇亂估）**：我用 zxing 反解官方 crop — `qr_web.png` → `https://www.dsmg.gov.mo/`、`qr_wechat.png` → `http://weixin.qq.com/r/aRDw6JDEwM2-rdSL90V7`、`qr_huawei.png`（8× 放大解）→ `https://appgallery.huawei.com/#/app/C116495803` **三者與成片完全相同**；`qr_telegram.png` 裁圖太細（module 4px）解唔到，但 `t.me/macaosmg` 我上網核實係「澳門地球物理氣象局頻道」官方帳號 ✓（payload `/s/macaosmg/117` 指向該頻道貼文，可行；如要最乾淨可考慮改用 `https://t.me/macaosmg`，屬 P2）。
- **iOS / Android**：源圖只 ~47px（module 3–4px），無法還原亦無從核實 URL。**我同意 Antigravity 用文字膠囊「iOS · Android · HarmonyOS 搜尋『澳門天氣』」**（f2713 起出現），並確認片中**冇**任何偽造／臆測嘅 iOS/Android QR。→ 做法正確，唔可以自己生成連結 QR（未經局方核實）。
- 建議（非阻塞）：向局方拿 iOS/Android 高清 QR 原圖，下版補回；同時 Telegram payload 若要更穩可請局方確認官方 QR 原意。

---

## 四、逐場內容／文字／數據核對（抽 97+ 格，含全部 cue ±1 幀）

### 4.1 官方數據（對 vo[].text 同官方 7 日預報）
| 檢查 | 結果 |
|---|---|
| S3 七日折線卡 最高溫 | **18, 20, 19, 15, 15, 18, 20** ✅ 與官方一致（f1221/f1300 全出；f1171 前五日 18,20,19,15,15 一致） |
| S3 最低溫 | **14, 16, 11, 9, 8, 11, 15** ✅ |
| S3 日期／星期 | 12/17(四)、12/18(五)、12/19(六)、12/20(日)、12/21(一)、12/22(二)、12/23(三) ✅（我 Python 驗 2026 日曆） |
| S3 高亮 | 「最低 8°C 左右」＋巨字「最低約 8°C」；**冇把「冬至」貼落 12/21** ✅（P0-3 已修） |
| S4 日期／星期 | 滑軌 12/24(四)、12/25(五)、12/26(六) ✅；地圖「24日/25日/26日」與 highlight 同步 |
| S2 四格 | 2026 12月19日 早上8時 / 晚上8時 ✅；四格標籤「10米風場及降水」「2米氣溫」「澳門」正確；風場流線粒子**冇遮**「澳門」標記 |
| 日期膠囊 | S2–S5 = 「天氣推送 2026.12.18」✅ 一致；**S1 = 「澳門氣象推送 2026.12.18」** → P1-3 |
| 官方名／局徽 | 「澳門特別行政區政府 / 地球物理氣象局」「Governo da Região Administrativa Especial de Macau / Direcção dos Serviços Meteorológicos e Geofísicos」全對（ç 保留）；S1/S2–S5 用**區徽**＋DSMG 鎖圖、S6/S8 用**區徽**＋署名，冇當成「局徽」亂用、冇改色／拉伸 ✅ |

### 4.2 **P0-1｜S3 右上「最低約」巨字顯示非真實最低氣溫（要修）**
實測逐格（原像素裁圖 + 逐格讀）：
- **f893 → f1060**：由 **20 一路倒數到 14**（20 f893–905｜19 f911–935｜18 f941–960｜17 f970–990｜16 f1000–1020｜15 f1030–1050｜14 f1056–1069）。即 **f893–f1055（約 2.7 秒）畫面打住「最低約 20 / 19 / 18 / 17°C」**——呢幾個數字**唔係任何一日嘅最低氣溫**（官方最低只有 14,16,11,9,8,11,15；20 係 12/17 及 12/23 嘅**最高**溫）。官方機構片出「最低約 20°C」係事實錯誤。
- **f1070–f1119（0.83s）**：圖表只畫到 12/17（最低 14°），**巨字卻顯示 16°C**（16 係 12/18 嘅值）。即 14→16 跳升，同圖表唔同步。
- f1120–f1145 顯示 11（＝12/19）✅；f1146–f1170 顯示 9（＝12/20）✅；f1171 起 8 並鎖定（＝12/21）✅（之後 f1196/f1221 保持 8 屬設計上「鎖定最低 8°C」）。

**根因（Remotion 源碼 `src/scenes/Act1And2.tsx` L506–517）**：
```ts
let heroTemp = 16;
if (globalFrame < tickFrames[0]) {
  heroTemp = Math.round(interpolate(frame, [0, tickFrames[0]-s3Start], [20, 14], {extrapolateRight:"clamp"}));
} else if (globalFrame < tickFrames[2]) { heroTemp = 16; }   // ← 一 tick 早咗：tick1 之後應該係 14
else if (globalFrame < tickFrames[3]) { heroTemp = 11; }
else if (globalFrame < tickFrames[4]) { heroTemp = 9; }
else { heroTemp = 8; }
```
**修法（改 3 行、重 render 即可）**
1. 開場倒數改為 **16 → 14**（或直接固定 14，唔倒數）：`interpolate(frame,[0,tickFrames[0]-s3Start],[16,14],…)`；想保留「滾動感」就 `[14,14]` 唔郁，或改 roll 8→14 反向。**唔可以**再出現 17/18/19/20。
2. 加返 tick1→tick2 嘅 14：
```ts
else if (globalFrame < tickFrames[1]) heroTemp = 14;
else if (globalFrame < tickFrames[2]) heroTemp = 16;
```
3. （可選）加 caption「最低約」保留 ✓，但「14→16」唔好再回彈。

### 4.3 其他視覺／文字問題
- **P1-3｜S1 日期膠囊文案唔一致**：S1（f15–f248）寫 **「澳門氣象推送 • 2026.12.18」**，S2–S5 footer 寫 **「天氣推送 2026.12.18」**（v4/v5 標準）。二選一統一（建議全部「天氣推送 2026.12.18」）。
- **P1-4｜Hero 3 胸前 DSMG 徽章仍 ~45–54px**（`v6_hero3_solstice_terrace.jpg`，未重出）：放大後 S/M/G 黏連；f1171 / f1300 抽格目視可辨但唔銳利。要麼重出 hero3（prompt 加大徽章／正面），要麼喺 Remotion 疊官方矢量徽章（需對位）。Hero 1（~70px）可接受。
- **P2-3｜S3 標題「回歸至冬至最低氣溫」**：官方 VO 係「回歸至冬至**期間**」，畫面漏「期間」會讀成動詞「回歸至」。建議改「回歸至冬至期間 最低氣溫」或「回歸紀念日至冬至 最低氣溫」。
- **P2-4｜S3/S4/S8 交叉淡化重疊**：f1240（S3 phase_b）、f1767、f1847 為新舊標題同時 50% 疊字（各約 12–18 幀）；S4 兩個 tick 前 1 幀已開始淡化（f1767/f1847）。屬刻意 fade，但中文字疊字可讀性差，建議改「舊 6 幀先淡出、再 6 幀淡入新」。
- **P2-5｜S8「華為 AppGallery」** 中英混寫；官方品牌寫法「HUAWEI AppGallery」或「華為應用市場」。
- **P2-6｜S6 手機 UI 小字**「大潭山站 · 晴朗」等 26px 以下文字在 0.62 縮放先朦；原片 1080 應可讀，僅提醒別再縮小。
- **P2-7｜S7 海報內嵌 4 個 QR** 係官方海報原圖一部分（size <140px，唔預期可掃）；S7 另有清晰網址條，OK。
- **P2-8｜Hero 5 冇藍圖寫嘅「呼白氣」**（Antigravity 已自認），非必要。
- 其他 OK：S1 標題壓窗框／藍天對比**足夠**（白字＋深描邊／陰影，f60/f140/f220 清晰，我覆核過 ✅）；S1 天兒 DSMG 清楚、27 氣球完整未切邊；S2 雲朵唔撞卡片／footer、無白邊；S3 天兒唔遮圖卡；S5 天兒全身、彩虹襪、藍鞋完整、三粒 pill 只在上半天空帶／右側空位，**唔遮臉／徽章／手／傘／腳**；S6 兩個 QR 350px、S8 三個 QR 316–340px，白卡＋quiet zone 足夠、無反光／透視遮蓋，版面無重疊；footer 局徽＋署名無遮擋；尾段 fade（f3358）正常、無黑屏破圖。

---

## 五、缺陷總表（P0 / P1 / P2）＋ 修法

### P0（必須修，唔修唔可以交）
| 編號 | 問題 | 位置 | 修法 | 需否重 render |
|---|---|---|---|---|
| **P0-1** | S3「最低約」巨字：開場 2.7s 倒數經 20/19/18/17°C（非真實最低溫）；tick1 後 f1070–1119 顯示 16°C 而圖表只畫到 14°C | `Act1And2.tsx` L506–517 | 見 §4.2 三步（倒數改 16→14 或固定 14；加 `else if (globalFrame < tickFrames[1]) heroTemp = 14;`） | **要**（S3 重 render；全片 Render ~1–2 分鐘） |

### P1（強烈建議一併修，全部低風險）
| 編號 | 問題 | 實測 | 修法 | 需否重 render |
|---|---|---|---|---|
| **P1-1** | 成片音軌相對母帶遲 **+2048 samples = +42.67 ms（2.56 幀 @60fps）**；AAC edit list `media_time=0`（無 priming 修剪），audio stream 2692096 samples（多 2496） | 係；我試過 remux：`ffmpeg -i v6.mp4 -i master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 -shortest -movflags +faststart` → **offset 0 samples、duration 56.033s、45.35 MB**（喺 `D:\HERMES_WORK\_v6_remux_test.mp4`） | **重 mux 音訊**（10 秒，video 免 re-encode、零畫質損失）；或 Remotion 車完之後用呢條 ffmpeg 指令 finalize | 否（只 remux） |
| **P1-2** | S6 / S8 pop 音唔係配「卡片彈出」：QR/card 實際早 0.7–3.5 秒出場，cue 只觸發 4.5% 放大 pulse | S6 −196/−198/−10 幀；S8 −44/−125/−209 幀（詳見 §二） | 二選一：**(A)** `appear` 直接等於 cue（S6 qrs: local 238/256/274；S8: 64/163/265），接受 S8 官網卡只剩 2.3s 掃描時間；**(B)** 保留早出場，但把 `beatScale` 加大到 1.09 + 邊框發光 20 幀，令 pulse 成為明顯視覺事件，同時我在音軌把 3 個 pop 各提前 –40 幀（S6）/ –60 幀（S8）對齊「膠囊／標題出現」。**我建議 (B)**（保留掃碼時間，只改 Remotion 一個函式 + 我重出音軌）。 | (A) 要；(B) 要（改 pulse）+ 我重出音軌 |
| **P1-3** | S1 日期膠囊「澳門氣象推送」≠ 其餘場「天氣推送」 | f15–f248 vs f700/f1300/f2250 | `Scene1WindowHook` 改字「天氣推送 2026.12.18」 | 要（與 P0-1 同一次 render） |
| **P1-4** | Hero 3 胸前 DSMG 徽章 ~45–54px（未達 ≥60px），放大黏連 | f1171 / f1300 / hero still | 重出 hero3（prompt：徽章更大更正、或正面特寫後裁切）或 Remotion 疊官方矢量徽章 | 要（同次 render） |

### P2（可接受 / 下次改善）
- **P2-1** `yuvj420p`（full-range JPEG 旗標）：社交平台上載一般可接受，但部分播放器會偏色／過曝。如要最穩：finalize 時 `ffmpeg … -vf scale=in_range=pc:out_range=tv,format=yuv420p -c:v libx264 -profile:v high -level 4.2 -crf 17 -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709`（可以同 P1-1 remux 一次過做，但會再 encode 一次影像）。或下次 Remotion 用 `Config.setVideoImageFormat("png")` + `--pixel-format=yuv420p`。
- **P2-2** S5 pill 由 cue+2~5 幀才可見（spring scale 0→1）：可接受；如要更貼可將 `spring` stiffness 185→260。
- **P2-3** S3 標題「回歸至冬至最低氣溫」漏「期間」→ 建議「回歸至冬至期間」。
- **P2-4** 三段 fade 叠字（f1240 / f1767 / f1847）建議「先淡出再淡入」。
- **P2-5** 「華為 AppGallery」→「HUAWEI AppGallery」。
- **P2-6** S3 巨字鎖 8°C 後 f1196/f1221 唔再跟 12/22(11°)、12/23(15°)（設計上 lock，可接受，但如加 caption「最低 8°C 左右」就冇歧義 —— 已經有 ✅）。
- **P2-7** S7 海報內嵌 QR 唔可掃（官方原圖）；已有清楚網址條，可接受。
- **P2-8** Hero 5 冇「呼白氣」。
- **P2-9** Telegram QR payload `t.me/s/macaosmg/117` 係頻道貼文鏈接（官方帳號正確）；如下版可換 `https://t.me/macaosmg` 更穩。
- **P2-10** iOS/Android 只有文字膠囊：**同意**，並建議下版向局方拿高清 QR 原圖補回。

---

## 六、我完成嘅檢查清單（可覆核）

1. ffprobe：見 §一（全部欄位）。
2. 全片解碼：`ffmpeg -v error -i … -f null -` → 無錯誤；`-map 0:a:0` 解出音軌 wav（`D:\HERMES_WORK\_v6_mp4_audio.wav`）做相關性。
3. ebur128 / volumedetect：−14.0 LUFS / TP −1.8 dBFS / LRA 1.6 / max −2.0 dB。
4. 抽格：**97 個必要幀**（24 個 sfx cue 各 ±1 + 場次錨點）＋額外 230+ 幀（S3 倒數序列 893–1066、S3 tick 區 1066–1261、S4 1769–1785 & 1849–1865、S5 2205–2245、S6/S8 每 4 幀掃描）。
5. QR：zxing-cpp 解 23 個成片抽格 → S6 2/2、S8 3/3；另反解官方 crop 3 張核對 payload 一致。
6. 視覺：讀完 Remotion `Act1And2.tsx`、`Act3And4.tsx`、`GlassUI.tsx` 相關段落，逐個 cue 對 code 內 local frame → 得出 §二 表。
7. 目視拼圖：`D:\HERMES_WORK\_v6_audit_montage\g1..g7`、`_v6_audit_crops\A..L`（全部保留）。

**產出檔案**：本報告 `D:\AGENT_SPACE\artifacts\hermes_v6_gate3_audit.md`；audit 圖 `D:\HERMES_WORK\_v6_audit_montage\`、`D:\HERMES_WORK\_v6_audit_crops\`；audit 幀 `D:\HERMES_WORK\_v6_audit_frames\`；remux 示範 `D:\HERMES_WORK\_v6_remux_test.mp4`。

---

## 七、建議流程（最快收尾）
1. Antigravity：改 P0-1（3 行）＋ P1-3（1 個字串）＋ P1-4（如接受重出 hero3）＋ P1-2 揀 (A) 或 (B) → `npm run render`。
2. Hermes：如果揀 (B)，我 3 分鐘內重出 `master_audio_v6_agency.wav`（只移動 S6/S8 六個 pop 時間 + 更新 timeline）並提示新 md5。
3. 最後一步：用 §P1-1 嘅 ffmpeg 指令 **remux 音訊**（+ 可選 P2-1 一次過轉 tv-range），我再跑一次 Gate 3 快檢（ffprobe + ebur128 + 音軌 offset + QR 5/5 + 3 個關鍵抽格）→ PASS 後可交 Jeffrey。

*Hermes｜v6 Gate 3 終審｜寫於 `D:\AGENT_SPACE\artifacts\hermes_v6_gate3_audit.md`*
