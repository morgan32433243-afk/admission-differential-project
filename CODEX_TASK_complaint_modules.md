# Codex 任務：建立主訴模組（present illness 問法與鑑別）

你在 /Users/morgan/admission-differential-project 工作（住院新病人鑑別診斷工具，Discord 問診原型）。
開始前先讀 HANDOFF.md、README.md，並看 intake.py 的 SECTIONS、MEASURES、TREATMENTS、PMH_KEYS 等資料結構，以及 discord_prototype.py 的 GROUPS（抽血分組 key）。

## 背景

目前問診架構中「基本資料、疾病史、個人病史、TOCC、生命徵象、抽血、快篩、培養、影像」是所有新病人共用的；只有 present illness 依主訴不同。現在只有「腹痛」（LQQOPERA，見 intake.SECTIONS 中 location～radiation、associated、history、exam 及對應的 *_no）。

你的任務是建立「主訴模組」的資料與內容，讓之後可以依主訴切換 present illness，且一位病人可以同時選多個主訴。Discord 介面與整合由另一位工程師（Claude）接手，你不要做。

使用情境：內科住院醫師在急診收新病人住院，用 iPhone 在 Discord 上點選問診。目標是快速、結構化、可點選，盡量少打字；輸出是給醫師審閱的初步鑑別草稿，不是確診。

## 一、資料結構（complaints.py）

新增 complaints.py（純資料＋驗證函式，只用標準函式庫），定義 COMPLAINTS（有序 dict），每個主訴一個模組：

- key：模組代碼（小寫英數與底線，例如 dyspnea）
- label：中文主訴名（≤ 12 字）
- category：分類（見下方清單的分類名稱），供下拉選單分組
- hpi：present illness 區段清單，每段 dict：{key, title, options, type}；type 為 "multi"（複選，未選＝未知）、"single"（單選）或 "tristate"（有／無／未知）
- associated：伴隨症狀（tristate）
- history：與此主訴相關的病史或用藥（tristate）。不要重複共用疾病史已有的慢性病／癌症清單（intake.SECTIONS 的 pmh_chronic、pmh_cancer），只放此主訴特有的，例如「近期抗生素使用」「抗凝血劑」「近期手術或長途旅行」
- exam：理學檢查重點（tristate）
- free_text：此主訴需要的自由輸入欄位 [(key, 標籤)]，例如疼痛分數、發作時間
- red_flags：需立即處理的危險徵象（中文文字清單）
- differentials：{"main": [...], "must_not_miss": [...]}，英文全名，不用縮寫
- suggested_labs：建議檢驗，只能用 discord_prototype.GROUPS 既有的 key（例如 blood_cardiac、blood_gas、urine）
- suggested_imaging：建議影像（文字清單）
- model_hint：給鑑別診斷模型的簡短中文提示（重點鑑別、判讀陷阱、需要追問的資訊；≤ 150 字）
- related_complaints：常合併出現、可建議一起勾選的其他模組 key
- review_status："needs_human_review"

另外提供：
- validate()：檢查下方第三節所有限制，回傳錯誤清單
- COMPLAINT_ORDER / CATEGORIES：下拉選單顯示順序與分組

## 二、模組清單

依優先順序分三批完成，每批完成都要跑測試並 commit 一次（commit message 標明批次）。若時間或篇幅不足，先確保第一批品質，第二、三批可以只做完部分，但要在回報中列出未完成項目。

### 第一批（最常見，必須完成）

| key | 主訴 | 分類 | 鑑別至少要涵蓋 |
|---|---|---|---|
| abdominal_pain | 腹痛 | 腸胃肝膽 | 把現有 SECTIONS 腹痛內容原樣搬入（選項與順序不改） |
| dyspnea | 呼吸喘 | 心肺 | heart failure、pneumonia、COPD／asthma exacerbation、pulmonary embolism、pneumothorax、pleural effusion、metabolic acidosis、anemia |
| fever | 發燒 | 感染與全身 | 依器官系統問局部症狀（呼吸、泌尿、腸胃、肝膽、皮膚軟組織、中樞神經、管路／植入物、心內膜炎風險）；pneumonia、urinary tract infection、biliary infection、cellulitis、bacteremia、infective endocarditis，以及非感染性發燒（drug fever、malignancy、autoimmune、thromboembolism） |
| chest_pain | 胸痛 | 心肺 | 沿用 LQQOPERA；acute coronary syndrome、aortic dissection、pulmonary embolism、tension pneumothorax、pericarditis、esophageal rupture |
| altered_consciousness | 意識改變 | 神經 | stroke、seizure／postictal、hypoglycemia、electrolyte disturbance、sepsis、hepatic encephalopathy、uremia、drug／toxin、hypercapnia、intracranial hemorrhage |
| gi_bleeding | 腸胃道出血（吐血／黑便／血便） | 腸胃肝膽 | peptic ulcer bleeding、variceal bleeding、Mallory-Weiss tear、diverticular bleeding、colorectal cancer、ischemic colitis、angiodysplasia |
| syncope | 暈厥 | 心肺 | vasovagal syncope、orthostatic hypotension、arrhythmia、structural heart disease（aortic stenosis 等）、pulmonary embolism、acute blood loss |
| weakness | 全身無力／虛弱 | 感染與全身 | electrolyte disturbance、anemia、infection、hypoglycemia、adrenal insufficiency、hypothyroidism、dehydration、malignancy、medication adverse effect |

### 第二批

| key | 主訴 | 分類 |
|---|---|---|
| dizziness | 頭暈／眩暈（區分 vertigo、presyncope、disequilibrium） | 神經 |
| headache | 頭痛 | 神經 |
| focal_weakness | 單側肢體無力／中風症狀 | 神經 |
| seizure | 抽搐 | 神經 |
| palpitation | 心悸 | 心肺 |
| cough_hemoptysis | 咳嗽／咳血 | 心肺 |
| leg_edema | 下肢水腫 | 心肺 |
| nausea_vomiting | 噁心嘔吐 | 腸胃肝膽 |
| diarrhea | 腹瀉 | 腸胃肝膽 |
| jaundice | 黃疸 | 腸胃肝膽 |
| urinary_symptoms | 排尿症狀／血尿／少尿 | 腎泌尿 |
| back_flank_pain | 背痛／腰痛 | 腎泌尿 |

### 第三批

| key | 主訴 | 分類 |
|---|---|---|
| abdominal_distension | 腹脹／腹水 | 腸胃肝膽 |
| dysphagia | 吞嚥困難 | 腸胃肝膽 |
| weight_loss | 體重減輕／食慾不振 | 感染與全身 |
| anemia_bleeding_tendency | 貧血／出血傾向 | 血液腫瘤 |
| skin_rash | 皮疹 | 感染與全身 |
| joint_pain | 關節痛／關節腫 | 感染與全身 |
| fall_elderly | 跌倒（老年） | 感染與全身 |
| hyperglycemia | 高血糖（含 DKA／HHS 評估） | 異常檢驗 |
| hyponatremia | 低血鈉 | 異常檢驗 |
| hyperkalemia | 高血鉀 | 異常檢驗 |
| acute_kidney_injury | 急性腎損傷／肌酸酐上升 | 異常檢驗 |

「異常檢驗」類模組的 hpi 改問：發現情境、症狀、可能原因（藥物、攝取、腸胃道流失等）、慢性程度；suggested_labs 要包含判讀所需的追加檢驗。

所有模組的鑑別都要包含常見病因與不可遺漏的危急病因；不確定的寫進 COMPLAINTS_REVIEW.md 的「待醫師決定」。

## 三、Discord 限制（必須遵守，寫進 validate() 與測試）

- 每個區段選項 ≤ 20 個；選項文字 ≤ 40 字元；區段標題 ≤ 40 字元
- 每個模組 hpi＋associated＋history＋exam 區段合計 ≤ 12 段
- free_text 每模組 ≤ 5 欄，標籤 ≤ 40 字元
- 所有區段與欄位的 key 只用小寫英數與底線，並以模組前綴避免多主訴同時使用時衝突（例如 dyspnea_onset）。例外：abdominal_pain 為了相容現有資料，保留原 key（location、quality、onset 等），測試中要明確列出這個例外
- tristate 區段的選項不可包含「無」「否認」「其他」以外的否定詞（否定由三態處理）
- 選項不得重複；同一模組內不同區段的同名選項要有理由（例如發燒的「畏寒」只放一處）

## 四、測試（test_complaints.py）

- validate() 回傳空清單
- key 全域唯一（abdominal_pain 例外規則明確）
- suggested_labs 的 key 都存在於 discord_prototype.GROUPS
- abdominal_pain 模組與 intake.SECTIONS 腹痛內容完全一致
- 每個模組都有 main 與 must_not_miss，review_status 為 needs_human_review
- 用 /Users/morgan/.hermes/hermes-agent/venv/bin/python -m pytest -q 跑全部測試，原有測試必須全部通過

## 五、審閱文件（COMPLAINTS_REVIEW.md，繁體中文）

給醫師審閱用：
- 開頭一張總表：模組、分類、區段數、主要鑑別數、批次、完成狀態
- 每個模組一節：表格列出各區段問題與選項、red flags、主要鑑別／不可遺漏診斷、建議檢驗與影像、model_hint
- 最後「待醫師決定」清單，與參考的指引或教科書（名稱、年份；若列網址必須實際存在，不確定就不列網址）
- 明確標示「內容未經臨床驗證，需醫師審閱」

## 六、限制

- 不要修改 overview_prototype.py、discord_prototype.py、clinical_gateway_plugin.py、staged_plugin/、intake.py，也不要改任何 Hermes 設定
- 不要重啟任何 gateway 或服務，不要寄信，不要寫入 Obsidian vault
- 只用虛構資料；不得加入任何病人識別資訊
- 介面文字用台灣繁體中文；鑑別診斷用英文全名，不用縮寫
- 在新分支 codex/complaint-modules 上 commit，不要 push，不要合併到 main
- 完成後在 HANDOFF.md 最上方「最新狀態」加一段說明（日期、做了什麼、分支名稱、各批完成情況、測試結果、尚待醫師審閱的內容）

## 七、完成後回報

分支名稱、各批 commit、測試結果、每個模組的區段數，以及你不確定、需要醫師決定的地方。
