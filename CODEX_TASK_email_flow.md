# Codex 任務：問診結果自動寄信流程

請接手 /Users/morgan/admission-differential-project，開發「問診結果自動寄信」流程。先閱讀 HANDOFF.md（最上方 2026-12-15 的狀態總結）、README.md、discord_prototype.py（`IntakeView.run_model`）、overview_prototype.py、intake.py（`Intake.summary`）與 model_runner.py，並確認目前 Git 狀態與 Clinical gateway 狀態。

## 目標
醫師在 Discord 確認摘要並用 Claude 或 Codex 產生鑑別後，系統把「醫師確認過的摘要＋模型鑑別結果」整理成一封精簡的信件，寄到使用者指定的信箱，方便在電腦或醫院信箱閱讀與保存。

## 先參考既有寄信做法，不要另起爐灶
- /Users/morgan/medical-answer-email-workflow/medmail/mail.py（Discord #醫學 → 回答 → Mail.app 寄到醫院信箱）
- /Users/morgan/rounds-brief/rounds_brief.py（晨報經 Mail.app 寄出）
沿用它們已驗證可行的 Mail.app 寄送方式、收件人設定方式與錯誤處理；不要修改那兩個專案，必要時複製或抽出共用函式到本專案。不要讀取或輸出任何密碼、token。

## 需要先問使用者再決定（不要自行假設）
1. 收件人信箱（與 medmail 同一個醫院信箱，或其他）。收件人放在本機設定檔或環境變數，不寫進程式碼或 Git。
2. 觸發方式：鑑別產生後全自動寄出，或在結果下方加「寄到信箱」按鈕由醫師按（建議先做按鈕，自動寄出做成可開關的選項）。
3. 信件主旨格式與內容長度上限。

## 信件內容規格
- 主旨：主訴＋時間，例如「[問診] 發燒、呼吸喘 12-15 21:50（虛構案例）」。
- 內文：醫師確認的摘要（`Intake.summary()`，已是只列已填項目）＋模型名稱＋主要鑑別與不可遺漏診斷（含支持與待補）＋「需確認：可能矛盾」與「本工具未設欄位的檢查」若有。
- 必須標示：虛構案例、模型草稿需人工審閱、主訴模組內容尚未經臨床驗證、未列項目為未知不代表陰性。
- 只寄醫師已確認的摘要快照；若產生期間資料已變更，信中須註明或不寄出。精簡，不加入使用者沒要求的內容。

## 安全與資料邊界（必須遵守）
- 僅限虛構／合成案例；不得處理或寄出任何真實病人識別資訊（姓名、病歷號、身分證號、生日、床號等）。寄出前做基本檢查，偵測到疑似識別資訊就拒寄並提示。
- 開發與測試一律用 dry-run（產生信件內容但不寄出，或寄送函式以 mock 取代）。**第一次真正寄信前必須取得使用者明確同意**，且只寄給使用者確認的收件人。
- 寄信失敗不能影響問診資料；失敗時在 Discord 以 ephemeral 訊息告知，可重試，不重複寄出同一份。
- 不要修改 Hermes 設定、其他 gateway 或 ~/.hermes-clinical 外掛載入器；不要放寬工具權限。

## 部署規則
- 程式透過 ~/.hermes-clinical/plugins/admission-demo 直接載入本專案，修改後需重啟 Clinical gateway（`launchctl kickstart -k gui/$(id -u)/ai.hermes.clinical.gateway`）才生效。
- **重啟前必須先問使用者**：重啟會清除進行中的問診記憶體資料。重啟前執行 `ps -axo pid,command | grep -E 'claude -p|codex exec'` 確認沒有進行中的模型任務，並查看 ~/.hermes-clinical/logs/gateway.log 最近的「admission demo interaction」時間。
- 重啟後確認 log 出現「[Discord] Connected as Hermes Clinical」且無新的 ERROR／Traceback。

## 開發與交付
- 新開分支 `codex/email-flow`，從 `main` 開始；完成後跑全部測試（`/Users/morgan/.hermes/hermes-agent/venv/bin/python -m pytest -q`，目前 54 項通過），新增寄信相關測試（內容組成、識別資訊拒寄、失敗重試、不重複寄出、dry-run）。
- 不要 push 或合併到 main，等使用者確認。
- 更新 HANDOFF.md 最上方：做了什麼、測試結果、部署狀態、尚待 Discord／iPhone 與真實寄信實測的項目、需要使用者決定的事項。
- 回覆一律使用繁體中文。
