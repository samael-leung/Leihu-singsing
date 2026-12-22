# 正式 Mac 發佈：簽署、公證與 Gatekeeper 驗收

目前公開的 ZIP 是原始碼開發測試包，沒有 Apple Developer ID 簽章或公證票證。GitHub Public、SHA-256 正確、相依性測試通過，都不能代替 Apple 對發佈者及套件的驗證。

## 發佈者需要準備

- Apple Developer Program 團隊與有效的 Developer ID 憑證。
- 發佈 `.pkg` 時使用 Developer ID Installer 身分；若另包裝 `.app`，其可執行程式與巢狀程式需以 Developer ID Application 適當簽署。
- 在受控 Mac 建置機的 Keychain 或受保護的 CI 設定中保存憑證與公證憑證。私鑰、憑證密碼與帳號憑證不得寫入 repo、安裝包、記錄檔或聊天。
- 可使用 Xcode Command Line Tools 的原生 Mac 建置環境。

這些是發佈維護者的責任，程式使用者不需為了安裝而申請開發者帳號。目前未配置可用簽署身分，尚不能產出正式已驗證的 Mac 安裝包。

## 發佈順序

1. 在 Apple Silicon 與 Intel 原生環境確認相依套件、音訊流程、麥克風、快捷鍵及更新資料保留。
2. 建立正式的使用者安裝包。安裝程式碼與使用者資料需有明確邊界，既有歌曲、錄音、模型、金鑰及設定不得被套件覆蓋。安裝目的地及 `.venv` 可寫性需以實際安裝驗證。
3. 以合法 Developer ID 身分簽署可執行程式及安裝包，使用安全時間戳並驗證憑證鏈。
4. 使用 Apple `notarytool` 提交最終簽署包，確認回覆為 **Accepted**。失敗時檢查 Apple 回傳的問題並修正建置，不發佈該包。
5. 以 `stapler` 附加 Apple 公證票證，對票證再次驗證。
6. 使用 macOS Installer／Gatekeeper 驗收最終下載檔，另驗證從瀏覽器重新下載及離線情境。
7. 確認上述檢查都通過後，才計算最終檔案大小／SHA-256、更新下載索引，並將檔案標示為正式已簽署、公證版本。

## 驗收命令（針對已簽署且已獲公證的最終 pkg）

```sh
pkgutil --check-signature LeihuLiantai-macOS.pkg
xcrun stapler validate LeihuLiantai-macOS.pkg
spctl --assess --type install --verbose=4 LeihuLiantai-macOS.pkg
```

三項都必須成功。這些命令只用於驗證，不能產生簽署身分或替代 Apple 的公證結果。

Apple 官方資料：

- [Notarizing macOS software before distribution](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution)
- [Packaging Mac software for distribution](https://developer.apple.com/documentation/security/packaging-mac-software-for-distribution)
- [Developer ID](https://developer.apple.com/developer-id/)
