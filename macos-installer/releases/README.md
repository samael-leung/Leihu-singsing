# macOS 原始上游移植版 2.4.3 — build 1

來源上游：`dfa9eebe2c50b8de3aa35f20450d101f0fd93a74`；Mac 程式提交：`8c5cbad4eb8464ade825b27ec6d5254974f5e072`。只發佈至 `macos-upstream`，既有 Windows 與舊 Mac 分支保留。

**[下載 Mac 安裝包](./LeihuLiantai-macOS-2.4.3-1.zip)**，支援原生 **Apple Silicon arm64 與 Intel x86_64**，需要 macOS 14+、Homebrew 與 Xcode Command Line Tools。

1. 解壓到可寫入的資料夾，例如 `~/Applications/LeihuLiantai`。
2. 首次雙擊 **Install-Mac.command**，或執行 `bash setup/install-mac.sh`。
3. 完成後雙擊 **Start-Mac.command**。有 Chrome／Edge／Brave 時開獨立練唱視窗，否則使用預設瀏覽器。
4. 修復：**Repair-Mac.command**；更新：關閉練唱台後執行 **Update-Mac.command**。

這是包含程式與安裝腳本的 ZIP；原生套件會在目標 Mac 依晶片下載，不含 Windows EXE、Mac `.app`／DMG、內嵌 Python 或模型。模型在首次使用功能時下載。詳見包內 README_MACOS.md。

原始上游的分軌、音高、歌詞／MMS 對齊、逐字微調、錄音評分、匯出、OBS 歌詞與 Claude 功能均保留，核心 app.js 完整保留。音訊處理先採 CPU，模型仍放在隔離的處理程序。Intel 固定最後一代官方 PyTorch wheel 與相容的 Separator／CTranslate2；高品質模型保留標準模型備援。Mac 全域快捷鍵需要輔助使用／輸入監控權限；Chrome 錄音需要麥克風權限。

Linux 的 **15 項測試**、語法檢查與 Chromium／Flask 介面驗證通過。包括原生資料夾橋接、最近焦點視窗快捷鍵、實際音訊播放／暫停、MMS 儲存／需檢查標記、CSV 匯出與上游 YouTube 解鎖／匯入／搜尋，沒有頁面程式錯誤。原生 OS 邊界與聲學模型輸出採受控資料。ZIP 的 **48 個程式／資源檔**逐一符合來源，指令執行權限、完整性、更新 manifest、個人資料排除與更新保留資料均已核對。

原生 Apple Silicon／Intel 依賴驗證請查看 [macOS CI](https://github.com/samael-leung/Leihu-singsing/actions/workflows/macos.yml?query=branch%3Amacos-upstream)；發佈時仍在執行，尚未宣稱原生安裝測試通過。麥克風、音效輸出、Quartz 權限與實際大型模型仍需 Mac 實機確認。

大小：3,664,871 bytes。SHA-256：`ca368c4518e7dc084177cca89945dd80b84a73572819488c9d98c35def14ad32`。歌曲、錄音、模型、金鑰與設定不在 ZIP 或更新清單內。
