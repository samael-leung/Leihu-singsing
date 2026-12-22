# macOS 原始上游移植版 2.4.3 — build 1

來源上游：`dfa9eebe2c50b8de3aa35f20450d101f0fd93a74`；Mac 程式提交：`8c5cbad4eb8464ade825b27ec6d5254974f5e072`。只發佈至 `macos-upstream`，既有 Windows 與舊 Mac 分支保留。

## 發佈狀態更正

這份 ZIP 是**尚未經 Apple Developer ID 簽署或公證的原始碼開發測試包**，不是已通過 Gatekeeper 的正式安裝包。先前「解壓後雙擊 Install-Mac.command」的使用者安裝說明不完整，現已撤回。

macOS 顯示「Apple 無法驗證是否為惡意軟體」時，表示它無法驗證此下載腳本的來源；不等於已偵測到病毒，也不代表這份程式已經通過安全驗證。一般使用者請等待正式已簽署與公證的版本。這是維護者的發佈責任，使用者不需申請 Apple Developer 帳號。

[原始碼測試 ZIP](./LeihuLiantai-macOS-2.4.3-1.zip) 保留供開發與審閱。檔案雜湊及完整性檢查不等同 Apple 發佈者簽署或公證。此處目前沒有已完成 Apple 認證的 `.pkg`／`.app`／DMG。

正式流程與驗收條件：[Apple 簽署與公證](../../tools/MACOS_NOTARIZATION.md)。

原始上游的分軌、音高、歌詞／MMS 對齊、逐字微調、錄音評分、匯出、OBS 歌詞與 Claude 功能均保留，核心 app.js 完整保留。音訊處理先採 CPU，模型仍放在隔離的處理程序。Intel 固定最後一代官方 PyTorch wheel 與相容的 Separator／CTranslate2；高品質模型保留標準模型備援。Mac 全域快捷鍵需要輔助使用／輸入監控權限；Chrome 錄音需要麥克風權限。

Linux 的 **15 項測試**、語法檢查與 Chromium／Flask 介面驗證通過。包括原生資料夾橋接、最近焦點視窗快捷鍵、實際音訊播放／暫停、MMS 儲存／需檢查標記、CSV 匯出與上游 YouTube 解鎖／匯入／搜尋，沒有頁面程式錯誤。原生 OS 邊界與聲學模型輸出採受控資料。ZIP 的 **48 個程式／資源檔**逐一符合來源，指令執行權限、完整性、更新 manifest、個人資料排除與更新保留資料均已核對。

原生 Apple Silicon／Intel 依賴驗證請查看 [macOS CI](https://github.com/samael-leung/Leihu-singsing/actions/workflows/macos.yml?query=branch%3Amacos-upstream)；發佈時仍在執行，尚未宣稱原生安裝測試通過。麥克風、音效輸出、Quartz 權限與實際大型模型仍需 Mac 實機確認。

大小：3,664,871 bytes。SHA-256：`ca368c4518e7dc084177cca89945dd80b84a73572819488c9d98c35def14ad32`。歌曲、錄音、模型、金鑰與設定不在 ZIP 或更新清單內。
