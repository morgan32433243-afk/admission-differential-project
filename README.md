# 腹痛問診 Discord 原型

問診寄信開發分支：產生鑑別後會使用已確認摘要建構郵件；本機 `email_local.json` 設定收件人、`new pa` 主旨及自動觸發。此檔不納入 Git。經使用者同意後，已準備一次性 Gmail 預覽模式，啟動後只允許提交一封；醫院信箱正式寄送尚未啟用。摘要變更或疑似識別資訊會阻擋；Mail.app 提交結果不明時不自動重寄。重複檢查依摘要雜湊，因此不同虛構案例的完全相同摘要也會被阻擋。識別檢查並不保證可辨認所有識別資訊，仍僅限合成案例。

2026-12-08 總覽介面：`overview_prototype.py` 以多則同時顯示的訊息排列各問診區，症狀、病史和檢查用按鈕切換未知／有／無；共用數值與診斷控制。使用者指定的 LQQOPERA 為 Location、Quality、Quantity/Time course、Onset、Precipitating、Exacerbating、Relieving、Accompanying；放射另列補充。入口 `#腹痛總覽測試` 已部署，Clinical gateway 已重新連線，但尚未在 Discord／iPhone 實際操作驗證，舊入口保留。訊息及按鈕可被所在頻道成員看見；只允許建立者操作，僅用虛構案例。資料只存在記憶體，逾時或重啟會遺失。

目前狀態（2026-12-07）：原型已安裝於 Hermes Clinical #0520，限定診斷阿丟狗 #general 與其討論串，以 `@診斷阿丟狗 #腹痛測試` 啟動，僅用虛構病例。使用者已成功觸發並填寫；Discord 端的完整鑑別、模型登入環境與分數流程尚待端到端驗證。本專案是開發原型，不供臨床使用。

此版本只供虛構案例測試：以 Discord 勾選腹痛問診，輸入疼痛程度與補充資料，顯示摘要，並可選擇呼叫 Claude Code 或 Codex 產生初步鑑別。另接入 Clinical Compass 的 BISAP 示例，需確認已診斷胰臟炎及資料為入院24小時內；它是預後評估而非診斷。舊分頁版已接入 Clinical gateway，完整流程尚未端到端驗證；尚未接入 Obsidian。模板內容仍需臨床審查。

未勾選即未知，不等於否認；另有症狀、病史及檢查的明確陰性頁，衝突選項會拒絕。生命徵象與常用抽血分組輸入，採固定顯示單位及每組一個自由文字時間；空白為未知。僅驗證非負有限數字，沒有臨床範圍、單位轉換或時間格式驗證，填入前須自行確認；舊的自由文字補充亦保留。模板及臨床內容仍待審查，不要用於真實病人或臨床決策。

## 現況與操作

專案同時提供獨立 Discord bot 原型與已部署的 Clinical gateway 外掛。獨立 bot 需要獨立測試 bot、允許使用者 ID 及測試伺服器 ID；此替代方式尚未連線測試。使用現有 Python 環境的 discord.py，測試前確認版本相容。

在安全方式提供 `ADMISSION_DISCORD_BOT_TOKEN`、`ADMISSION_DISCORD_USER_ID`、`ADMISSION_DISCORD_GUILD_ID` 環境變數後執行 `python discord_prototype.py`，在指定測試伺服器使用 `/abdominal_intake`。不要把 token 寫入此專案、訊息或 Git。啟動時會將此 bot 的指令同步到指定測試伺服器，須先檢查 bot 的權限及其現有指令；不應共用目前 Hermes bot token。程式不自動啟動、部署或更改 gateway。

互動只限指定帳號及伺服器，回覆使用 ephemeral 訊息；此限制不等於正式的安全或臨床資料保護驗證。每次執行只存於記憶體，重啟或互動逾時後內容會遺失；30 分鐘後視圖過期。模型在同一原型程序內限制一次一項，忙碌時請稍後再試，沒有跨 gateway 佇列。Claude 與 Codex 使用獨立受限程序；不搜尋網路，呼叫仍將資料送往各自模型服務。尚無持久化、跨服務協調、復原機制或完整 Discord 錯誤處理。

Codex 與 Claude Code 已分別用合成案例實際呼叫成功；新格式分「主要鑑別」與「不可遺漏診斷」，模型回傳的候選診斷不因超過八項而被默默省略，長訊息分段輸出。空的不可遺漏區不代表已排除危險診斷；分類與順序均需醫師審閱。Claude 需在能存取既有登入的執行環境下運作，正式 gateway 執行環境尚未驗證。BISAP 程式直接呼叫本機 Clinical Compass，不是 AI 心算；完整及缺值測試通過。該項目前獨立輸入，計算完成後再次產生鑑別時附在結果末尾；尚未自動抽取數值、依診斷推薦工具或將分數綁定特定診斷。須審查工具版本與來源。任何收案資料變更後提示重新計算。

`clinical_gateway_plugin.py` 已作為 `admission-demo` 安裝並啟用於 Clinical gateway，預設僅攔截診斷阿丟狗的 #general 頻道中、通過 gateway 授權使用者的 `#腹痛測試`；每個互動畫面限建立者使用，以現有 Discord client 傳送互動，不同步斜線指令。若另設 `ADMISSION_DEMO_USER_ID` 可再限單一使用者。Clinical gateway 已重新連線；尚未完成 Discord 使用者端實測。已用模擬 gateway 測試，不等於完整實際驗證。

測試結束欲停用：以 `HERMES_HOME=/Users/morgan/.hermes-clinical` 執行 `python -m hermes_cli.main plugins disable admission-demo`，再重啟 Clinical gateway；勿影響 email gateway。停用或重啟前先確認目前任務及使用者授權。

## 本機測試

```sh
/Users/morgan/.hermes/hermes-agent/venv/bin/python -m unittest -v
```

單元測試不連線 Discord、不呼叫模型、不讀取病人筆記或寄信。完成真實 Discord 手機操作測試前，不能宣稱互動元件已驗證。
