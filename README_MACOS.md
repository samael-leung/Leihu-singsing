# Mac 安裝與使用

本分支來自原始上游 2.5.0（`c749315b6d643364d4aad05f6a8d48316d0fb702`），Mac build 3，目標為 Apple Silicon 與 Intel。

**目前是未經 Apple 簽署／公證的開發測試版本，尚無通過 Gatekeeper 驗證的正式安裝包。** 先前直接雙擊 `.command` 的使用者安裝說明不完整；macOS 可能阻擋這些下載的腳本。簽署與公證由發佈維護者負責，使用者不需申請開發者帳號。正式發佈要求見 [簽署與公證流程](tools/MACOS_NOTARIZATION.md)。

本次合併上游 2.5.0 合唱測試版、逐句調整視窗、歌詞標音、切歌錄音、匯出檔名與效能修正，功能與介面採用最新上游，另保留必要 macOS 平台適配。不加入 Windows 整合分支的點歌同步、背景音樂、其他自訂功能或 VST 相容修正。Windows DLL 不適用 macOS。

## 環境

- macOS 14 或更新版本，原生 arm64／x86_64；Apple Silicon 不使用 Rosetta。
- 建議 16 GB 記憶體與 10 GB 以上空間；CPU 處理大型歌曲與模型會較慢。
- 從 https://brew.sh 安裝 Homebrew，執行 `xcode-select --install` 完成 Command Line Tools。
- 專案應放在可寫入、路徑固定的位置，例如 `~/Applications/LeihuLiantai`。

## 安裝

正式使用者安裝流程需等已簽署／公證的安裝包完成後再確認。目前 ZIP 及其中的 `.command` 腳本僅屬原始碼測試發佈，不應當成已受 Apple 驗證的安裝入口。

安裝器辨識晶片並準備 Python 3.11、ffmpeg、編譯工具、音訊套件、pywebview 與 Quartz。Apple Silicon 使用 PyTorch 2.8.0／Separator 0.30.2，Intel 使用 PyTorch 2.2.2／Separator 0.23.0 與 CTranslate2 4.0.0；兩組都固定 NumPy 1.26.4，避免舊版 Intel 原生模組的 NumPy 2 ABI 衝突。安裝後會實際匯入套件並檢查 CPU provider 及 MMS API，不下載模型。

模型在首次分離、辨識或 MMS 對齊時下載。原始上游的 Claude 對齊與練習建議使用自己的 Anthropic 金鑰；其餘處理在本機執行。CPU 的高品質模型較慢，失敗時沿用上游標準模型備援；實際效果仍依模型與相依套件相容性。

## 啟動與關閉

完成可信安裝後，啟動器設計為使用 Chrome／Edge／Brave 的獨立 app-mode 視窗，未安裝時使用預設瀏覽器；另有原生 WebKit 視窗與伺服器模式。正式包的啟動入口仍需經 Mac 實機及 Gatekeeper 驗收。

重複啟動同一份程式會沿用伺服器；其他程式占用預設 8765 時會選其他連接埠。沒有系統管理員權限或防火牆開放需求；伺服器只綁定本機位址。

## 麥克風與全域快捷鍵

Chrome 首次使用麥克風時按允許，並在「系統設定 → 隱私權與安全性 → 麥克風」允許 Chrome。請在練唱台設定選擇 Mac 上的音樂輸出與監聽裝置。

快捷鍵由啟動器的 Quartz helper 處理。若顯示未註冊，請允許 Terminal／Python 的「輔助使用」與「輸入監控」，再關閉練唱台並重新啟動。Ctrl＝Control（⌃）、Alt＝Option（⌥）、Win＝Command（⌘）；保留原設定格式，可在設定畫面重設。F21～F24、Pause、ScrollLock 沒有 Mac 實體鍵碼，請改綁其他鍵。錄製新快捷鍵時會暫時釋放全域組合，避免重複觸發；多個主視窗只控制最近有焦點的練唱頁。

## 從 Windows 搬移已處理歌曲

關閉兩邊練唱台，複製 `library/`（含 takes、lyrics_history、分軌、旋律與移調快取），並可複製 `models/`、`config.json`、`ui_prefs.json`、`usage.json`、`setlist.json`、`setlists/`、`queue.json`。不複製 Windows 的 `python/`、`.venv` 或 CUDA 套件，Mac 重新安裝自己的原生套件。

歌曲不用重新分離。Windows 的磁碟機／UNC 儲存路徑在 Mac 先沿用本專案的 `library/` 與 `models/`，保留原設定檔內容；若資料在外接硬碟，到「設定 → 儲存空間 → 改用已有資料夾」重新選擇。Mac 原生資料夾選擇也可在 Chrome 裡使用。裝置名稱與系統權限需要在 Mac 重新設定。

## 更新與修復

更新器設計在停止練唱台後套用更新；目前 `Update-Mac.command` 同樣尚未完成 Apple 簽署／公證，不能當成正式已驗證的更新入口。下載固定 Mac 分支的安裝包，檢查大小與 SHA-256、每個程式檔的 SHA-256、目錄及連結限制，備份舊程式到 `logs/mac-update-backups/` 後更新程式；寫入失敗時恢復已改過的程式檔。歌曲、錄音、模型、金鑰與設定不在更新清單中。接著檢查／補齊此晶片的套件；套件步驟中斷可用 Repair-Mac.command 重試。

`Repair-Mac.command` 不會刪除資料。若發現 `.venv` 的晶片或 Python 不同，會先更名備份，再重建原生套件。Mac 不執行 Windows 的 Update.exe，也不會顯示 Windows 安裝檔更新提示。

## 診斷

- `logs/mac-server.log`：伺服器與音訊處理訊息。
- `logs/mac-hotkeys.log`、`hotkeys_status.json`：全域快捷鍵與權限狀態。
- `logs/desktop.log`：選用 WebKit 視窗訊息。
- `python tools/check-mac-runtime.py`：Mac 套件、CPU 分離與 MMS 核心檢查（不下載模型）。

Linux 測試可以驗證邏輯與介面，不能取代 Mac 麥克風、音效裝置、Quartz 權限與大型模型實機驗證。
