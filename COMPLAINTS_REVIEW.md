# 主訴模組：醫師審閱稿

**內容未經臨床驗證，需醫師審閱；僅供虛構病例測試，不供臨床決策。**

2026-12-23：程式已為 31 個主訴增加審閱補充提示與自由文字欄位，另更新部分危險徵象；下列原始表格保留為先前草稿，最新補充以 `complaints.py` 的 `REVIEW_PROMPTS` 和模組內容為準。所有內容仍待醫師審閱。參考：[高血糖危象共識](https://diabetesjournals.org/care/article/47/8/1257/156858/Hyperglycemic-Crises-in-Adults-With-Diabetes-A)、[AASLD 腹水穿刺](https://www.aasld.org/liver-fellow-network/core-series/why-series/why-timing-matters-paracentesis-admission-cirrhosis)、[KDIGO 急性高血鉀](https://kdigo.org/wp-content/uploads/2018/04/KDIGO-Acute-Hyperkalemia-conf-report-FINAL.pdf)、[ACEP 急性中風政策](https://www.acep.org/siteassets/new-pdfs/clinical-policies/acuteischemicstrokecp.pdf)。這些來源僅支持部分重點，非全部模組已逐條驗證。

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
| 頭暈眩暈（dizziness） | 神經 | 5 | 3 | 2 | 草稿，待醫師審閱 |
| 頭痛（headache） | 神經 | 5 | 3 | 2 | 草稿，待醫師審閱 |
| 單側肢體無力（focal_weakness） | 神經 | 5 | 3 | 2 | 草稿，待醫師審閱 |
| 抽搐（seizure） | 神經 | 5 | 3 | 2 | 草稿，待醫師審閱 |
| 心悸（palpitation） | 心肺 | 5 | 4 | 2 | 草稿，待醫師審閱 |
| 咳嗽咳血（cough_hemoptysis） | 心肺 | 5 | 4 | 2 | 草稿，待醫師審閱 |
| 下肢水腫（leg_edema） | 心肺 | 5 | 4 | 2 | 草稿，待醫師審閱 |
| 噁心嘔吐（nausea_vomiting） | 腸胃肝膽 | 5 | 3 | 2 | 草稿，待醫師審閱 |
| 腹瀉（diarrhea） | 腸胃肝膽 | 5 | 3 | 2 | 草稿，待醫師審閱 |
| 黃疸（jaundice） | 腸胃肝膽 | 5 | 4 | 2 | 草稿，待醫師審閱 |
| 排尿症狀（urinary_symptoms） | 腎泌尿 | 5 | 3 | 2 | 草稿，待醫師審閱 |
| 背腰痛（back_flank_pain） | 腎泌尿 | 5 | 3 | 2 | 草稿，待醫師審閱 |
| 腹脹腹水（abdominal_distension） | 腸胃肝膽 | 5 | 3 | 3 | 草稿，待醫師審閱 |
| 吞嚥困難（dysphagia） | 腸胃肝膽 | 5 | 3 | 3 | 草稿，待醫師審閱 |
| 體重減輕（weight_loss） | 感染與全身 | 5 | 5 | 3 | 草稿，待醫師審閱 |
| 貧血出血傾向（anemia_bleeding_tendency） | 血液腫瘤 | 5 | 3 | 3 | 草稿，待醫師審閱 |
| 皮疹（skin_rash） | 感染與全身 | 5 | 4 | 3 | 草稿，待醫師審閱 |
| 關節痛腫（joint_pain） | 感染與全身 | 5 | 3 | 3 | 草稿，待醫師審閱 |
| 老年跌倒（fall_elderly） | 感染與全身 | 5 | 4 | 3 | 草稿，待醫師審閱 |
| 高血糖（hyperglycemia） | 異常檢驗 | 5 | 3 | 3 | 草稿，待醫師審閱 |
| 低血鈉（hyponatremia） | 異常檢驗 | 5 | 3 | 3 | 草稿，待醫師審閱 |
| 高血鉀（hyperkalemia） | 異常檢驗 | 5 | 3 | 3 | 草稿，待醫師審閱 |
| 急性腎損傷（acute_kidney_injury） | 異常檢驗 | 5 | 4 | 3 | 草稿，待醫師審閱 |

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

## 頭暈眩暈（dizziness）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（dizziness_course） | multi | 旋轉感、快要昏倒、走路不穩、頭重腳輕 |
| 表現與情境（dizziness_pattern） | multi | 姿勢改變、翻身誘發、持續發作、反覆發作 |
| 伴隨症狀（dizziness_associated） | tristate | 耳鳴、聽力下降、嘔吐、複視、胸痛 |
| 相關病史與用藥（dizziness_history） | tristate | 近期新藥、近期頭部外傷 |
| 理學檢查（dizziness_exam） | tristate | 眼震、步態不穩、局部神經缺損 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 突發局部神經缺損、無法站立、持續意識改變

**主要鑑別：** Benign paroxysmal positional vertigo；Vestibular neuritis；Orthostatic hypotension

**不可遺漏：** Posterior circulation stroke；Cardiac arrhythmia；Intracranial hemorrhage

**建議檢驗分組：** blood_cbc1、blood_renal、blood_lyte1、blood_liver

**建議影像：** 依情況腦部磁振造影

**模型提示：** 先區分旋轉感、近暈厥與平衡障礙；持續症狀合併神經異常時留意中樞病因。

## 頭痛（headache）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（headache_course） | multi | 突發、漸進、反覆、持續 |
| 表現與情境（headache_pattern） | multi | 單側、雙側、枕部、全頭 |
| 伴隨症狀（headache_associated） | tristate | 發燒、頸部僵硬、視力改變、嘔吐 |
| 相關病史與用藥（headache_history） | tristate | 抗凝血劑、近期頭部外傷、懷孕或產後 |
| 理學檢查（headache_exam） | tristate | 意識改變、腦膜刺激徵、局部神經缺損 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 雷擊樣頭痛、發燒合併頸部僵硬、新發神經缺損

**主要鑑別：** Migraine；Tension-type headache；Sinusitis

**不可遺漏：** Subarachnoid hemorrhage；Bacterial meningitis；Cerebral venous thrombosis；Intracranial mass lesion

**建議檢驗分組：** blood_cbc1、blood_inflam、blood_coag

**建議影像：** 依情況頭部電腦斷層或腦部磁振造影

**模型提示：** 釐清達到最劇烈的時間；腦膜刺激徵未出現不排除中樞神經感染。

## 單側肢體無力（focal_weakness）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（focal_weakness_course） | multi | 突然發作、逐漸惡化、短暫後改善、持續 |
| 表現與情境（focal_weakness_pattern） | multi | 左側、右側、上肢、下肢、臉部 |
| 伴隨症狀（focal_weakness_associated） | tristate | 口齒不清、視野改變、感覺異常、頭痛 |
| 相關病史與用藥（focal_weakness_history） | tristate | 抗凝血劑、近期外傷、近期手術 |
| 理學檢查（focal_weakness_exam） | tristate | 顏面不對稱、單側肌力下降、失語、注視偏斜 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 突發局部神經缺損、氣道受威脅、意識惡化

**主要鑑別：** Peripheral nerve injury；Migraine with aura；Postictal paralysis

**不可遺漏：** Acute ischemic stroke；Intracranial hemorrhage；Hypoglycemia；Spinal cord compression

**建議檢驗分組：** blood_cbc1、blood_liver、blood_lyte1、blood_coag

**建議影像：** 緊急頭部電腦斷層、依情況腦血管攝影

**模型提示：** 記錄最後正常時間及血糖；症狀改善仍需考慮短暫性腦缺血。

## 抽搐（seizure）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（seizure_course） | multi | 首次發作、反覆發作、持續發作 |
| 表現與情境（seizure_pattern） | multi | 全身性動作、局部動作、發作後嗜睡 |
| 伴隨症狀（seizure_associated） | tristate | 發燒、頭部外傷、頭痛、舌咬傷 |
| 相關病史與用藥（seizure_history） | tristate | 抗癲癇藥漏服、近期戒酒、新增藥物 |
| 理學檢查（seizure_exam） | tristate | 意識改變、局部神經缺損、腦膜刺激徵 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 持續抽搐、呼吸受損、反覆發作未恢復意識

**主要鑑別：** Epileptic seizure；Medication withdrawal；Psychogenic nonepileptic seizure

**不可遺漏：** Status epilepticus；Hypoglycemia；Intracranial hemorrhage；Bacterial meningitis

**建議檢驗分組：** blood_cbc1、blood_liver、blood_renal、blood_lyte1、blood_lyte2、blood_gas

**建議影像：** 依情況頭部電腦斷層

**模型提示：** 確認目擊過程、持續時間、恢復狀態及血糖；首次發作應找誘因。

## 心悸（palpitation）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（palpitation_course） | multi | 突發起止、漸進、持續、反覆 |
| 表現與情境（palpitation_pattern） | multi | 規則心跳感、不規則心跳感、運動相關 |
| 伴隨症狀（palpitation_associated） | tristate | 胸痛、呼吸喘、暈厥、發燒 |
| 相關病史與用藥（palpitation_history） | tristate | 刺激性物質使用、近期藥物調整、家族猝死 |
| 理學檢查（palpitation_exam） | tristate | 心律不規則、低灌流徵象、心雜音 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 暈厥、持續胸痛、低血壓

**主要鑑別：** Sinus tachycardia；Atrial fibrillation；Supraventricular tachycardia；Hyperthyroidism

**不可遺漏：** Ventricular tachycardia；Acute coronary syndrome；Pulmonary embolism

**建議檢驗分組：** blood_cbc1、blood_lyte1、blood_lyte2、blood_cardiac、blood_other

**建議影像：** 依情況心臟超音波

**模型提示：** 紀錄發作期間心電圖及血流動力狀態；間歇發作時正常心電圖不能排除心律不整。

## 咳嗽咳血（cough_hemoptysis）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（cough_hemoptysis_course） | multi | 急性、持續、反覆、痰中帶血 |
| 表現與情境（cough_hemoptysis_pattern） | multi | 乾咳、濃痰、鮮血、血塊 |
| 伴隨症狀（cough_hemoptysis_associated） | tristate | 發燒、呼吸喘、胸痛、體重減輕 |
| 相關病史與用藥（cough_hemoptysis_history） | tristate | 抗凝血劑、結核接觸、近期住院 |
| 理學檢查（cough_hemoptysis_exam） | tristate | 呼吸窘迫、局部呼吸音異常、低灌流徵象 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 大量咳血、呼吸道受威脅、低氧或休克

**主要鑑別：** Acute bronchitis；Pneumonia；Bronchiectasis；Lung cancer

**不可遺漏：** Massive pulmonary hemorrhage；Pulmonary embolism；Tuberculosis

**建議檢驗分組：** blood_cbc1、blood_inflam、blood_coag、blood_gas

**建議影像：** 胸部X光、依情況胸部電腦斷層

**模型提示：** 區分咳血、吐血與鼻咽出血；確認量及氣道風險，依風險評估傳染性。

## 下肢水腫（leg_edema）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（leg_edema_course） | multi | 單側、雙側、突然發生、逐漸出現 |
| 表現與情境（leg_edema_pattern） | multi | 凹陷性、疼痛性、反覆發作 |
| 伴隨症狀（leg_edema_associated） | tristate | 呼吸喘、平躺喘、發燒、局部疼痛 |
| 相關病史與用藥（leg_edema_history） | tristate | 近期手術或長途旅行、新增藥物、荷爾蒙使用 |
| 理學檢查（leg_edema_exam） | tristate | 單側腫脹、局部紅熱、頸靜脈怒張、肺部濕囉音 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 呼吸窘迫、低血壓、單側急性腫痛

**主要鑑別：** Heart failure；Chronic venous insufficiency；Medication-associated edema；Hypoalbuminemia

**不可遺漏：** Deep venous thrombosis；Pulmonary embolism；Necrotizing soft tissue infection

**建議檢驗分組：** blood_cbc1、blood_renal、blood_liver、blood_lyte1、urine

**建議影像：** 依情況下肢靜脈超音波、心臟超音波

**模型提示：** 單側與雙側及時間軸有助辨別局部與全身原因，注意血栓及感染。

## 噁心嘔吐（nausea_vomiting）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（nausea_vomiting_course） | multi | 急性、反覆、持續 |
| 表現與情境（nausea_vomiting_pattern） | multi | 食物、膽汁樣、咖啡色、鮮血 |
| 伴隨症狀（nausea_vomiting_associated） | tristate | 腹痛、腹脹、腹瀉、頭痛 |
| 相關病史與用藥（nausea_vomiting_history） | tristate | 近期腹部手術、新增藥物、懷孕可能 |
| 理學檢查（nausea_vomiting_exam） | tristate | 脫水徵象、腹部壓痛、腹膜刺激徵 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 吐血、休克、腹膜刺激徵、意識改變

**主要鑑別：** Gastroenteritis；Medication adverse effect；Gastroparesis

**不可遺漏：** Bowel obstruction；Diabetic ketoacidosis；Intracranial hemorrhage；Ectopic pregnancy

**建議檢驗分組：** blood_cbc1、blood_renal、blood_liver、blood_lyte1、blood_bil2、blood_gas

**建議影像：** 依情況腹部電腦斷層

**模型提示：** 記錄量與性質、最後排便排氣及懷孕可能；無腹痛不能完全排除危急病因。

## 腹瀉（diarrhea）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（diarrhea_course） | multi | 急性、持續、反覆、夜間發作 |
| 表現與情境（diarrhea_pattern） | multi | 水樣、血便、黏液便 |
| 伴隨症狀（diarrhea_associated） | tristate | 發燒、腹痛、嘔吐、體重減輕 |
| 相關病史與用藥（diarrhea_history） | tristate | 近期抗生素、近期住院、近期旅行 |
| 理學檢查（diarrhea_exam） | tristate | 脫水徵象、腹部壓痛、腹膜刺激徵 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 休克、嚴重脫水、血便合併劇痛

**主要鑑別：** Acute infectious diarrhea；Medication-associated diarrhea；Inflammatory bowel disease

**不可遺漏：** Clostridioides difficile infection；Ischemic colitis；Toxic megacolon

**建議檢驗分組：** blood_cbc1、blood_renal、blood_lyte1、blood_gas

**建議影像：** 依情況腹部電腦斷層

**模型提示：** 確認次數、水分流失、血便及抗生素暴露；糞便檢驗依情況選擇。

## 黃疸（jaundice）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（jaundice_course） | multi | 急性、漸進、反覆 |
| 表現與情境（jaundice_pattern） | multi | 尿色變深、糞便顏色變淡、皮膚搔癢 |
| 伴隨症狀（jaundice_associated） | tristate | 發燒、右上腹痛、體重減輕 |
| 相關病史與用藥（jaundice_history） | tristate | 新增藥物、近期手術、近期輸血 |
| 理學檢查（jaundice_exam） | tristate | 鞏膜黃染、右上腹壓痛、意識改變 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 發燒合併腹痛與黃疸、低血壓、意識改變

**主要鑑別：** Choledocholithiasis；Viral hepatitis；Drug-induced liver injury；Pancreatic cancer

**不可遺漏：** Acute cholangitis；Acute liver failure；Hemolysis

**建議檢驗分組：** blood_cbc1、blood_liver、blood_bil1、blood_coag、blood_renal

**建議影像：** 肝膽超音波、依情況腹部電腦斷層

**模型提示：** 依膽紅素型態及肝膽酵素區分肝細胞與膽汁鬱積表現，注意急性膽管炎。

## 排尿症狀（urinary_symptoms）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（urinary_symptoms_course） | multi | 頻尿、解尿疼痛、血尿、尿量減少、排尿困難 |
| 表現與情境（urinary_symptoms_pattern） | multi | 急性、反覆、逐漸惡化 |
| 伴隨症狀（urinary_symptoms_associated） | tristate | 發燒、側腹痛、下腹痛、嘔吐 |
| 相關病史與用藥（urinary_symptoms_history） | tristate | 近期導尿、近期泌尿道處置、腎毒性藥物 |
| 理學檢查（urinary_symptoms_exam） | tristate | 肋脊角敲痛、下腹膨隆、低灌流徵象 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 無尿、敗血症徵象、血塊阻塞或尿滯留

**主要鑑別：** Urinary tract infection；Urinary tract stone；Benign prostatic obstruction

**不可遺漏：** Obstructive uropathy；Pyelonephritis with obstruction；Bladder cancer

**建議檢驗分組：** urine、blood_cbc1、blood_renal、blood_lyte1

**建議影像：** 腎臟及膀胱超音波、依情況電腦斷層

**模型提示：** 區分尿量減少、滯留與血尿；感染合併阻塞可能需要立即處理。

## 背腰痛（back_flank_pain）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（back_flank_pain_course） | multi | 突發、漸進、持續、間歇 |
| 表現與情境（back_flank_pain_pattern） | multi | 背部、單側腰部、放射至鼠蹊 |
| 伴隨症狀（back_flank_pain_associated） | tristate | 發燒、血尿、排尿困難、肢體無力 |
| 相關病史與用藥（back_flank_pain_history） | tristate | 近期外傷、靜脈藥物使用、近期脊椎處置 |
| 理學檢查（back_flank_pain_exam） | tristate | 肋脊角敲痛、脊椎中線壓痛、局部神經缺損 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 尿滯留合併神經缺損、休克、發燒合併神經缺損

**主要鑑別：** Musculoskeletal back pain；Urinary tract stone；Pyelonephritis

**不可遺漏：** Abdominal aortic aneurysm；Spinal epidural abscess；Cauda equina syndrome；Obstructed infected urinary tract

**建議檢驗分組：** urine、blood_cbc1、blood_inflam、blood_renal

**建議影像：** 依情況腎臟超音波或脊椎磁振造影

**模型提示：** 區分腎絞痛及脊椎危險徵象，詢問會陰感覺與膀胱功能。

## 腹脹腹水（abdominal_distension）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（abdominal_distension_course） | multi | 急性、漸進、反覆 |
| 表現與情境（abdominal_distension_pattern） | multi | 腹圍增加、早飽、排氣減少 |
| 伴隨症狀（abdominal_distension_associated） | tristate | 腹痛、發燒、嘔吐、呼吸喘 |
| 相關病史與用藥（abdominal_distension_history） | tristate | 近期腹部手術、近期腹水引流 |
| 理學檢查（abdominal_distension_exam） | tristate | 腹部膨隆、腹膜刺激徵、移動性濁音 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 休克、腹膜刺激徵、呼吸窘迫

**主要鑑別：** Ascites；Constipation；Bowel obstruction

**不可遺漏：** Spontaneous bacterial peritonitis；Perforated viscus；Mesenteric ischemia

**建議檢驗分組：** blood_cbc1、blood_renal、blood_liver、blood_lyte1、blood_coag

**建議影像：** 腹部超音波、依情況腹部電腦斷層

**模型提示：** 區分腹水、腸道脹氣及阻塞；有腹水且感染疑慮時確認腹水檢查。

## 吞嚥困難（dysphagia）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（dysphagia_course） | multi | 急性、漸進、間歇 |
| 表現與情境（dysphagia_pattern） | multi | 固體食物困難、液體困難、吞嚥起始困難、食物卡住 |
| 伴隨症狀（dysphagia_associated） | tristate | 嗆咳、體重減輕、吞嚥疼痛 |
| 相關病史與用藥（dysphagia_history） | tristate | 近期食道處置、頭頸部放射治療 |
| 理學檢查（dysphagia_exam） | tristate | 口水無法吞嚥、構音障礙、局部神經缺損 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 無法吞口水、呼吸窘迫、突發神經缺損

**主要鑑別：** Esophageal stricture；Esophageal motility disorder；Gastroesophageal reflux disease

**不可遺漏：** Esophageal cancer；Acute ischemic stroke；Esophageal food impaction

**建議檢驗分組：** blood_cbc1、blood_renal、blood_lyte1

**建議影像：** 依情況胸部電腦斷層或吞嚥攝影

**模型提示：** 先區分口咽與食道性吞嚥困難，確認氣道與吸入風險。

## 體重減輕（weight_loss）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（weight_loss_course） | multi | 急性、漸進、持續 |
| 表現與情境（weight_loss_pattern） | multi | 食慾減少、攝取受限、體重下降 |
| 伴隨症狀（weight_loss_associated） | tristate | 發燒、夜間盜汗、腹瀉、吞嚥困難 |
| 相關病史與用藥（weight_loss_history） | tristate | 新增藥物、近期手術、生活環境改變 |
| 理學檢查（weight_loss_exam） | tristate | 肌肉流失、淋巴結腫大、脫水徵象 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 嚴重脫水、意識改變、無法進食飲水

**主要鑑別：** Malignancy；Hyperthyroidism；Depression；Medication adverse effect；Malnutrition

**不可遺漏：** Tuberculosis；Occult malignancy；Adrenal insufficiency

**建議檢驗分組：** blood_cbc1、blood_renal、blood_liver、blood_lyte1、blood_other

**建議影像：** 依臨床線索選擇胸部X光或腹部影像

**模型提示：** 確認客觀體重變化、時間與基線，兼顧惡性腫瘤、感染、內分泌及社會因素。

## 貧血出血傾向（anemia_bleeding_tendency）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（anemia_bleeding_tendency_course） | multi | 新發、已知長期、逐漸惡化 |
| 表現與情境（anemia_bleeding_tendency_pattern） | multi | 瘀青、牙齦出血、月經量增加、糞便顏色變黑 |
| 伴隨症狀（anemia_bleeding_tendency_associated） | tristate | 疲倦、呼吸喘、頭暈、體重減輕 |
| 相關病史與用藥（anemia_bleeding_tendency_history） | tristate | 抗凝血劑、抗血小板藥、近期輸血 |
| 理學檢查（anemia_bleeding_tendency_exam） | tristate | 蒼白、瘀點、活動性出血、淋巴結腫大 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 活動性大量出血、休克、胸痛或呼吸窘迫

**主要鑑別：** Iron deficiency anemia；Anemia of chronic inflammation；Vitamin deficiency anemia

**不可遺漏：** Acute blood loss；Hemolytic anemia；Acute leukemia；Thrombotic thrombocytopenic purpura

**建議檢驗分組：** blood_cbc1、blood_cbc2、blood_cbc3、blood_cbc4、blood_renal、blood_liver、blood_coag、blood_other

**建議影像：** 依出血部位及病因選擇影像

**模型提示：** 比較基線與變化速度，區分出血、溶血及生成不足；缺乏的鐵與溶血檢驗需另行處理。

## 皮疹（skin_rash）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（skin_rash_course） | multi | 突發、漸進、反覆 |
| 表現與情境（skin_rash_pattern） | multi | 局部、廣泛、紫斑、水泡、黏膜受累 |
| 伴隨症狀（skin_rash_associated） | tristate | 發燒、疼痛、搔癢、呼吸困難 |
| 相關病史與用藥（skin_rash_history） | tristate | 新增藥物、近期抗生素、近期接觸史 |
| 理學檢查（skin_rash_exam） | tristate | 皮膚剝落、局部紅熱 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 黏膜受累合併皮膚剝落、紫斑合併休克、呼吸困難

**主要鑑別：** Drug eruption；Urticaria；Cellulitis；Contact dermatitis

**不可遺漏：** Stevens-Johnson syndrome；Necrotizing soft tissue infection；Meningococcemia；Anaphylaxis

**建議檢驗分組：** blood_cbc1、blood_renal、blood_liver、blood_inflam

**建議影像：** 依深部感染疑慮選擇影像

**模型提示：** 核對新藥與起疹時間，評估黏膜、全身毒性及皮膚疼痛程度。

## 關節痛腫（joint_pain）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（joint_pain_course） | multi | 急性、漸進、反覆 |
| 表現與情境（joint_pain_pattern） | multi | 單一關節、多個關節、對稱分布 |
| 伴隨症狀（joint_pain_associated） | tristate | 發燒、皮疹、外傷、活動受限 |
| 相關病史與用藥（joint_pain_history） | tristate | 近期關節注射、人工關節、近期感染 |
| 理學檢查（joint_pain_exam） | tristate | 關節紅熱腫、局部傷口 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 發燒合併急性單關節腫痛、敗血症徵象

**主要鑑別：** Crystal-induced arthritis；Osteoarthritis；Rheumatoid arthritis

**不可遺漏：** Septic arthritis；Gonococcal arthritis；Necrotizing soft tissue infection

**建議檢驗分組：** blood_cbc1、blood_inflam、blood_renal

**建議影像：** 依情況關節X光或超音波

**模型提示：** 先區分單關節與多關節；疑感染性關節炎時需考慮關節液檢驗，不能單靠血液檢查排除。

## 老年跌倒（fall_elderly）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發作與病程（fall_elderly_course） | multi | 目擊跌倒、無人目擊、反覆跌倒 |
| 表現與情境（fall_elderly_pattern） | multi | 絆倒、起身後跌倒、短暫意識喪失 |
| 伴隨症狀（fall_elderly_associated） | tristate | 頭痛、胸痛、發燒、局部疼痛 |
| 相關病史與用藥（fall_elderly_history） | tristate | 抗凝血劑、近期藥物調整、行走輔具使用 |
| 理學檢查（fall_elderly_exam） | tristate | 頭部外傷、局部神經缺損、肢體變形 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 頭部外傷合併意識改變、休克、疑骨折

**主要鑑別：** Mechanical fall；Orthostatic hypotension；Medication adverse effect；Infection

**不可遺漏：** Intracranial hemorrhage；Hip fracture；Cardiac arrhythmia；Acute ischemic stroke

**建議檢驗分組：** blood_cbc1、blood_renal、blood_lyte1、blood_liver

**建議影像：** 依傷勢選擇頭部電腦斷層或骨骼X光

**模型提示：** 釐清跌倒前症狀與基線功能；未目擊跌倒不能預設為單純絆倒。

## 高血糖（hyperglycemia）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發現情境與病程（hyperglycemia_course） | multi | 偶然發現、症狀就醫、已知長期、近期惡化 |
| 症狀與可能原因（hyperglycemia_pattern） | multi | 口渴、多尿、攝取減少、急性失水 |
| 伴隨症狀（hyperglycemia_associated） | tristate | 腹痛、嘔吐、意識改變、呼吸喘 |
| 相關病史與用藥（hyperglycemia_history） | tristate | 胰島素漏用、類固醇使用、近期感染 |
| 理學檢查（hyperglycemia_exam） | tristate | 脫水徵象、深快呼吸 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 意識改變、休克、深快呼吸

**主要鑑別：** Poorly controlled diabetes mellitus；Stress hyperglycemia；Medication-induced hyperglycemia

**不可遺漏：** Diabetic ketoacidosis；Hyperosmolar hyperglycemic state；Sepsis

**建議檢驗分組：** blood_renal、blood_liver、blood_lyte1、blood_lyte2、blood_gas、blood_other

**建議影像：** 依感染源選擇影像

**模型提示：** 釐清基線、胰島素及感染誘因；評估酮體、酸鹼與滲透壓，缺少的檢驗需另補。

## 低血鈉（hyponatremia）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發現情境與病程（hyponatremia_course） | multi | 偶然發現、症狀就醫、已知長期、近期下降 |
| 症狀與可能原因（hyponatremia_pattern） | multi | 嘔吐、腹瀉、攝取不足、大量飲水 |
| 伴隨症狀（hyponatremia_associated） | tristate | 頭痛、噁心、意識改變、抽搐 |
| 相關病史與用藥（hyponatremia_history） | tristate | 利尿劑、新增藥物、近期輸液 |
| 理學檢查（hyponatremia_exam） | tristate | 脫水徵象、周邊水腫 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 抽搐、昏迷、嚴重意識改變

**主要鑑別：** Hypovolemic hyponatremia；Syndrome of inappropriate antidiuretic hormone secretion；Medication-associated hyponatremia

**不可遺漏：** Severe symptomatic hyponatremia；Adrenal insufficiency；Hyperglycemia-associated translocational hyponatremia

**建議檢驗分組：** blood_renal、blood_liver、blood_lyte1、blood_other、urine

**建議影像：** 依臨床線索選擇影像

**模型提示：** 比較既有鈉值與下降時間，確認血糖及滲透壓；尿鈉與血尿滲透壓未在現有群組。

## 高血鉀（hyperkalemia）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發現情境與病程（hyperkalemia_course） | multi | 偶然發現、症狀就醫、已知長期、近期上升 |
| 症狀與可能原因（hyperkalemia_pattern） | multi | 攝取增加、排尿減少、組織損傷 |
| 伴隨症狀（hyperkalemia_associated） | tristate | 肌肉無力、心悸、胸痛 |
| 相關病史與用藥（hyperkalemia_history） | tristate | 近期腎毒性藥物、保鉀利尿劑、補鉀藥物 |
| 理學檢查（hyperkalemia_exam） | tristate | 心律不規則、肌力下降、低灌流徵象 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 心電圖異常、嚴重肌肉無力、血流動力不穩

**主要鑑別：** Impaired renal potassium excretion；Medication-associated hyperkalemia；Pseudohyperkalemia

**不可遺漏：** Life-threatening hyperkalemia；Cardiac arrhythmia；Rhabdomyolysis

**建議檢驗分組：** blood_renal、blood_lyte1、blood_lyte2、blood_gas、blood_cardiac

**建議影像：** 依臨床線索選擇影像

**模型提示：** 確認心電圖與檢體溶血，依腎功能、藥物及酸鹼狀態判讀，不應因懷疑偽高鉀延誤評估。

## 急性腎損傷（acute_kidney_injury）

| 區段 | 類型 | 選項 |
|---|---|---|
| 發現情境與病程（acute_kidney_injury_course） | multi | 偶然發現、症狀就醫、已知長期、近期上升 |
| 症狀與可能原因（acute_kidney_injury_pattern） | multi | 尿量減少、攝取不足、嘔吐腹瀉、排尿困難 |
| 伴隨症狀（acute_kidney_injury_associated） | tristate | 發燒、血尿、呼吸喘、下肢水腫 |
| 相關病史與用藥（acute_kidney_injury_history） | tristate | 近期顯影劑、腎毒性藥物、近期手術 |
| 理學檢查（acute_kidney_injury_exam） | tristate | 脫水徵象、膀胱膨隆、周邊水腫 |

**自由輸入：** 時間、程度及補充

**危險徵象：** 無尿、高血鉀徵象、肺水腫、尿毒性意識改變

**主要鑑別：** Prerenal azotemia；Acute tubular injury；Urinary tract obstruction；Drug-induced kidney injury

**不可遺漏：** Obstructive uropathy with infection；Severe hyperkalemia；Rapidly progressive glomerulonephritis

**建議檢驗分組：** blood_renal、blood_lyte1、blood_lyte2、blood_gas、urine

**建議影像：** 腎臟及膀胱超音波

**模型提示：** 比較基線肌酸酐與尿量、釐清時間及用藥；阻塞、尿沉渣與額外尿液檢驗需依情況評估。

## 待醫師決定

- 所有選項、危險徵象、鑑別及檢查的適用性、優先順序與缺漏；各項檢查並非所有病人均須執行。
- 腹痛原始資料含 14 個區段，超過 12 段上限；新版以 11 區段加三態承接，舊有三個陰性區及完整順序保留於 legacy_sections。需確認「其他」、舊陰性資料的映射和未選＝未知。
- 腹痛舊資料的「其他」及「不確定」重複出現在不同問題中；沿用原始選項以保持相容。原有相關病史與共用疾病史亦有重疊，須確認遷移時如何呈現。
- 發燒的培養、胸痛心電圖、腸胃出血輸血相容檢驗及驗孕等不在現有抽血群組中，應由介面工程師確認如何另行呈現；影像與抽血皆須依個案選擇。
- 低血鈉的血液與尿液滲透壓、尿鈉；高血糖的血清滲透壓；貧血的鐵與完整溶血檢驗均未完整涵蓋於現有分組，需另確認補充方式。`urine` 現有分組僅為尿液鏡檢，並非尿鈉或尿滲透壓。
- 模型提示與建議共同主訴是否符合手機收案流程；病人多個主訴並存時重複項目如何合併。

## 參考資料

- 2021 AHA/ACC Guideline for the Evaluation and Diagnosis of Chest Pain（2021）：https://www.jacc.org/doi/10.1016/j.jacc.2021.07.053
- ACG Clinical Guideline: Upper Gastrointestinal and Ulcer Bleeding（2021）：https://pubmed.ncbi.nlm.nih.gov/33929377/
- Merck Manual Professional Edition, Evaluation of the Patient With Pulmonary Issues（2025 審閱，2026 更新）：https://www.merckmanuals.com/professional/pulmonary-disorders/approach-to-the-pulmonary-patient/evaluation-of-the-patient-with-pulmonary-issues

以上資料用於整體方向參考，並非逐項驗證；其他模組尚需補充並核對來源。
