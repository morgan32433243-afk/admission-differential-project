# 主訴模組：醫師審閱稿

**內容未經臨床驗證，需醫師審閱；僅供虛構病例測試，不供臨床決策。**

| 模組 | 分類 | 區段數 | 主要鑑別數 | 批次 | 完成狀態 |
|---|---|---:|---:|---|---|
| 腹痛（abdominal_pain） | 腸胃肝膽 | 11 | 4 | 1 | 草稿，待醫師審閱 |
| 呼吸喘（dyspnea） | 心肺 | 5 | 7 | 1 | 草稿，待醫師審閱 |
| 發燒（fever） | 感染與全身 | 4 | 8 | 1 | 草稿，待醫師審閱 |
| 胸痛（chest_pain） | 心肺 | 11 | 4 | 1 | 草稿，待醫師審閱 |
| 意識改變（altered_consciousness） | 神經 | 5 | 7 | 1 | 草稿，待醫師審閱 |
| 腸胃道出血（gi_bleeding） | 腸胃肝膽 | 5 | 5 | 1 | 草稿，待醫師審閱 |
| 暈厥（syncope） | 心肺 | 5 | 3 | 1 | 草稿，待醫師審閱 |
| 全身無力（weakness） | 感染與全身 | 5 | 7 | 1 | 草稿，待醫師審閱 |

## 腹痛（abdominal_pain）

| 區段 | 類型 | 選項 |
|---|---|---|
| L｜位置（location） | multi | 右上腹、上腹、左上腹、右側腹、臍周、左側腹、右下腹、下腹、左下腹、瀰漫性、其他 |
| Q｜性質（quality） | multi | 絞痛、悶痛、刺痛、灼熱、壓迫感、其他 |
| O｜起始方式（onset） | multi | 突發、逐漸發作、不確定 |
| Q｜時間與病程（course） | multi | 持續、間歇、反覆發作、不確定 |
| P｜誘發因素（precipitating） | multi | 進食後發作、活動後發作、外傷後發作、其他 |
| E｜加重因素（exacerbating） | multi | 進食加劇、活動加劇、咳嗽加劇、按壓加劇、其他 |
| R｜緩解因素（relieving） | multi | 休息緩解、排便緩解、姿勢改變緩解、藥物緩解、其他 |
| 補充｜疼痛放射（radiation） | multi | 背部、右肩、鼠蹊部、無放射、其他 |
| A｜伴隨症狀（associated） | tristate | 發燒、噁心、嘔吐、腹瀉、便秘、血便、黑便、黃疸、排尿症狀、其他 |
| 相關病史（history） | tristate | 腹部手術、膽結石、肝膽疾病、腸胃疾病、其他 |
| 理學檢查（exam） | tristate | 腹部壓痛、反彈痛、腹部僵硬、其他 |

**自由輸入：** 疼痛分數及時間

**危險徵象：** 休克或灌流不足、腹膜刺激徵、突發劇烈疼痛

**主要鑑別：** Gastroenteritis；Biliary colic；Acute pancreatitis；Constipation

**不可遺漏：** Acute mesenteric ischemia；Perforated peptic ulcer；Ruptured abdominal aortic aneurysm；Ectopic pregnancy；Acute appendicitis；Acute cholangitis；Bowel obstruction

**建議檢驗分組：** blood_cbc1、blood_renal、blood_lyte1、blood_liver、blood_bil1、blood_bil2、urine

**建議影像：** 腹部超音波、腹部電腦斷層

**模型提示：** 依位置、時序及生命徵象判讀；育齡者確認懷孕可能，腹膜炎或缺血徵象需立即評估。

## 呼吸喘（dyspnea）

| 區段 | 類型 | 選項 |
|---|---|---|
| 起始與病程（dyspnea_onset） | multi | 突發、逐漸、持續、間歇 |
| 誘發與姿勢（dyspnea_trigger） | multi | 活動、平躺、夜間陣發、休息時 |
| 伴隨症狀（dyspnea_associated） | tristate | 咳嗽、咳痰、發燒、胸痛、咳血、下肢腫脹 |
| 相關病史與用藥（dyspnea_history） | tristate | 近期手術、久臥或長途旅行、懷孕或產後、荷爾蒙使用 |
| 理學檢查（dyspnea_exam） | tristate | 呼吸窘迫、喘鳴、濕囉音、單側呼吸音降低、頸靜脈怒張 |

**自由輸入：** 發作時間與持續多久

**危險徵象：** 無法完整說話、嚴重低氧、意識改變、血流動力不穩

**主要鑑別：** Heart failure；Pneumonia；Chronic obstructive pulmonary disease exacerbation；Asthma exacerbation；Pleural effusion；Metabolic acidosis；Anemia

**不可遺漏：** Pulmonary embolism；Tension pneumothorax；Acute coronary syndrome

**建議檢驗分組：** blood_cbc1、blood_renal、blood_lyte1、blood_gas、blood_cardiac、blood_coag

**建議影像：** 胸部X光、依情況肺血管電腦斷層、心臟超音波

**模型提示：** 評估氧氣需求與呼吸功；血氧正常不排除肺栓塞，酸中毒和貧血亦可表現為呼吸喘。

## 發燒（fever）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發燒時間與型態（fever_course） | multi | 突發、持續、間歇、反覆 |
| 伴隨症狀（fever_associated） | tristate | 咳嗽或呼吸喘、排尿疼痛或頻尿、腹痛或腹瀉、右上腹痛或黃疸、皮膚紅腫、頭痛或頸部僵硬、管路或植入物局部異常、畏寒 |
| 相關病史與用藥（fever_history） | tristate | 近期抗生素、近期住院或手術、血管內導管或植入物、靜脈藥物使用、近期侵入性牙科處置、新增藥物 |
| 理學檢查（fever_exam） | tristate | 意識改變、呼吸窘迫、腹部壓痛、皮膚局部紅腫、心雜音、腦膜刺激徵 |

**自由輸入：** 最高溫及發燒時間

**危險徵象：** 低血壓或休克、意識改變、呼吸窘迫、腦膜刺激徵

**主要鑑別：** Pneumonia；Urinary tract infection；Biliary infection；Cellulitis；Drug fever；Malignancy-associated fever；Autoimmune disease；Thromboembolism

**不可遺漏：** Sepsis；Bacteremia；Infective endocarditis；Acute bacterial meningitis；Acute cholangitis

**建議檢驗分組：** blood_cbc1、blood_inflam、blood_renal、blood_liver、blood_bil1、blood_gas、urine

**建議影像：** 依感染源選擇胸部X光或腹部超音波

**模型提示：** 依局部線索、器材及感染性心內膜炎風險尋找感染源；培養依情況取得，亦須考慮非感染性發燒。

## 胸痛（chest_pain）

| 區段 | 類型 | 選項 |
|---|---|---|
| 位置（chest_pain_location） | multi | 胸骨後、左胸、右胸、瀰漫 |
| 性質（chest_pain_quality） | multi | 壓迫、刺痛、撕裂、灼熱 |
| 時間與病程（chest_pain_course） | multi | 持續、間歇、反覆 |
| 起始方式（chest_pain_onset） | multi | 突發、逐漸 |
| 誘發因素（chest_pain_precipitating） | multi | 活動後發作、進食後發作、咳嗽後發作、外傷後發作 |
| 加重因素（chest_pain_exacerbating） | multi | 呼吸加劇、活動加劇、平躺加劇、按壓加劇 |
| 緩解因素（chest_pain_relieving） | multi | 休息、前傾、藥物 |
| 放射位置（chest_pain_radiation） | multi | 背部、下顎、左臂、右臂 |
| 伴隨症狀（chest_pain_associated） | tristate | 呼吸喘、冒冷汗、噁心、暈厥、咳血 |
| 相關病史與用藥（chest_pain_history） | tristate | 近期手術或長途旅行、近期嘔吐、古柯鹼使用 |
| 理學檢查（chest_pain_exam） | tristate | 血流動力不穩、雙側脈搏差異、單側呼吸音減弱、心包摩擦音 |

**自由輸入：** 疼痛分數與發作時間

**危險徵象：** 血流動力不穩、突發撕裂痛、呼吸窘迫、暈厥

**主要鑑別：** Gastroesophageal reflux disease；Musculoskeletal chest pain；Pericarditis；Pneumonia

**不可遺漏：** Acute coronary syndrome；Aortic dissection；Pulmonary embolism；Tension pneumothorax；Esophageal rupture

**建議檢驗分組：** blood_cbc1、blood_renal、blood_cardiac、blood_coag

**建議影像：** 胸部X光、依情況主動脈或肺血管電腦斷層

**模型提示：** 先評估心電圖及不穩定徵象；症狀不典型或初次檢驗正常不能排除急性冠心症。

## 意識改變（altered_consciousness）

| 區段 | 類型 | 選項 |
|---|---|---|
| 起始與病程（altered_consciousness_onset） | multi | 突發、逐漸、波動、持續 |
| 相對平時狀態（altered_consciousness_baseline） | multi | 新發、較平時惡化、基線未知 |
| 伴隨症狀（altered_consciousness_associated） | tristate | 發燒、頭痛、抽搐、局部無力、呼吸喘、嘔吐 |
| 相關病史與用藥（altered_consciousness_history） | tristate | 近期頭部外傷、鎮靜藥或毒物暴露、近期藥物調整、最後正常時間可確認 |
| 理學檢查（altered_consciousness_exam） | tristate | 局部神經缺損、瞳孔異常、頸部僵硬、撲翼性震顫、呼吸抑制 |

**自由輸入：** 最後正常時間與基線

**危險徵象：** 氣道受威脅、低血糖、局部神經缺損、持續抽搐

**主要鑑別：** Sepsis；Electrolyte disturbance；Hepatic encephalopathy；Uremic encephalopathy；Drug or toxin effect；Hypercapnia；Postictal state

**不可遺漏：** Acute ischemic stroke；Intracranial hemorrhage；Hypoglycemia；Status epilepticus；Bacterial meningitis

**建議檢驗分組：** blood_cbc1、blood_renal、blood_liver、blood_lyte1、blood_lyte2、blood_gas、blood_other、urine

**建議影像：** 頭部電腦斷層、依情況腦部磁振造影

**模型提示：** 立即確認血糖、氣道與最後正常時間；基線未知不等於正常，考慮多重病因。

## 腸胃道出血（gi_bleeding）

| 區段 | 類型 | 選項 |
|---|---|---|
| 出血型態（gi_bleeding_appearance） | multi | 吐血、咖啡色嘔吐物、黑便、鮮血便、暗紅血便 |
| 時間與次數（gi_bleeding_course） | multi | 首次、反覆、持續 |
| 伴隨症狀（gi_bleeding_associated） | tristate | 腹痛、暈厥、頭暈、嘔吐後出血、體重減輕 |
| 相關病史與用藥（gi_bleeding_history） | tristate | 抗凝血劑、抗血小板藥、非類固醇消炎藥、先前腸胃道出血 |
| 理學檢查（gi_bleeding_exam） | tristate | 意識改變、皮膚濕冷、腹部壓痛、腹膜刺激徵 |

**自由輸入：** 出血量、次數與時間

**危險徵象：** 大量持續出血、低血壓或休克、意識改變、呼吸道受威脅

**主要鑑別：** Peptic ulcer bleeding；Mallory-Weiss tear；Diverticular bleeding；Colorectal cancer；Angiodysplasia

**不可遺漏：** Variceal bleeding；Ischemic colitis；Massive upper gastrointestinal hemorrhage

**建議檢驗分組：** blood_cbc1、blood_renal、blood_liver、blood_coag

**建議影像：** 依情況電腦斷層血管攝影

**模型提示：** 先評估灌流與氣道，確認出血量及用藥；黑便或血便不能單獨確定出血部位。

## 暈厥（syncope）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作情境（syncope_setting） | multi | 站立、起身、運動、排尿或排便、疼痛或情緒刺激 |
| 恢復情況（syncope_recovery） | multi | 迅速恢復、恢復緩慢、未知 |
| 伴隨症狀（syncope_associated） | tristate | 胸痛、心悸、呼吸喘、黑便或出血、前驅噁心或冒汗 |
| 相關病史與用藥（syncope_history） | tristate | 近期藥物調整、家族猝死、近期大量失血 |
| 理學檢查（syncope_exam） | tristate | 血流動力不穩、心雜音、局部神經缺損、外傷跡象 |

**自由輸入：** 發作時間及目擊經過

**危險徵象：** 運動中暈厥、持續低血壓、胸痛、心悸後昏厥

**主要鑑別：** Vasovagal syncope；Orthostatic hypotension；Medication-related hypotension

**不可遺漏：** Cardiac arrhythmia；Aortic stenosis；Pulmonary embolism；Acute blood loss；Acute coronary syndrome

**建議檢驗分組：** blood_cbc1、blood_renal、blood_lyte1、blood_liver、blood_cardiac

**建議影像：** 依情況心臟超音波

**模型提示：** 確認是否短暫意識喪失及目擊經過；評估心電圖、姿勢與高風險心因性線索。

## 全身無力（weakness）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（weakness_course） | multi | 突發、逐漸、持續、波動 |
| 功能影響（weakness_function） | multi | 活動耐受下降、站立困難、行走困難、日常活動受影響 |
| 伴隨症狀（weakness_associated） | tristate | 發燒、食慾下降、體重減輕、嘔吐或腹瀉、呼吸喘 |
| 相關病史與用藥（weakness_history） | tristate | 近期藥物調整、攝取不足、近期大量流失 |
| 理學檢查（weakness_exam） | tristate | 脫水徵象、局部神經缺損、肌力下降、意識改變 |

**自由輸入：** 持續時間與平時功能

**危險徵象：** 低血壓、低血糖、呼吸肌無力、突發局部神經缺損

**主要鑑別：** Electrolyte disturbance；Anemia；Infection；Dehydration；Hypothyroidism；Malignancy；Medication adverse effect

**不可遺漏：** Hypoglycemia；Adrenal insufficiency；Sepsis；Acute ischemic stroke

**建議檢驗分組：** blood_cbc1、blood_renal、blood_liver、blood_lyte1、blood_lyte2、blood_other、urine

**建議影像：** 依臨床線索選擇影像

**模型提示：** 釐清疲倦、全身肌力下降或局部無力，注意血糖、脫水、藥物與電解質；避免未詢問視為陰性。

## 待醫師決定

- 所有選項、危險徵象、鑑別及檢查的適用性、優先順序與缺漏；各項檢查並非所有病人均須執行。
- 腹痛原始資料含 14 個區段，超過 12 段上限；新版以 11 區段加三態承接，舊有三個陰性區及完整順序保留於 legacy_sections。需確認「其他」、舊陰性資料的映射和未選＝未知。
- 發燒的培養、胸痛心電圖、腸胃出血輸血相容檢驗及驗孕等不在現有抽血群組中，應由介面工程師確認如何另行呈現；影像與抽血皆須依個案選擇。
- 模型提示與建議共同主訴是否符合手機收案流程；病人多個主訴並存時重複項目如何合併。

## 參考資料

- 2021 AHA/ACC Guideline for the Evaluation and Diagnosis of Chest Pain（2021）：https://www.jacc.org/doi/10.1016/j.jacc.2021.07.053
- ACG Clinical Guideline: Upper Gastrointestinal and Ulcer Bleeding（2021）：https://pubmed.ncbi.nlm.nih.gov/33929377/
- Merck Manual Professional Edition, Evaluation of the Patient With Pulmonary Issues（2025 審閱，2026 更新）：https://www.merckmanuals.com/professional/pulmonary-disorders/approach-to-the-pulmonary-patient/evaluation-of-the-patient-with-pulmonary-issues

以上資料用於整體方向參考，並非逐項驗證；其他模組尚需補充並核對來源。
