# 整合版 2.5.1 — 合併上游 2.5.0，保留全部自訂功能

2027-01-02；上游 `c749315b6d643364d4aad05f6a8d48316d0fb702`；程式來源 `0e673ea7a693a343f2ebcab3a6f8fa6289c0aab3`。

- **已有整合版：[Update.exe](./LeihuLiantai-windows-ai-choice-2.5.1-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.5.1-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.5.1-CleanUninstall.exe)

新增上游合唱測試版、逐句調整視窗入口；包含錄音切歌、中文歌詞標音、含句點的匯出檔名、GPU 忙碌讓路、取消影片匯出清理及播放效能修正。既有 YouTube 下載／播放清單、全部 AI／模型／對齊選擇、手動品質／並行、舊逐句工具、雙向點歌／點歌者／KEY、每首歌音量、背景音樂及 LeihuLiveVocal 自動模式均保留。合唱客席期間暫停點歌同步，避免記憶體中的客席歌曲被寫進點歌清單；離開客席恢復同步。已處理歌曲無需重新處理。

先儲存錄音並關閉練唱台，Update.exe 選原安裝資料夾；保留歌曲庫、錄音、設定、金鑰、背景音樂與配對紀錄，不重裝 Python／套件／模型。更新支援整合版 1.4.4～2.5.1，也接受同一份已完成整合版安裝上暫裝的 2.5.0／2.5.0-test1～test3；缺少原整合版安裝紀錄或 Python 時請用 Setup.exe 修復。

本檔只更新練唱台；點歌系統另在 [twitch-song-request-system](https://github.com/samael-leung/twitch-song-request-system/tree/leihu-song-request-sync) 更新到 2026.12-5。Mac 另在 `macos-upstream` 發佈上游 2.5.0 build 3。

Python 289 項中 285 通過、4 項環境限定略過；JavaScript 50 項通過。Chromium／Flask 以合成音訊驗證雙向點歌、YouTube 匯入、舊／新逐句視窗、AI／MMS 工具、BGM 暫停續播、VST 相容 HTTP 的 TALK／SING、多視窗及被遮住視窗、合唱虛擬歌曲分軌載入／播放／客席選歌限制／離房清理，無頁面錯誤。未進行跨電腦真人合唱、VST 本體、Windows GUI／實體音效裝置或大型模型推論驗收。

NSIS 安裝檔未簽章；封裝的 47 個程式檔與來源一致，SHA-256 見 [SHA256SUMS](./SHA256SUMS)。LeihuLiveVocal DLL 不需更換；沿用 AutoLink 與 8765 埠設定。

---

# 整合版 2.4.6 — 上游 2.4.5 與 VST 自動模式修正

2026-12-28；上游 `c765e19ebfc2776657cbad7d7db4d6c24d130005`；程式來源 `82aeece8876d6017e690f37db6c27d572e56a7d9`。只更新 `leihu-song-request-sync`，Mac 發佈另在 `macos-upstream`。

- **已有整合版：[Update.exe](./LeihuLiantai-windows-ai-choice-2.4.6-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.4.6-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.4.6-CleanUninstall.exe)

合併上游主唱＋合音對齊、線上時間參考、安靜段落及未唱重複句判斷、響度背景重算與最多 +24 dB、啟動／歌曲清單加速及暫存清理。保留所有舊歌詞工具（辨識語言、重新辨識、逐句面板及獨立視窗）；YouTube 下載、全部 AI／模型／對齊選擇、手動品質／並行、雙向點歌／點歌者／KEY、每首歌音量、錄音分享與背景音樂均保留。已完成的歌曲不需重新處理。

## LeihuLiveVocal 自動 TALK／SING

背景音樂繼續播放時為 TALK；練唱播放為 SING，暫停、播完或關閉視窗後回 TALK。修正被遮住的視窗停止畫面更新時不送狀態、閒置視窗覆寫練唱狀態，以及過期狀態卡住的問題。背景音樂仍在練唱時暫停、停止後原位置續播。

附上的 DLL 僅作靜態介面分析，未執行、修改或重新散布。LeihuLiveVocal/1.0 固定讀 `127.0.0.1:8765/api/overlay`，以簡化字串掃描判斷 playing；伺服器現在優先送出並隔開這個布林值，避免長歌詞截斷或其他 true 欄位誤判。**DLL 不需更換；請啟用 AutoLink，確認啟動網址是 8765。若舊程式占用該埠，先關閉舊程式再開新版。**

## 更新與驗證

先儲存錄音、關閉練唱台，再執行 Update.exe 選原安裝資料夾。適用整合版 1.4.4～2.4.6；僅覆蓋程式，不重裝 Python、套件或模型，保留歌曲、背景音樂、錄音與設定。首次安裝請用 Setup.exe。

Python 285 項中 281 通過、4 項環境限定略過；JavaScript 37 項及三個 smoke 通過。Chromium／Flask／合成音訊驗證背景播放與原位置續播、VST 相容 HTTP 狀態的 TALK→SING→TALK、自然播完、關閉視窗、多視窗與停止動畫更新、逐句調整視窗、所有 AI 對齊選擇／完成提示、YouTube 匯入／搜尋、雙向點歌與點歌者保留，沒有頁面程式錯誤。VST 本體及 Windows 原生音效裝置仍需實機驗收。

三個 EXE 完整性通過；Setup／Update 的 43 個程式檔逐一符合來源，未包含歌曲、錄音、模型、個人設定或金鑰。Update.exe：3,314,999 bytes；SHA-256 `4bb0b76a0c593276a91e741652aa471543aa91ad7a59edfcf3ebfe8bb79a2bb6`。下載 manifest 的大小與 SHA-256 已核對。

---

# 歷史：整合版 2.4.5 — 閒置自動背景音樂

2026-12-22 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有整合版：[新版程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-2.4.5-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.4.5-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.4.5-CleanUninstall.exe)

**使用方法：** 點視窗上方「背景音樂」，選擇音樂資料夾、勾選啟用，再按「儲存／重新掃描」。也可使用預設的 `background-music` 資料夾：啟用後會建立，放好音樂再掃描即可。子資料夾也會讀取，依檔名循環播放，無須匯入歌曲庫或重新分析。

沒有歌曲播放時自動播背景音樂；開始練唱、錄音或等待歌曲載入時先暫停；暫停練唱、返回歌曲庫或歌曲自然播完後，從剛才的位置續播。背景音量獨立，沿用練唱台的音樂輸出裝置。多視窗只有一個播放器，其他視窗練唱時會同步暫停。關閉視窗後會接替播放。瀏覽器若阻擋自動播放，點一下視窗或按「繼續播放」。支援 MP3、WAV、M4A、FLAC、OGG、AAC、Opus，依瀏覽器支援。

設定存於 `background-music.json`；更新保留音樂和設定。YouTube、全部 AI／對齊方式、雙向點歌同步、手動品質／並行、音量記憶、錄音、歌單及前版功能均保留。

**先儲存錄音、關閉練唱台，再執行 Update.exe，選原安裝資料夾。** 適用 Windows AI 選擇整合版 1.4.4～2.4.5。只更新程式檔，不重裝 Python、套件或模型，不需重新處理歌曲。首次安裝請使用 Setup.exe。

來源提交：`4781b3ed3400792ce865fe66f0725be6933daa67`。Python 275 項中 271 通過、4 項環境限定略過；JavaScript 37 項及三個 smoke 通過。實際 Chromium／Flask／WAV 驗證閒置播放、練唱立即靜音、原位置續播、歌曲自然結束、背景曲自動換曲、獨立音量持久化、多視窗互斥與接替、播放中啟用及頁面重開。另驗證 YouTube 匯入／搜尋、手動品質／並行、雙向切歌及點歌者保留；沒有頁面程式錯誤。Windows 原生資料夾選擇與實體音效裝置仍需實機確認。

三個 EXE 完整性檢查通過，Setup／Update 的 43 個程式檔逐一符合來源。未包含音樂、歌曲、錄音、設定或金鑰。Update.exe：3,303,749 bytes；SHA-256 `41859eb13bc659d48eabb90effa8a034a5c9d9ab974b682e3d152d03aa0a85b4`。更新資訊的大小與 SHA-256 已核對。

---

## 歷史：整合版 2.4.4 — 合併上游 2.4.3，保留所有既有功能

2026-12-21 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有整合版：[新版程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-2.4.4-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.4.4-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.4.4-CleanUninstall.exe)

上游 `dfa9eeb` 新增 MMS 強制對齊、低信心標記與 N 鍵逐句檢查、歌詞自動備份、合音段落、貼上框隨歌曲帶入、對齊完成短暫提示，以及歌詞顯示偏好保留。原有辨識逐字比對、旋律／時間推估與 Wav2Vec2 對齊均保留；新增的進階 AI／MMS 仍使用你選的本機／Claude／Gemini／OpenAI 與模型。Claude 長回覆以串流取得，不強制改用另一個付費模型。

YouTube 下載／搜尋、Excel／CSV 與播放清單匯入、手動品質／模型／並行、各 AI 金鑰、每首歌／共用音量、雙向選歌、永久配對、點歌者／KEY／佇列、錄音分享、歌單回顧、搬移及所有前版功能保留。新舊對齊都保護排隊與執行期間的手動修改。

**先儲存錄音、關閉練唱台，再執行 Update.exe，選原安裝資料夾。** 更新只覆蓋程式檔，不需重新處理完成的歌曲，不重裝 Python、套件或模型；歌曲、錄音、設定與配對會保留。首次用 MMS 時，程式會下載約 1.2 GB 模型及小型拼音套件；可選「原有辨識逐字比對」沿用原方式。支援由 Windows AI 選擇整合版 1.4.4～2.4.4 更新。首次安裝請使用 Setup.exe。

來源合併提交：`1ecbccfa6d2edf7007bb2a1a8f06fe58fcc60261`。Python 266 項中 262 通過、4 項環境限定略過；JavaScript 27 項及三個 smoke 通過。包含真實 CPU CTC 核心合成測試、四個 AI 供應商受控回覆、低信心標記、歌詞備份、修改競爭、舊方式與模型快取沿用。全部原有核心具名函式、路由及 UI ID 均保留。

Flask／Node／Chromium 驗證新舊對齊、低信心 N 鍵檢查／解除、提示自動消失、顯示偏好還原、YouTube 匯入／搜尋、手動品質／並行、雙向切歌／點歌者保留，沒有頁面程式錯誤。AI 與 MMS 聲學輸出採受控資料，實際比對、儲存與前端流程正常執行。三個 EXE 完整性檢查通過；Setup／Update 解壓後的 40 個檔案逐一符合原始碼，未包含個人資料、歌曲、金鑰或模型。更新資訊的大小與 SHA-256 已核對。實際 Windows GUI／GPU、完整 MMS 模型與付費 API 尚未在本次環境驗證。

Update.exe：3,298,239 bytes；SHA-256 `e5f80e3aeee2ef0e7554107ee88db82cc92b64f7054e15a2e3179675fb9e4484`。

---

## 歷史：整合版 2.4.3 — 合併上游 2.4.2，保留所有既有功能

2026-12-14 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有整合版：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-2.4.3-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.4.3-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.4.3-CleanUninstall.exe)

已合併上游 2.4.2（`98980763e40c744a4734d3f51a755a0bb8530a63`）：本機逐字對齊、全域順序比對（重複副歌按演唱順序）、辨識錯字與低可信句處理、對齊比例、三句逐字微調視窗、這個字對準／九宮格 5、歌詞文字搜尋與易讀／原始逐字時間切換。逐字微調支援拖曳、鍵盤微移、循環、速度及字移到前後句；拖曳卷軸背景不再改播放位置。

整合版的本機／Claude／Gemini／OpenAI 都可使用新版逐字比對；AI 方式選單同時保留原有旋律／時間推估，沒有辨識結果時可沿用原方式。原有 Wav2Vec2 音訊強制對齊完整保留。對齊結果先核對原歌詞及來源，排隊或辨識／API 等待期間的手動修改會保留；切歌後舊結果不會套到另一首。新版可信逐字時間不會被前端重新分配覆蓋，沒有逐字時間的句子才按旋律分配。

已完成分軌的歌不需重新分軌。新版本機對齊只在缺少辨識逐字快取時重新辨識以取得時間；沿用快取時不會再次辨識。保留 YouTube 直接下載／搜尋、Excel／CSV、播放清單匯入／停止／重試／匯出、雙向選歌、模糊／永久配對、點歌者／KEY／佇列、全部 AI 與各自金鑰、手動標準／高品質／模型／並行、每首歌／共用音量、日文標音、錄音分享、匯出回顧、歌曲庫搬移、歌詞備份修復及所有前版功能。

**先儲存錄音、關閉練唱台，再執行 Update.exe，選原安裝資料夾。** 可從 2.4.2 或較早的 Windows AI 選擇整合版直接更新；保留歌曲、錄音、設定、金鑰、配對與佇列，不重裝 Python、套件或模型。程式內更新仍使用本整合分支並驗證大小及 SHA-256。

來源合併提交：`2d696b0e953655f291cf10fbca80459e47f5ac8c`。Python 250 項測試中 246 通過、4 項環境限定跳過；27 項 JavaScript、11 項相容修復與 4 個 smoke 通過。前版全部 105 個 app 路由宣告、407 個 UI ID 與 10 個核心／桌面模組的具名函式均保留。新增測試涵蓋重複副歌、可信逐字時間、快取沿用、四個 AI 供應商的結構化比對與驗證、手動修改競爭、舊對齊方式、切歌保護、易讀文字框保留時間與九宮格 5。

Flask／Node／Chromium 實測本機／AI 對齊、逐字時間保存、易讀／原始文字與搜尋、逐字視窗第一個字微移、背景拖曳不跳轉，以及原有品質／並行、暫停佇列、新選單、循環、YouTube 匯入／搜尋、雙向切歌與點歌者保留。AI 回覆與外部歌曲目錄採固定測試資料，本機對齊使用固定辨識逐字資料並執行實際比對／儲存流程；沒有頁面程式錯誤。NSIS 3.11 建置，三個 EXE 完整性及 Setup／Update 的 39 個封裝檔與來源逐一比對通過；檢查碼見 [SHA256SUMS](./SHA256SUMS)。Windows 安裝 GUI、實體 GPU／正式分離與 Whisper 模型、實際直播軟體尚需 Windows 實機驗證。

同日點歌系統合併上游 2026.12-2（`5acb007a258c2e167e8826b87f8b7305bcaf2582`），整合提交 `a29cd6bbb9f94007c89684e3c8d4fd1c1877524b`。287 項測試全數通過，瀏覽器實測淘汰賽測試與畫面、獨立預演頁／API、揪團建議及原有分頁。前版全部 213 個 UI ID、依賴鎖定版本、舊 CLI 設定、獨立視窗／Clip 立即取消暫停修正與修復 ZIP 均保留。更新後重新啟動並重新整理；追隨頻道建議及管理員抽獎券可依提示補授權。兩個 repo 都只更新指定分支。

---

# 整合版 2.4.2 — 合併上游 2.4.1，保留所有既有功能

2026-12-08 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有整合版：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-2.4.2-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.4.2-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.4.2-CleanUninstall.exe)

已合併上游 2.4.0／2.4.1（`c7a8d20a873f5f3cf09bec6b8c40ea6fa76c3da4`）：兩排播放列、顯示／更多選單、可開關歌詞微調列、聲音模式狀態、合併循環按鈕、排隊清單展開、單則／全部關閉歌曲說明、自動收起純告知說明、自動合唱模式與單一桌面視窗。Win64 視窗控制的 Handle 型別已補齊。

上游精簡時移除的操作，在整合版繼續保留：手動標準／高品質、音高模型與自訂模型名稱、優先處理／全部重做／只重新辨識歌詞／只分析旋律、獨立設 A／設 B／取消循環與「只聽主唱」預設。自動品質維持可選，原設定不會被強制改寫。新版重新處理對話框與歌曲庫選單都可使用原有處理功能。

合唱模式尊重使用者手動選過的一般／合唱歌；背景掃描等待播放清單與所有自訂工作完成。分析失敗後保留待重試標記，成功寫入旋律才清除。全部暫停時仍可展開排隊清單；選單在焦點留在開啟按鈕時也能按 Esc 關閉。

保留 YouTube 直接下載、歌名搜尋、Excel／CSV、播放清單匯入／停止／重試／匯出、雙向選歌、模糊／永久配對、點歌者與 KEY／佇列、本機／Claude／Gemini／OpenAI 與各自金鑰、強制對齊、手動並行、每首歌／共用音量與麥克風增益、日文讀音／羅馬拼音、錄音分享、歌單匯出／回顧、歌曲庫搬移、舊歌詞備份修復與全部前版功能。

**先儲存錄音、關閉練唱台，再執行 Update.exe，選原安裝資料夾。** 可從 2.3.7 或較早的 Windows AI 選擇整合版直接更新，保留歌曲、錄音、設定、金鑰、配對與佇列；不重裝 Python、套件或模型。程式內更新仍使用本整合分支並驗證大小與 SHA-256。

來源合併提交：`24a4f223dd3e9fb0c28e18cb247401fffc6a918f`。Python 241 項測試中 237 通過、4 項環境限定跳過；22 項 JavaScript、11 項相容修復及 4 個 smoke 通過。前版全部 103 個 app 路由宣告、383 個 UI ID 與 10 個核心／桌面模組的具名函式均保留。新增回歸測試涵蓋品質設定保存、合唱手動選擇與背景競爭、失敗重試標記、關閉說明不改歌詞及 Win64 視窗 Handle。

Flask／Node／Chromium 實測新版選單、Esc 關閉、歌詞微調列、合併／獨立循環控制、品質／音高／手動並行設定保存、暫停佇列展開、合唱選擇、歌曲說明關閉、YouTube 匯入／搜尋，以及實際雙向切歌與點歌者保留，沒有頁面程式錯誤；外部歌曲目錄採固定測試資料。NSIS 3.11 建置，三個 EXE 壓縮完整性及 Setup／Update 內 39 個檔案與來源逐一比對通過；檢查碼見 [SHA256SUMS](./SHA256SUMS)。Windows 安裝 GUI、實體 GPU／正式分離模型與實際直播軟體尚需 Windows 實機驗證。

同日點歌系統合併上游 2026.12-1（`44d1283d7128c8f77536a0572615a8d24c900ceb`），整合提交 `8776709bb44ff1a976aa8e0c2a4bea7647103c64`。259 項測試全數通過，新增功能的完整伺服器 API 與資源也經驗證；瀏覽器實測抽獎建立／保存、VTube Studio 與 veadotube 分頁及原有點歌頁，沒有頁面錯誤。全部依賴鎖定版本、舊 CLI 設定、獨立視窗／Clip 立即取消暫停修正與修復 ZIP 均保留。更新後重新啟動並重新整理控制台；使用訂閱者／VIP 抽獎券時，依提示重新授權 Twitch。兩個 repo 都只更新指定分支。

---

# 整合版 2.3.7 — 合併上游 2.3.6，保留所有既有功能

2026-12-01 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有整合版：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-2.3.7-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.3.7-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.3.7-CleanUninstall.exe)

已合併上游 2.3.6（`bf3f34f62e76e26a381269e1c589a317ec499956`）：主唱補回只處理有歌詞的段落、將舊版誤搬的間奏移回合音、只改歌詞文字時不重新檢查主唱、簡轉繁保留原本用詞與繁體／日文行、修復舊歌詞的「回／迴」與電腦用語，以及開程式後自動補排已匯入但分離／旋律尚未完成的歌曲。

整合時加入資料保護：只有舊版確實搬動過的分軌才執行回復；歌詞文字修復保留原檔備份（`.before-hui-fix.bak`／`.before-twp-fix.bak`），避開手動、本機／Claude／Gemini／OpenAI 與強制對齊的使用中歌詞。若網路查詢期間歌詞或來源被修改，保留使用者的新內容；Windows 換行與原始備份位元組保持原樣。網路失敗的修復留待下次重試。

自動補排工作跨重開保存、直播時暫停，不會重複加入播放清單正在處理或本次已停止的歌曲；搬移歌曲庫時等待。手動按「優先處理」可將背景補排改為前景工作（直播中使用 CPU），仍遵守整體暫停。保留 YouTube 直接下載、歌名搜尋、Excel／CSV、播放清單匯入／停止／重試／匯出、雙向同步、模糊／永久配對、點歌者與 KEY／佇列、全部 AI 選項與各自金鑰、強制對齊、手動並行、每首歌／共用音量、麥克風增益、日文讀音／羅馬拼音、錄音分享、匯出回顧、歌曲庫搬移及前版全部修正。

**先儲存錄音、關閉練唱台，再執行 Update.exe，選原安裝資料夾。** 可從 2.3.6 或較早的 Windows AI 選擇整合版直接更新，保留歌曲、錄音、設定、金鑰、配對與佇列；不重裝 Python、套件或模型。程式內更新仍使用本整合分支並驗證大小與 SHA-256。

來源合併提交：`b1552aad60e7e6b947664d23698309bfc9783fa9`。Python 235 項測試中 231 通過、4 項環境限定跳過；22 項 JavaScript、11 項相容修復測試及 4 個 smoke 通過。前版全部 103 個 app 路由宣告、383 個 UI ID 與 9 個核心模組的具名函式均保留。新增回歸測試使用實際 OpenCC 與合成立體聲音訊，確認文字用詞、時間指紋、歌詞範圍、分軌總和、備份與並行編輯保護。

Flask／Node／Chromium 實測所有 YouTube 匯入流程、雙向同步、點歌者／配對、設定、手動並行、每首歌／共用音量與新瀏覽器恢復、羅馬拼音修改與切歌保護。實際停止並重啟伺服器，確認自動補排工作恢復且不重複，手動優先後仍維持整體暫停；外部歌曲目錄使用固定測試資料。NSIS 3.11 建置，三個 EXE 壓縮完整性及 Setup／Update 的 39 個封裝檔與來源逐一比對通過；檢查碼見 [SHA256SUMS](./SHA256SUMS)。Windows 安裝 GUI、實體 GPU／正式分離模型與實際直播軟體尚需 Windows 實機驗證。

點歌系統上游仍為 2026.11-4（`bdd83ede5c12a5ab1659610f057db5920e42d13f`），此次未修改或推送該 repo；先前獨立視窗開啟、`!so` Clip 立即取消暫停、雙向同步與舊 CLI 設定／修復 ZIP 均繼續沿用。

---

# 整合版 2.3.6 — 合併上游 2.3.5，保留所有既有功能

2026-11-23 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有整合版：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-2.3.6-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.3.6-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.3.6-CleanUninstall.exe)

已合併上游 2.3.4／2.3.5（`6ee096406b2a809a6ead745c0fc38a8e2da37e83`）：羅馬拼音直接點詞修改、歌詞移動保持相鄰間距、九宮格逐句移動、線上歌詞對時最多往後搜尋 120 秒並排除標題／資訊行、高品質模型失敗改用標準模型、損壞模型核對、補做未完成／聲像分離歌曲與補找歌詞、新圖示及跨瀏覽器音量保存。

上游移除了每首歌音軌音量記憶；本整合版保留這項既有功能且預設開啟。設定 → 聲音輸出可取消「每首歌記住音軌音量」，改用所有歌共用的上次音量；原本各歌曲設定仍保留。主音量與麥克風增益也能跨視窗／新瀏覽器恢復。另保留羅馬拼音編輯的切歌保護，避免修改到另一首歌；高品質模型備援原因保留在歌曲狀態中；升級全部歌曲時會等待自訂播放清單工作完成。

保留 YouTube 直接下載、歌名搜尋、Excel／CSV、播放清單批次匯入／停止／重試／匯出、雙向點歌同步、模糊／永久配對、點歌者與 KEY／佇列、本機／Claude／Gemini／OpenAI 及各自金鑰、音訊強制對齊、錄音與分享、FLAC、日文標音、手動並行、直播 CPU 備援、歌單匯出／回顧、歌曲庫搬移、佇列跨重開恢復與前版全部修正。

**先儲存錄音、關閉練唱台，再執行 Update.exe，選原安裝資料夾。** 可從 2.3.4 或較早的 Windows AI 選擇整合版直接更新；保留歌曲、錄音、設定、金鑰、配對與佇列，不重裝 Python、套件或模型。程式內更新仍只使用本整合分支並核對大小與 SHA-256。

來源合併提交：`9ec4c6ef62b46eddb885683128b7927f57b4cfdf`。Python 223 項測試中 219 通過、4 項環境限定跳過；22 項 JavaScript、11 項相容修復測試及 4 個 smoke 通過。前版全部 101 個 app 路由、382 個 UI ID 與 9 個核心模組的具名函式均保留，新增音量保存 API 與每首歌音量開關。

Flask／Node／Chromium 實測所有 YouTube 匯入流程、雙向切歌與競爭保護、設定分頁、日文讀音／羅馬拼音修改、切歌保護、每首歌與共用音量切換、新瀏覽器的音量恢復及實際重啟後的佇列順序／暫停恢復；字典與外部歌曲目錄使用測試資料。NSIS 3.11 建置，Setup／Update 的壓縮完整性及 39 個封裝檔與來源逐一比對通過；檢查碼見 [SHA256SUMS](./SHA256SUMS)。Windows 安裝 GUI、實體 GPU／正式分離模型與實際直播軟體尚需 Windows 實機驗證。

同日將點歌系統合併上游 2026.11-3（`fa9087967fe5d680f6cad094ec7625e769732b66`），181 項測試全數通過。瀏覽器實測提醒、兌換特效、待播 Clip 立即播放及原有取消暫停修正；同步、舊 CLI 設定與舊 SO 修復 ZIP 保留。兩個 repo 都只更新指定分支。

---

# 整合版 2.3.4 — 合併上游 2.3.3，保留所有既有功能

2026-11-22 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有整合版：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-2.3.4-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.3.4-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.3.4-CleanUninstall.exe)

已合併上游 `LeihuTW/Leihu-singsing` 的 2.3.3（`7c5a4775d30a92cf3c4f3d0e94bf4b63f721d341`）：處理佇列跨重開保存／按原順序排回、過期精細處理標記清理、日文讀音單處與整首修改、九宮格 1／2／3 對準歌詞與上一句全域快捷鍵、錄音起音對齊，以及音訊／歌詞／錄音／旋律譜匯出同名自動編號。

另修正恢復完整處理時原始檔已被清除的問題，沿用已匯入的 mix 並可補完中斷的匯入資訊；修正含句點歌名的錄音匯出編號與檔名截斷，以及讀音編輯期間切歌的競爭。佇列檔不納入版本控制，保留資料解除安裝時保留，完整清除資料時才移除。既有自訂播放清單與 YouTube 的恢復／重試流程仍各自保留。

保留 YouTube 直接下載、歌名搜尋、Excel／CSV、播放清單匯入／停止／重試／匯出、雙向點歌同步、模糊／永久配對、點歌者與 KEY／佇列、本機／Claude／Gemini／OpenAI、獨立金鑰、音訊強制對齊、錄音與分享、FLAC、日文標音、手動並行、直播 CPU 備援、歌單匯出／回顧、歌曲庫搬移及所有前版功能。相同歌詞切歌時重新傳送直播歌詞的修正也保留。

**先儲存錄音、關閉練唱台，再執行 Update.exe，選原安裝資料夾。** 可從 2.3.3 或較早的 Windows AI 選擇整合版直接更新，保留歌曲、錄音、佇列、配對、設定與金鑰；不重裝 Python、套件或模型。程式內更新仍只使用本整合分支並核對大小及 SHA-256。

來源合併提交：`3a534cf4990568c54c95aa59abe5c01d0de08399`。Python 217 項測試中 213 通過、4 項環境限定跳過；19 項 JavaScript、11 項相容修復測試及 4 個 smoke 通過。前版 101 個 app 路由、381 個 UI ID 與 9 個核心模組的具名函式全部保留，新增九宮格設定。

Flask／Node／Chromium 實測雙向同步、七個設定分頁、YouTube 各種匯入流程、播放中拖曳歌詞、重複歌詞的單處／整首讀音修改與羅馬拼音、切歌保護及九宮格開關；字典與外部歌曲目錄使用測試資料。實際停止並重啟伺服器後，兩個工作按原順序恢復且維持暫停，前端顯示繼續控制。NSIS 3.11 建置，Setup／Update 壓縮完整性及 38 個封裝檔與來源逐一比對通過；檢查碼見 [SHA256SUMS](./SHA256SUMS)。Windows 安裝 GUI、實體 GPU／正式分離模型與實際直播軟體尚需 Windows 實機驗證。

點歌系統上游仍為 2026.11-2（`333337d`），此次沒有修改該 repo；先前的 `!so` Clip 暫停修正與雙向同步繼續沿用。

---

# 整合版 2.3.3 — 合併上游 2.3.2，保留所有既有功能

2026-11-21 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有整合版：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-2.3.3-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.3.3-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.3.3-CleanUninstall.exe)

已合併上游 `LeihuTW/Leihu-singsing` 的 2.3.2（`5ddd04619e74ee56154a9966b6f54ff327614793`）：直播／顯示卡忙碌時以獨立 CPU 子程式處理、GPU 無進度時退回 CPU、主唱被誤分到合音的補回與提醒、分離同時先搜尋歌詞，以及播放／暫停時拖曳歌詞句子。另修正逐字拖曳的未定義變數、64 位元 Windows 程序清單 Handle 型別、GPU 卡住後重複嘗試相同 GPU 的問題，以及暫停分離時誤進入 DSP 備援。主唱背景掃描會等待自訂播放清單工作完成。

YouTube 單曲下載、歌名搜尋、Excel／CSV、播放清單批量匯入／停止／重試／匯出保持直接可用，無須隱藏解鎖；舊 `yt_enabled=false` 也可使用。低顯存預設一次一個 GPU 工作，但保留手動並行設定。既有雙向同步、模糊／永久配對、點歌者與 KEY／佇列、本機／Claude／Gemini／OpenAI、各供應商金鑰、音訊強制對齊、錄音、FLAC、日文標音、歌單匯出／回顧、歌曲庫搬移與所有前版自訂功能保留。

**先儲存錄音、關閉練唱台，再執行 Update.exe，選原安裝資料夾。** 可從 2.3.2 或較早的 Windows AI 選擇整合版直接更新；不重裝 Python、套件或模型，保留歌曲、錄音、配對、設定與金鑰。程式內更新只使用本整合分支，驗證大小與 SHA-256。

來源合併提交：`328701dfd547cab239cfa5998d4029ea6dd8947f`。Python 204 項測試中 200 通過、4 項環境限定跳過；16 項 JavaScript、11 項相容修復測試及 4 個 smoke 通過。前版 101 個 app 路由、380 個 UI ID 及 8 個核心模組的具名函式全部保留，新增歌詞拖曳按鈕。實際 CPU 子程式完成硬體 probe 與兩次音高推論，確認不見 CUDA、重用子程式且主程式不載入 torch。

Flask／Node／Chromium 實測雙向切歌、點歌者、模糊配對／重載恢復、七個設定分頁／手動並行、所有 YouTube 匯入流程，以及暫停／播放中的實際 canvas 歌詞拖曳；沒有瀏覽器程式錯誤。NSIS 3.11 建置，Setup 與 Update 壓縮完整性及 38 個封裝檔逐一比對通過；大小與檢查碼見 [SHA256SUMS](./SHA256SUMS)。Windows 安裝 GUI、實體 GPU／正式分離模型與實際直播軟體尚需 Windows 實機驗證。

同日另將點歌系統合併至 2026.11-2（`333337d`），保留 `!so` Clip 暫停修正與雙向同步；157 項測試全數通過。只更新兩個 repo 的 `leihu-song-request-sync`。

---

# 整合版 2.3.2 — 合併上游 2.3.1，保留所有既有功能

2026-11-18 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有 Windows AI 選擇整合版：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-2.3.2-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.3.2-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.3.2-CleanUninstall.exe)

已合併原作者 `LeihuTW/Leihu-singsing` 最新 2.3.1（`1c87c1781ecb9c3cdf8e5a174fd9436f9013c5eb`）。依使用者要求，保留所有既有功能並加入上游新功能。上游這次將 YouTube／批次匯入預設隱藏，需點標題五下才解鎖；本整合版維持原本直接可用的 YouTube 單曲下載、歌名搜尋、Excel／CSV 表單匯入、播放清單批量匯入、停止／重試及 CSV 匯出，不需要解鎖，即使舊設定含 `yt_enabled=false` 也照常使用。

整合新的音訊匯入框（可點選、拖曳及用鍵盤開啟）、AAC／OPUS／WMA 檔案選取提示、顯卡記憶體偵測與舊快取更新、例行成功查詢降噪、超過 10 MB 的記錄檔輪替備份，以及搬移歌曲庫時保留讀取、阻擋寫入。依「不移除功能」要求，顯存不足 10 GB 時提供單首處理建議，仍保留原本可手動開啟的兩首並行分離與既有設定；直播讓位和記憶體不足回退照常。音訊匯入維持原本的格式相容性，沒有新增僅接受八種副檔名的限制。

保留雙向點歌同步、繁簡／模糊歌名配對、永久對應、點歌者／KEY／佇列、本機／Claude／Gemini／OpenAI 選擇、各供應商金鑰、音訊強制對齊、FLAC、日文標音、錄音分享、快捷鍵、待唱清單、旋律譜、歌單匯出／回顧、歌曲庫搬移及前版全部功能。沒有修改其他 repo 或其他遠端分支。

**先儲存錄音、關閉練唱台，再執行 Update.exe，選原安裝資料夾。** 可由 2.3.1 或先前整合版直接更新，不需中間版本。不重裝 Python、套件或模型；歌曲、錄音、配對、設定與金鑰保留。程式內更新仍只下載本整合分支的 Update.exe 並驗證大小和 SHA-256。

來源合併提交：`dff4ebca7808933aa674469c1e38aa1bcc93a0d5`，NSIS 3.11 建置。保留性檢查確認前版全部 101 個 app API 路由宣告、379 個 UI ID 和 8 個核心模組的具名函式均未遺失。Python 192 項測試中 188 通過、4 項跳過（3 項模式限定、1 項需要 PowerShell）；14 項同步／待唱清單／暫停狀態 JavaScript、11 項相容修復測試及 4 個設定／直播歌詞／麥克風時脈／強制對齊 smoke 通過。

新增回歸驗證涵蓋未設定與舊版關閉設定下的 YouTube 加入佇列、CSV 讀取→解析→批次匯入且保留歌手／KEY、播放清單匯入／歷史／停止／重試、本機跨來源拒絕、搬移中仍可讀取但不可寫入、顯存建議不覆蓋手動並行選擇、舊 probe 快取補測顯存、成功輪詢不記錄但錯誤保留，以及大型記錄檔備份。

實際 Flask／Node／Chromium 驗證全新瀏覽器含 `ytOn=false` 與伺服器 `yt_enabled=false` 時 YouTube／批次／CSV 均可見可用；測過單曲加入佇列、歌名搜尋與批次加入、CSV 上傳保留歌手／KEY、播放清單勾選／匯入／停止／重試／重載、CSV 匯出和鍵盤音訊檔案選擇。亦重新驗證雙向點歌、點歌者保留、永久配對、競爭切歌、七個設定分頁和 AI 設定保存，沒有瀏覽器程式錯誤。瀏覽器的外部 YouTube 搜尋／清單資料採固定測試資料，未實際下載外部影片。

NSIS 壓縮完整性與 38 個封裝檔逐一比對來源通過；沒有 YouTube 隱藏／解鎖限制，不包含使用者資料、Python 環境或模型。更新資訊的大小、分支和 SHA-256 已核對，詳見 [SHA256SUMS](./SHA256SUMS)。Windows 安裝 GUI、實體音訊裝置、實際 GPU／正式分離模型及即時 YouTube 網站相容性尚未實機驗證；安裝檔未簽章。

---

# 整合版 2.3.1 — 合併上游 2.3.0，保留全部自訂功能

2026-11-17 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有 Windows AI 選擇整合版：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-2.3.1-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.3.1-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.3.1-CleanUninstall.exe)

再次檢查上游後，已從先前的 2.1.0 合併到 `LeihuTW/Leihu-singsing` 最新 2.3.0（`fbfa15c399726caf98646bae035b7da7b365f6e6`）。新增顯示卡子程式（閒置自動釋放、停止／卡住偵測、Windows 工作物件）、佇列全部暫停／優先處理、處理加速、模型下載來源修正、歌名／歌詞搜尋範圍與排序、網頁／Excel／CSV 歌單匯出、直播歌單回顧與 YouTube 章節、歌曲庫／模型搬移和採用現有歌曲庫，以及固定高度的七個設定分頁。

保留既有全部自訂功能：雙向點歌同步、模糊歌名／繁簡配對、永久對應、點歌者與 KEY／佇列、原生雷虎整合、播放清單批次匯入／停止／重試、音訊強制對齊、本機／Claude／Gemini／OpenAI 選擇及各供應商金鑰、FLAC、日文標音、錄音分享、快捷鍵與旋律譜。新版 AI 分頁保留所有 AI 模式。自訂播放清單亦納入全部暫停／續跑、重疊處理和狀態列，暫停不會誤記為匯入失敗。歌曲庫搬移會保留批次紀錄，既有配對和供應商設定不會被覆蓋。沒有修改其他 repo 或其他遠端分支。

**先儲存錄音、關閉練唱台，再執行 Update.exe，選原安裝資料夾。** 可直接從 2.1.1 更新；沿用既有歌曲、錄音、配對、設定、金鑰、Python、套件與模型。不必重新安裝，也不需要先執行中間版本。Update.exe 僅更新程式，程式內更新仍只讀本整合分支並核對大小與 SHA-256。

來源合併提交：`a61a6ab2c06adb849f306d6363c1cfc7a8a92e5d`；NSIS 3.11 建置。Python 184 項測試中 180 通過、4 項跳過（3 項模式限定、1 項需 PowerShell）；14 項同步／直播待唱清單／播放清單暫停狀態 JavaScript、11 項相容修復測試及 4 個設定／直播歌詞／麥克風時脈／強制對齊 smoke 通過。新增回歸測試驗證播放清單暫停／續跑、優先順序與同首歌曲互斥、搬移／採用歌曲庫後保留歌詞／批次／模型／配對／金鑰、三種歌單格式與 CSV 再匯入、歷史歌單封存和匯出。

實際 Flask／Node／Chromium 驗證雙向切歌、點歌者保留、模糊配對與重載後恢復、競爭切歌、新版七個設定分頁及固定高度、各 AI 介面、處理品質／直播設定、歌名與歌詞範圍搜尋、XLSX 匯出、直播歌單及章節顯示，沒有瀏覽器程式錯誤。另實際啟動子程式做硬體 probe 和連續兩次 CPU 音高推論，確認子程式重用、主程式不載入 torch、結束後可清除；小型 CTC 本機測試模型的 CPU 推論也通過。

NSIS 壓縮完整性檢查與 38 個封裝檔逐一比對通過，新子程式和匯出模組均已納入；不包含使用者資料、Python 環境或模型。更新資訊的分支、大小與 SHA-256 已核對，詳見 [SHA256SUMS](./SHA256SUMS)。Windows 安裝 GUI／工作物件、實體音訊裝置、實際直播軟體及 GPU／正式分離模型推論仍需 Windows 實機驗證；安裝檔未簽章。

---

# 整合版 2.1.1 — 合併上游 2.1.0，保留所有自訂整合

2026-11-16 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有 Windows AI 選擇整合版：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-2.1.1-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.1.1-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.1.1-CleanUninstall.exe)

已合併原作者 `LeihuTW/Leihu-singsing` 最新 `main` 2.1.0（`8391a332cff14d5bf5fe85415fa0560e54c209e1`）：原唱第二輸出裝置監聽、BS-Roformer 高品質人聲分離、直播時背景工作讓位、直播中輕量匯入及下播後補做高品質、歌詞待修標記／Ctrl+Alt+F、重新分離後歌詞時間不合的重新匯入提示、線上歌詞吻合度把關、簡轉繁只轉字形，以及本機來源限制、切歌競爭與直播清單捲動位置修正。另補上 Windows tasklist 偵測所需的 subprocess 匯入，避免 OBS 偵測默默失效。

保留雙向點歌同步、模糊歌名與繁簡配對、永久對應、點歌者／KEY／佇列、原生雷虎整合、播放清單批次匯入／停止／重試、音訊強制對齊、本機／Claude／Gemini／OpenAI 選擇、供應商獨立金鑰、FLAC、日文標音、錄音與分享功能，以及先前的直播待唱清單、延遲切歌取消、全域快捷鍵、旋律譜圖片與本場歌單。新版人聲品質／監聽／直播讓位設定與既有 AI 設定共同保存。現有點歌系統和相容修復包無須重裝；這次沒有修改其他 repo 或其他分支。

**先儲存錄音、關閉練唱台，再執行 Update.exe，選原安裝資料夾。** 支援既有版本 1.4.4～2.1.1；保留歌曲、錄音、API 金鑰、設定、配對及本場歌單。Update.exe 只更新程式，不重裝 Python、套件或模型；新版分離模型會在使用相關功能時依設定由程式另外下載。程式內一鍵更新仍只從本整合分支下載 Update.exe，並核對大小與 SHA-256。

來源合併提交：`c773dc91de0de7bf1019b8ef91f185cdd9aa1a55`，NSIS 3.11 建置。Python 178 項測試中 174 通過、4 項跳過（3 項模式限定、1 項需要 PowerShell）；包含小型本機 CTC 測試模型的實際 CPU 推論。13 項同步／直播待唱清單 JavaScript、11 項相容修復測試，以及設定、直播歌詞、麥克風時脈、強制對齊 4 個 smoke 通過。新增測試涵蓋 AI／直播狀態共同回傳、監聽與品質設定保存且不覆蓋各供應商金鑰、本機 API 相容與跨來源拒絕、直播輕量匯入、背景工作讓位／恢復、已升級歌曲略過、Windows 程式偵測與重新分離後保留自訂逐字歌詞。

實際 Flask／Node／Chromium 驗證雙向切歌、點歌者保留、模糊歌名配對、永久對應與重新載入、新版直播模式／歌詞待修、AI 和高品質設定保存、慢速舊請求不覆蓋較新的選歌；沒有瀏覽器程式錯誤。NSIS 壓縮封裝檢查通過，36 個封裝檔與 payload 逐一比對一致，程式／字體／說明亦與來源比對；不含使用者資料、Python 環境或模型。更新資訊的分支、檔案大小與 SHA-256 已核對，檢查碼見 [SHA256SUMS](./SHA256SUMS)。

Windows 安裝 GUI、實體麥克風／第二輸出裝置、實際 OBS／VTube Studio、全域快捷鍵與 GPU／正式分離模型推論未在 Linux 雲端實機驗證。安裝檔未簽章。

---

# 整合版 2.0.1 — 合併上游 2.0.0，保留雙向點歌同步

2026-11-09 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有 Windows AI 選擇整合版 1.4.4～1.6.9：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-2.0.1-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-2.0.1-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-2.0.1-CleanUninstall.exe)

已合併原作者 `LeihuTW/Leihu-singsing` 的 2.0.0（`9703211cc837f444f59a99c6dfa59d34c2e1c0d3`）：直播模式、五行大字歌詞、待唱清單及 KEY 預先準備、前奏倒數、本場歌單、可自訂的 Windows 全域快捷鍵、直播模式線上歌詞搜尋、抽歌與手機／A4 旋律譜 PNG 匯出。

保留點歌系統雙向同步、模糊歌名與繁簡配對、永久對應、點歌者／KEY／佇列、原生雷虎整合、播放清單批次匯入／停止／重試、音訊強制對齊、本機／Claude／Gemini／OpenAI 選擇、FLAC、日文標音、錄音與分享功能。直播版面為自訂同步控制列保留一整列；上一首結束後排定的自動切歌，會在新的 Twitch／手動選歌或退出直播模式時取消。亦修正重複時間的逐字歌詞可能令旋律譜切段無法結束，並拒絕不同修飾鍵順序表示的同一快捷鍵重複綁定。

點歌系統上游 `sheng7337/twitch-song-request-system` 仍為 `00d83d0`，沒有新提交。現有整合分支或先前已套用的 [404 相容修復包](../../repair/song-request-sync/README.md) 可繼續使用，不需再次修改點歌系統。

**先儲存錄音、關閉練唱台，再執行 Update.exe，選原安裝資料夾。** 不需重裝 Python、套件、模型或安裝 ngrok／快捷鍵軟體；保留歌曲、錄音、API 金鑰、設定及配對。本版新增的 setlist.json 和快捷鍵設定也不會被程式更新覆蓋。1.6.9 亦可使用程式上方提示的一鍵更新，僅從本整合分支下載 Update.exe 並驗證大小和 SHA-256。Update.exe 不更新既有 Python 核心或套件；相關指令見 [安全更新說明](../../SECURITY_UPDATE_2026-10.md)。

來源：`03cc5c2630cce8c8ff2d55929eff4c974e155407`，NSIS 3.11 建置。153 項 Python 測試通過、3 項依 AI 模式跳過；真實 CTC 模型推論未執行。13 項同步／直播待唱清單 JavaScript、3 項設定／歌詞顯示／麥克風時脈 smoke 及點歌系統 129 項測試通過。新增實際手機與 A4 PNG 匯出、重複逐字時間、原歌詞／metadata 不變、快捷鍵設定與供應商金鑰保留、本場歌單跨讀取保存／去重／六小時重設、OBS 曲目資訊及模擬 Windows 註冊／事件派送測試。

實際 Flask／Node／Chromium 驗證雙向同步、模糊配對、點歌者保留、切歌、重載後配對、日文、逐句調整及評分，也驗證直播版面、五行歌詞、原曲／卡拉OK、音量、延遲切歌與外部新選擇的競爭、快捷鍵錄製／保存、前奏倒數、本場歌單、OBS 歌手／KEY、實際 PNG 匯出及狀態重新載入。直播線上歌詞搜尋的外部供應商使用固定測試資料，UI 與套用／保存使用實際程式；沒有呼叫外部 AI 帳戶。瀏覽器沒有程式錯誤。

封裝完整性、33 個來源／字體／說明檔逐一比對及更新資訊檢查通過；更新包不包含執行環境、模型或使用者資料。檢查碼見 [SHA256SUMS](./SHA256SUMS)。Windows 安裝 GUI、實際全域快捷鍵與其他軟體的衝突、實體麥克風及 GPU／模型推論未在 Linux 雲端實機驗證；安裝檔未簽章。

---

# 整合版 1.6.9 — 合併上游 1.6.8，保留點歌同步

2026-11-08 更新，只發佈至 `leihu-song-request-sync` 分支。

- **已有 Windows AI 選擇版 1.4.4～1.6.8：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-1.6.9-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-1.6.9-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-1.6.9-CleanUninstall.exe)

合併原作者 `LeihuTW/Leihu-singsing` 的 1.6.8（`2a41d3006f83edda35d04aa51f7f97e46cddc941`），包含 1.6.5 之後新增的歌詞逐句調整獨立視窗、依歌聲自動校正、調整時維持歌詞順序、逐句即時評分、合唱模式及最高品質重新辨識。亦包含 Whisper CUDA 試算／CPU 回退、全新安裝 PyTorch 先補相依套件及 Windows 主控台視窗閃爍修正。Claude 結構化對齊的思考控制與舊模型回退整合至共用 ai_api.py，保留本機、OpenAI、Claude、Gemini 選擇與用量紀錄。

保留雙向點歌同步、模糊歌名及繁簡配對、永久對應、點歌者與佇列資料、播放清單批次匯入／停止／重試、音訊強制對齊、FLAC、日文標音、字體、錄音與分享功能。點歌系統 `master` 沒有新提交，現有 `E:\songRequest` 已驗證的相容修復可繼續使用。

**先儲存錄音、關閉程式，再執行 Update.exe 選原安裝資料夾。** 不必重裝 Python、套件、模型或 ngrok；歌曲、錄音、金鑰、設定和對應紀錄保留。Update.exe 不更新既有 Python 核心或套件；相關指令見 [安全更新說明](../../SECURITY_UPDATE_2026-10.md)。

本版開始，程式內的更新提示及一鍵更新只讀取本整合分支的 [update.json](./update.json)，下載同分支 Update.exe 並核對大小和 SHA-256。可沿用 secure-runtime；不會安裝原作者的安裝檔而覆蓋自訂功能。舊版 1.6.6 請先手動執行上方更新檔一次。開發用原始碼環境只提供下載連結。

來源：`4dffa062167dbd83710e3f0207d9b860afb02762`，NSIS 3.11 建置。142 項 Python 測試通過、3 項依 AI 模式跳過；真實 CTC 模型推論未執行。11 項同步 JavaScript 測試、3 項設定／直播歌詞／麥克風時脈 smoke、點歌系統 13 項測試通過。實際 Flask／Node／Chromium 驗證模糊配對、保留點歌者、雙向選歌、跳歌、重新載入後的對應、日文歌詞修復、逐句調整視窗與儲存、歌詞順序、合成音高輸入的評分及更新分支連結，沒有瀏覽器程式錯誤。

封裝完整性、31 個來源／字體／說明檔逐一比對及更新資訊檢查通過；不包含執行環境、模型或使用者資料。檢查碼見 [SHA256SUMS](./SHA256SUMS)。Windows 安裝 GUI、實體麥克風、實際 GPU／模型推論未在 Linux 雲端執行；安裝檔未簽章。

---

# 整合版 1.6.6 — 上游 1.6.5 與 F:\LeihuLiantai 操作指引

只發佈到 `leihu-song-request-sync` 分支。

- **已有 Windows AI 選擇版 1.4.4～1.6.5：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-1.6.6-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-1.6.6-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-1.6.6-CleanUninstall.exe)
- [安全更新指令：含使用者提供的點歌系統目錄 F:\LeihuLiantai](../../SECURITY_UPDATE_2026-10.md)

已合併原作者 1.6.5（`9628d05d2fc3e65a001e5cbe98aff8b79c76da96`）：依主唱／合音／伴奏開關組合調整音量、舊歌曲背景補量響度及新匯入預設先搜尋並套用線上歌詞。仍可在設定啟用匯入時自動辨識，或對單首歌重新辨識。保留既有全部 AI 供應商、本機模式、音訊強制對齊、播放清單批次匯入／重試、雙向點歌同步、模糊歌名與永久配對、FLAC、日文讀音及分享視窗功能。

儲存錄音並關閉程式後，執行 Update.exe 選原安裝資料夾。歌曲、錄音、模型、設定與配對保留，不需要 ngrok。**Update.exe 不會替換 Python 核心或更新既有套件**，安全指令需另外執行。2026-10-25 再確認 Node.js 24.22.1、pip 26.2.2、certifi 2026.10.23、Pillow 13.0.0；googleapis 188.0.0 隔離副本的 npm audit 仍回報 0 項。安全說明包含 Python 核心另外遷移的指令與驗證限制。

點歌系統路徑依使用者提供為 `F:\LeihuLiantai`。npm 前會檢查 package.json；若只有 python/python.exe 而沒有 package.json，應將它視為練唱台安裝目錄，使用 Python 更新指令，並另找 Node.js 專案目錄。雲端無法直接檢查使用者 F 槽。

來源：`16bc636b7a1b05a3056d7cbd3ad64e6f181beb2e`，NSIS 3.11 建置。127 項 Python 與 11 項同步 JavaScript 測試通過，另有 3 項 Python 測試依 AI 模式跳過；真實 CTC 模型推論未執行。新增實際分軌響度組合、快取與失效、卡拉 OK 音量、預設／明確辨識選擇、自動套用線上歌詞及不覆蓋強制對齊結果的測試。

設定、直播歌詞、麥克風時脈 smoke 及實際 Flask／Node／Chromium 的雙向同步、配對恢復、日文標音和字體保存驗證通過。更新包 27 個程式／字體／說明檔與來源逐一比對一致，不含執行環境、模型或使用者設定；封裝與 SHA-256 見 [SHA256SUMS](./SHA256SUMS)。Windows 遷移、實際音訊分享與 GPU 推論尚需實機驗證，安裝檔未簽章。

---

# 整合版 1.6.5 — 上游 1.6.4 與最新安全指令

只發佈到 `leihu-song-request-sync` 分支。

- **已有 Windows AI 選擇版 1.4.4～1.6.4：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-1.6.5-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-1.6.5-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-1.6.5-CleanUninstall.exe)
- **[2026-10-24 確認的 Node.js／Python 安全更新指令](../../SECURITY_UPDATE_2026-10.md)**

合併原作者 `LeihuTW/Leihu-singsing` 的 1.6.4（`0ca04f8114a04706333a850c70d398463d2001ed`）：歌曲資料併發寫入與自動修復、排隊效能、獨立分享視窗及音樂輸出裝置選擇。保留所有既有 AI 模式與 API 供應商、強制對齊、播放清單匯入／重試、雙向點歌同步、模糊歌名及永久配對、FLAC 與日文標音功能。

將上游原 Claude 用量檔的安全寫入方式套用至共用 ai_api.py，保留各供應商的來源記錄；強制對齊提交結果時也保護歌曲資料，並將自訂播放清單納入排隊顯示上限。新增私密設定／用量暫存檔與分享視窗資料的 Git 忽略規則。

先儲存錄音、關閉程式，執行 Update.exe 選原安裝資料夾。歌曲、錄音、模型、設定及配對保留。**Update.exe 不會更新既有 Python 核心或套件**，請另外依安全說明更新。2026-10-24 再確認 Node.js 24.x 修補版仍為 24.22.1，pip 26.2.2、Pillow 13.0.0；certifi 更新為最新 2026.10.23，requirements 與遷移腳本同步更新。一般 Setup 的舊 bootstrap 仍建立 Python 3.11.9，不能視為已修補核心；安全說明包含獨立 secure-runtime 遷移與新捷徑指令，保留舊環境供回復。

來源：`cd5383c259fa71462b3e42706e9ab803a3bdd378`，NSIS 3.11 建置。122 項 Python、11 項同步 JavaScript 及隔離點歌系統 7 項測試通過，另有 3 項 Python 測試依 AI 模式跳過，真實 CTC 模型推論未執行。新增併發寫入不遺失欄位、損壞 JSON 修復、播放清單排隊上限、各供應商用量紀錄及分享視窗啟動參數測試。設定（含輸出裝置與 API 金鑰）、直播歌詞及 USB 麥克風時脈 smoke 通過。

實際 Flask／Node 配合 Chromium 驗證雙向選歌、保留點歌者、模糊比對、配對恢復、日文讀音與字體保存。修補後的已安裝 Python 測試套件與 googleapis 188.0.0 隔離副本稽核回報 0 項，但不涵蓋未安裝的完整 Windows／GPU／ML 套件或執行環境核心。Windows 遷移腳本、實際 Discord 畫面／聲音分享、實體音效裝置與 GPU 推論未在雲端驗證。

更新包 27 個程式／字體／說明檔與來源逐一比對一致，不含執行環境或使用者資料；封裝與 SHA-256 見 [SHA256SUMS](./SHA256SUMS)。安裝檔未簽章。

---

# 整合版 1.6.2 — 上游 1.6.1 與安全更新指令

只發佈到 `leihu-song-request-sync` 分支。

- **已有 Windows AI 選擇版 1.4.4～1.6.1：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-1.6.2-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-1.6.2-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-1.6.2-CleanUninstall.exe)
- **[Node.js／Python／憑證事件的 PowerShell 安全更新指令](../../SECURITY_UPDATE_2026-10.md)**

合併原作者 `LeihuTW/Leihu-singsing` 的 1.6.1（`556d6189498c96df7510e2ebaf55bfbc9be7a64e`），包含遠端開歌與 KEY、繁簡搜尋、歌手／曲名／KEY 表單、排序與分組、FLAC 儲存與容量整理、預先下載、背景歌詞搜尋與精細處理。保留所有既有 AI 選擇、日文標音、雙向點歌同步、模糊歌名比對與永久配對，以及播放清單批次匯入、停止／重試及音訊強制對齊。

本次修正自訂強制對齊支援 FLAC、播放清單重試可沿用已匯入的 FLAC，並保留 YouTube 暫停狀態及上游處理完成後的預設 KEY／精細處理行為。

先儲存錄音並關閉程式，執行 Update.exe 選原安裝資料夾。更新包保留歌曲、錄音、模型、設定與 song-request-links.json；不需要 ngrok。**Update.exe 不會更新既有 Python 核心或套件，請另外執行安全說明中的指令。** requirements 已更新至 Pillow 13.0.0、certifi >=2026.10.19。

安全說明列出 Node.js 24.22.1、pip >=26.2.2、certifi >=2026.10.19 的確認來源。舊內嵌 Python 3.11.9 不會因為更新系統 Python 而改變；setup/repair-runtime.ps1 可用已安裝的修補版 Python 3.13.17+ 建立 secure-runtime、重裝相符套件並建立新捷徑，保留原 Python 與使用者資料。一般 Setup 的舊 bootstrap 仍是 3.11.9，不能視為已修補核心。遷移腳本與 Windows 安裝 GUI 未在 Linux 雲端實機執行；winget 是否已同步該 Python 版本也未驗證，腳本會檢查最低版本。

來源：`0f9962dbec04c8af0666ad71eb93c3f4f3ddd352`，NSIS 3.11。116 項 Python 測試、11 項同步 JavaScript 測試通過，另有 3 項 Python 測試依 AI 模式跳過，真實 CTC 模型推論未執行。設定、直播歌詞、USB 麥克風時脈 smoke 及實際 Flask／Node／Chromium 的雙向同步、日文標音、字體與配對恢復驗證通過。新增 FLAC 壓縮／播放／對齊、播放清單重試、遠端 API、繁簡搜尋及 Python ABI 選 wheel 的回歸測試。

點歌系統升級 googleapis 188.0.0 的隔離副本通過 7 項測試，npm audit 回報 0 項；其原分支沒有更動。雲端測試環境在更新 pip／certifi／Pillow 後 pip-audit 回報 0 項，這不涵蓋未安裝的完整 Windows／GPU／ML 套件或 Python 核心。實際 GPU／模型推論及 Windows 執行環境遷移尚需實機驗證。

更新包的 27 個程式／字體／安全說明檔與來源逐一比對一致，不包含執行環境、模型或使用者資料；封裝及 SHA-256 見 [SHA256SUMS](./SHA256SUMS)。安裝檔未簽章。

---

# 整合版 1.5.2 — 合併原作者 1.5.1

此版本只發佈到 `leihu-song-request-sync` 分支。

- **已有 Windows AI 選擇版 1.4.4～1.5.1：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-1.5.2-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-1.5.2-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-1.5.2-CleanUninstall.exe)

合併原作者 `LeihuTW/Leihu-singsing` 的 1.5.1（`9b2014a8939cc0369ffb28d344b2b7f0744d9120`）：日文假名／羅馬拼音、逐首儲存讀音修正、舊日文歌詞字形修復、內建 jf open 粉圓字體與授權、分離進度及具有大小／SHA-256 驗證的多來源模型下載。

保留本機／Claude／Gemini／OpenAI 選擇、音訊強制對齊、播放清單批量匯入與重試、雙向點歌同步、模糊歌名比對、一次確認及記住對應。保留重新辨識時不覆蓋手動修改或任何 AI／音訊對齊結果的行為，也保留直播歌詞切歌時重新傳送相同歌詞的修正；新增的日文標註會一起傳送。

先儲存錄音並關閉程式，執行 Update.exe 選原安裝資料夾。更新包只覆蓋程式與內建字體，不重裝 Python 或模型；歌曲、錄音、設定及 `song-request-links.json` 保留。首次啟用日文標音時，程式會在背景自動下載約 45 MB 的 SudachiPy 字典套件；不需要重裝主程式、安裝系統字體或 ngrok。完整 Setup.exe 會預先安裝日文字典。

來源：`f90bb3c4d8b66abd49b8ce2a43ba0e5ec62997a3`，NSIS 3.11 建置。109 項 Python、11 項同步 JavaScript 與點歌系統 7 項測試通過；另有 3 項 Python 測試依 AI 模式跳過，真實 CTC 模型推論未執行。設定／金鑰、直播歌詞（日文標註與切歌）及麥克風時脈 smoke 通過。實際 SudachiPy 字典與 Pillow 字體繪製通過；錯誤下載來源被檢查碼拒絕並切換備援來源的測試通過。

Chromium 配合實際 Flask／Node 驗證模糊選歌、保留點歌者、反向選歌、重新載入歌曲對應、日文歌詞修復、假名／羅馬拼音、讀音修改及字體設定保存。更新包 24 個程式／字體／授權檔與來源逐一比對一致，不包含 Python、歌曲、模型或使用者設定；封裝及 SHA-256 見 [SHA256SUMS](./SHA256SUMS)。Windows 安裝 GUI、實體麥克風、實際 GPU／模型推論未在雲端驗證，安裝檔未簽章。

---

# 整合版 1.4.10 — 合併原作者 1.4.9

此版本只發佈到 `leihu-song-request-sync` 分支。

- **已有 Windows AI 選擇版 1.4.4～1.4.9：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-1.4.10-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-1.4.10-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-1.4.10-CleanUninstall.exe)

合併原作者 `LeihuTW/Leihu-singsing` 的 1.4.9（`3b36bf2cd3ff611f6678a67d2bff4a454a3d377f`）：USB 麥克風修正、歌詞辨識品質與語言判斷、辨識／線上歌詞切換、高品質模型背景下載、Excel／CSV／歌名批次匯入、佇列排序、錄音對齊、試聽拖曳與匯出音質改善。

保留本機／Claude／Gemini／OpenAI 選擇、音訊強制對齊、播放清單批量匯入與重試、雙向點歌同步、模糊歌名比對、一次確認及記住對應。不需要 ngrok 或新增同步軟體。重新辨識不會覆蓋手動修改、各 AI 供應商或音訊強制對齊的歌詞。

請先儲存錄音並關閉程式，執行 Update.exe 選原安裝資料夾。不需要重新安裝 Python、套件或模型；歌曲庫、錄音、設定與 `song-request-links.json` 都會保留。高品質分離模型未下載完成時先使用標準模型並在背景下載；如要沿用現有模型，請在設定選「標準」。

來源：`006a4790e52eb4c1a4bc3c67c979d2a4871df2cb`，NSIS 3.11 建置。103 項 Python 測試、11 項同步 JavaScript 測試及點歌系統 7 項測試通過；另有 3 項 Python 測試依 AI 模式跳過，真實 CTC 模型推論未執行。設定、直播歌詞及 USB 麥克風時脈 smoke 通過。實際 Flask／Node 配合 Chromium 驗證批次介面、模糊歌名選歌、保留點歌者、歌詞來源切換、反向選歌、跳歌及重新載入後的歌曲對應。Windows 安裝 GUI、實體 USB 麥克風與 GPU／模型推論仍需實機驗證。

更新包的 21 個程式／設定來源檔已逐一比對一致，不包含 Python、歌曲庫、模型及使用者設定；Setup.exe 封裝檢查通過。SHA-256 見 [SHA256SUMS](./SHA256SUMS)。安裝檔未簽章。

---

# 整合版 1.4.7 — 合併原作者更新，保留完整點歌同步功能

**此版本及後續更新只發佈到 `leihu-song-request-sync` 分支。**

- **已有 1.4.4～1.4.7：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-1.4.7-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-1.4.7-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-1.4.7-CleanUninstall.exe)

已合併原作者 `LeihuTW/Leihu-singsing` 的 1.4.5（`18755f8`），包含高品質主唱／合音分離、音量標準化、處理停止／取消及有時間上限的歌詞搜尋。同時保留本機／Claude／Gemini／OpenAI 選擇、YouTube 播放清單批量匯入、音訊強制對齊、雙向點歌同步、YouTube 歌名自動比對、一次確認及記住對應。

請先儲存錄音、關閉程式，再用 Update.exe 選原安裝資料夾；不必重裝 Python、套件或模型，歌曲、設定及 `song-request-links.json` 都會保留。上游高品質分離模型首次使用可能下載約 900 MB；如要沿用現有模型，在設定的主唱分離品質選「標準」。CPU 的自動模式預設使用標準模型。

合併來源：`33cc693db137beced2b742a67db7681a7f74544f`，NSIS 3.11 建置。96 項 Python 測試及 11 項同步 JavaScript 測試通過，另有 3 項 Python 測試依 AI 模式跳過；設定／歌詞顯示 smoke 及 Chromium 雙向同步、音量標準化音訊線路與品質設定驗證通過。CTC 真實模型推論、實際 GPU 分離與 Windows 安裝 GUI 未在本次雲端驗證。高品質失敗退回標準、音量計算、取消工作和舊資料保留已驗證。封裝內容與來源、SHA-256 檢查通過，見 [SHA256SUMS](./SHA256SUMS)；安裝檔未簽章。

---

## Windows AI 選擇版 1.4.6 — YouTube 歌名自動對應

- **已有 1.4.4／1.4.5／1.4.6：[程式更新檔 Update.exe](./LeihuLiantai-windows-ai-choice-1.4.6-Update.exe)**
- [首次安裝／修復用 Setup.exe](./LeihuLiantai-windows-ai-choice-1.4.6-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-1.4.6-CleanUninstall.exe)

先儲存錄音並關閉練唱台，再執行 Update.exe 選原安裝資料夾；不用重裝 Python、套件或模型。更新會保留歌曲、設定與 `song-request-links.json` 對應紀錄。**點歌系統也須更新到 `feat/leihu-song-request-sync` 分支最新版**，才能完整支援只綁定對應、保留原點歌項目的行為。

本版會清理 YouTube 歌詞／Official MV／HD 標記，結合歌手、曲名中繼資料及繁簡體別名自動尋找歌曲。例如「下一個天亮」會對應「郭靜 下一個天亮 歌詞」。同名或版本無法區分時，點候選確認一次即可；對應會保存在本機，重新啟動仍可沿用，並可按「更改對應」修正。反向選歌使用正式歌名與已保存的對應，避免建立重複歌曲。不需要新增軟體或相依套件。

來源：`e4b33080f4d08fc94544baea7837641b6d87116e`，使用 NSIS 3.11 建置。點歌系統 7 項、練唱台 16 項測試通過，並以實際 Flask／Node 程式與 Chromium 驗證截圖案例、自動對應、一次確認、重新載入記憶及保留原點歌資訊。封裝內容與來源比對及 SHA-256 檢查通過，見 [SHA256SUMS](./SHA256SUMS)。Windows 安裝 GUI 仍需實機驗證；安裝檔未簽章。

---

## Windows AI 選擇版 1.4.5 — 點歌系統雙向同步

- **已有 1.4.4／1.4.5 安裝：[只更新程式的 .exe](./LeihuLiantai-windows-ai-choice-1.4.5-Update.exe)**
- [首次安裝／修復用完整安裝檔](./LeihuLiantai-windows-ai-choice-1.4.5-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-1.4.5-CleanUninstall.exe)

已有 Windows AI 選擇版不需要解除安裝或重裝執行環境。請先儲存錄音、關閉練唱台，執行 **Update.exe** 並選擇原本安裝資料夾。程式更新檔只更新程式，不會下載或安裝 Python、套件、模型或其他軟體，也不會覆蓋歌曲庫、錄音、API 金鑰與設定。未完成安裝或更舊版本請使用 Setup.exe。完整安裝檔的「更新」模式會沿用既有資料並檢查相依套件；若只需這次功能，優先使用 Update.exe。

更新後，在練唱台勾選「同步點歌系統『正在播放』」。搭配 `samael-leung/twitch-song-request-system` 的 `feat/leihu-song-request-sync` 分支，沿用其最新上游瀏覽器設定精靈與授權流程；不需通道或額外同步軟體。雙向選歌、原歌曲保留、重複事件與版本衝突處理均包含在此版本。

建置來源：`b9fb020cbe89d372753a09d2677faedec723da15`，NSIS 3.11。SHA-256 見 [SHA256SUMS](./SHA256SUMS)。已驗證編譯、封裝完整性、同步檔案與來源一致，以及更新檔不包含執行環境／使用者資料；同步測試及實際 Chromium 雙向操作通過。Windows 安裝與更新 GUI 仍需實機驗證。安裝檔未簽章。

---

## 歷史版本 1.4.4


- [安裝檔](./LeihuLiantai-windows-ai-choice-1.4.4-Setup.exe)
- [完整移除工具](./LeihuLiantai-windows-ai-choice-1.4.4-CleanUninstall.exe)

首次啟動可選本機 Ollama 或 Claude／Gemini／OpenAI API。API 模式不下載 Ollama 或語言模型。本機模式在儲存設定後依硬體選模、下載並驗證；也可指定模型。

已有安裝請關閉程式，安裝到原資料夾並選更新，保留歌曲、錄音、設定及模型。完整移除預設保留資料，API-only 安裝不會清理其他程式的本機模型；曾使用本機模式時仍可清理已記錄的模型。

來源提交：`dadaafd68c2711d6be42ccca5c4bd6fa7bdc110c`。以 NSIS 3.11 建置，SHA-256 見 [SHA256SUMS](./SHA256SUMS)。供應商合約、設定介面、硬體選模及清理測試通過；Windows GUI／GPU、真實 API 帳戶仍需實機驗證。安裝檔未簽章。此目錄其他 localModel 檔案為歷史版本，請使用上方 AI 選擇版下載。

新增音訊強制對齊：中文普通話／英文，以 Wav2Vec2／CTC 對齊主唱音訊並儲存逐字時間，不需要 API。首次按「依音訊強制對齊」會下載對齊模型；請貼上整首、同版本的完整歌詞。已有 1.4.4 請重新下載安裝檔更新，以安裝新增套件。

新增 YouTube 播放清單批量匯入：可選曲、逐首處理、停止剩餘項目、重試失敗或中斷項目，並保留批次紀錄。已有 1.4.4 請重新下載安裝檔更新程式，無新增套件需求。

中文強制對齊改用 ydshieh/wav2vec2-large-xlsr-53-chinese-zh-cn-gpt，公開字典包含 7,322 個漢字（繁簡體），解決「眠、徘、徊」缺字問題。更新後首次中文對齊自動下載約 1.2 GB 的新模型，繁體顯示保留；仍可能缺少罕見字，歌唱效果需播放確認。
