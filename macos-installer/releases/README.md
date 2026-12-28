# macOS 原始上游移植版 2.4.5 — build 2

2026-12-28；上游 `c765e19ebfc2776657cbad7d7db4d6c24d130005`；程式來源 `ca512d7`。只發佈至 `macos-upstream`，支援 Apple Silicon arm64 與 Intel x86_64 的安裝設定。

**這是未經 Apple Developer ID 簽署／公證的原始碼測試包，尚不是通過 Gatekeeper 的正式安裝包。** 使用者不需申請開發者帳號；正式簽署與公證由發佈維護者負責。先前直接雙擊下載腳本的安裝說明已撤回。檔案雜湊與完整性不等同 Apple 認證。

[新版原始碼測試 ZIP](./LeihuLiantai-macOS-2.4.5-2.zip) · [Mac 說明](../../README_MACOS.md) · [簽署與公證流程](../../tools/MACOS_NOTARIZATION.md)

本次合併上游歌詞精準對齊、主唱與合音一起分析、線上句子時間、響度重算及啟動／磁碟效能改善，功能與介面跟隨原始上游 2.4.5，僅保留必要 macOS 平台適配；不加入 Windows 整合分支的背景音樂、點歌同步、其他自訂功能或 VST 相容修正。

Linux 的 19 項測試、Chromium／Flask 介面驗證通過，包括合成音訊播放／暫停、原生資料夾橋接、焦點視窗快捷鍵、MMS 儲存與低信心標記、CSV 匯出及上游 YouTube 解鎖／匯入／搜尋，沒有頁面程式錯誤。原生 OS 邊界與大型模型回覆使用受控資料；未宣稱 Mac 音效、麥克風、Quartz 權限或完整模型實機通過。新的原生 Apple Silicon／Intel 依賴驗證可查看 [macOS CI](https://github.com/samael-leung/Leihu-singsing/actions/workflows/macos.yml?query=branch%3Amacos-upstream)；前次工作未執行測試便取消，不能視為通過。

ZIP 的 49 個程式／資源檔、指令執行權限、完整性、更新 manifest 及更新保留資料已核對。大小 3,673,026 bytes；SHA-256 `daf8620ea94460f7cb6149e3f53b33e27d826150c0b87bff1aa110cc24bba394`。歌曲、錄音、模型、金鑰與設定不在 ZIP 或更新清單內，已處理歌曲不需重新分離。

[歷史 build 1 原始碼測試 ZIP](./LeihuLiantai-macOS-2.4.3-1.zip) 保留，亦未經 Apple 簽署／公證。
