# 雷虎練唱台 macOS

原始上游 [LeihuTW/Leihu-singsing](https://github.com/LeihuTW/Leihu-singsing) **2.5.0**（`c749315`）的 macOS 移植版，分支 **`macos-upstream`**，支援 **Apple Silicon arm64 與 Intel x86_64**。現有 Windows 整合分支保留。

## 發佈狀態：未完成 Apple 簽署與公證

目前的 ZIP 是**原始碼開發測試包**，尚未經 Apple Developer ID 簽署或 notarization（公證），不應標示為可直接雙擊安裝的正式 Mac 安裝包。macOS Gatekeeper 可能顯示「Apple 無法驗證是否為惡意軟體」；這表示無法驗證發佈來源，並不等於已偵測到病毒，也不代表本專案已通過安全驗證。

先前「解壓後直接雙擊 Install-Mac.command」的說明不完整，現已更正。**一般使用者請等待經合法 Developer ID 簽署、公證並通過 Gatekeeper 評估的正式安裝包。** 開發者帳號及簽署作業由發佈維護者負責，使用者不需為了安裝而申請帳號。

程式邏輯、平台相容性測試與 Apple 簽署／公證是不同的驗證；測試通過不代表 Gatekeeper 已接受。目前尚無已完成認證的 Mac 安裝檔。

- [Mac 功能、搬移與限制](README_MACOS.md)
- [正式簽署、公證與發佈驗收流程](tools/MACOS_NOTARIZATION.md)
- [原始碼開發測試包與驗證紀錄](macos-installer/releases)

本次為 Mac build 3，合併上游合唱測試版、逐句調整視窗、歌詞標音、切歌錄音、匯出檔名與效能修正。僅含上游功能與 Mac 平台適配。

## 保留的上游功能

- 用 AI 模型把歌拆成**主唱、合音、伴奏**三軌（有顯示卡時用高品質 Roformer 模型分離主唱與合音）
- 分析主唱的**旋律**，可切換「原聲曲線」或「音符區塊」顯示
- **辨識歌詞**並對上時間，中文轉成台灣繁體；也會到 LRCLIB、網易雲、酷狗搜尋歌詞，與辨識結果比對後讓你選一版；也可以匯入 LRC／SRT／TXT 歌詞檔
- **升降 KEY、調整速度**練唱（用所有 CPU 核心轉換）；唱的時候會依你的音域**建議適合的 KEY**
- 可以關掉旋律只看歌詞（五行）；也有給 OBS 用的**去背直播歌詞**畫面，跟著播放同步上色
- 開麥克風時即時顯示你的音高，有音量表、增益與自動調整、防爆音；錄音後在本機**自動評分**，標出最需要練的句子
- 把你的錄音和合音、伴奏混音後**匯出 MP3／WAV、直式影片（旋律線條＋歌詞）或成績卡圖片**，一鍵開啟 FB、IG、X、Threads 分享
- 播放時自動**音量標準化**（LUFS），每首歌差不多大聲
- **合唱（測試版）**：兩台練唱台用邀請碼直接連線，和別人即時一起唱；伴奏、歌詞、播放同步，人聲自動對齊，也有給 OBS 用的對齊聲音來源
- **合唱（測試版）**：兩台練唱台以邀請碼連線，伴奏、歌詞、播放與 KEY 同步，並提供 OBS 聲音來源。
- **批次加入**：多個 YouTube 網址、歌單網址、「歌手 歌名」搜尋或 Excel／CSV 歌單，依序排隊下載處理，可調整順序
- 歌曲庫可自訂分類（例如中文歌、日文歌）並用關鍵字搜尋

歌曲處理都在本機完成（有 NVIDIA 顯示卡時用 GPU 加速）。只有兩個功能會連網使用 Claude，而且需要自己的 Anthropic API 金鑰：「Claude 精準對齊歌詞」和「練習建議」。

## Mac 相容性

- 兩種晶片分別固定原生套件組合。Intel 使用最後一代官方 Mac PyTorch wheel，搭配相容的 audio-separator 與 CTranslate2。
- 音訊分離、音高、Whisper 與 MMS 先採 CPU；仍使用隔離的處理子程序，保留標準／高品質模型路徑與備援。沒有宣稱 CUDA、CoreML 或 Metal 加速。
- 保留原始上游 Claude 設定、MMS、逐字微調、歌詞備份、錄音評分、匯出與 OBS 歌詞畫面。YouTube 仍沿用上游「點左上標題五下開啟」的設定。
- Finder 顯示匯出檔、瀏覽器中的原生資料夾選擇、外接磁碟辨識、OBS／Streamlabs 偵測及全域快捷鍵皆有 Mac 對應。
- 麥克風及全域快捷鍵需要使用者授予 macOS 權限；原生 WebKit 桌面模式可選，錄音建議使用 Chrome。

## 驗證與原始來源

Linux 的 23 項自動測試與 Chromium／Flask 瀏覽器驗證已通過：原生介面橋接、快捷鍵送到正確視窗、實際音訊播放／暫停、歌詞搜尋、MMS 儲存／低信心標記、CSV 匯出與上游 YouTube 解鎖／匯入／搜尋。原生 OS 邊界及聲學推論採受控測試資料。

`tests/` 驗證平台選擇、CPU provider、啟動與清理、原生資料夾參數、多視窗快捷鍵與更新資料保留。`.github/workflows/macos.yml` 為 Apple Silicon 與 Intel 各設原生安裝／載入檢查，模型不會在 CI 下載。原生硬體的麥克風、音效輸出、Quartz 權限及實際大型模型仍需 Mac 實機確認。

完整原始說明：[README_UPSTREAM.md](README_UPSTREAM.md)。授權：[LICENSE.md](LICENSE.md)，保留原作者雷虎肯茲的版權與授權。
