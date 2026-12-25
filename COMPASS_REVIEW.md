# Clinical Compass 對照規則審閱

由 `review/build.py` 產生。使用者 2026-12-25 授權由 Claude 依指引決定；未經臨床驗證。

線上勾選頁（私人）：https://claude.ai/artifact/6a8hnpqGwTJ7J4MDFpFyx9

## 什麼診斷推薦什麼工具

依 AI 寫出的英文診斷名稱比對。

- **肺栓塞 → Wells／YEARS、PERC**（`t-pe`）：診斷寫肺栓塞、PE 或 VTE 時推薦。已確診，或敗血性、脂肪、羊水、空氣、腫瘤栓塞不推薦。 請留意：PERC 要先確認 PE 機率 <15%（例如 Wells <2）才計算。依 2026 AHA/ACC PE 指引表 3。
- **肺炎 → CURB-65／重症 CAP、PSI**（`t-pna`）：診斷含 pneumonia 時推薦。院內型、呼吸器相關、術後、肺囊蟲、機化性、嗜酸性、間質性不推薦。 請留意：PSI 排在 CURB-65 前面，依 2019 ATS/IDSA；兩者只用於非免疫低下成人。吸入性、病毒性肺炎仍推薦，由適用條件把關。
- **ACS → HEART、TIMI**（`t-acs`）：診斷寫 ACS、NSTEMI、不穩定型心絞痛、心肌缺血或梗塞時推薦。只寫 STEMI 不推薦；已確診時不推薦 HEART。 請留意：供需失衡（type 2）也會推薦，由適用條件把關。
- **上消化道出血 → Glasgow-Blatchford、AIMS65**（`t-ugib`）：診斷寫上消化道出血、靜脈曲張出血、潰瘍出血或 Mallory-Weiss 時推薦。下消化道出血不推薦。 請留意：靜脈曲張出血也用同一組分數。
- **急性胰臟炎 → BISAP**（`t-panc`）：診斷含 pancreatitis 時推薦。慢性、自體免疫，或只是誘因、併發症中提到時不推薦。 請留意：ACG 2024：單靠分數或影像不足以預測重症，表單已註明。

## 每個工具的適用條件

全部答「是」才會計算。

- **Wells PE／YEARS**（`k-wells_pe`）：診斷前機率，不是確診或排除。計算前要確認：成人、疑似但尚未確診 PE，且非懷孕、未在抗凝治療中。只能由你填：PE 比其他診斷更可能（臨床判斷）、曾有 DVT／PE。
- **PERC**（`k-perc`）：低機率者的排除規則，僅限低臨床機率。計算前要確認：醫師判斷 PE 機率 <15%（例如 Wells <2），且為非懷孕的急診成人；SpO₂ 是在室內空氣下測量。只能由你填：曾有 DVT／PE。
- **PSI（PORT）**（`k-psi`）：肺炎預後分級，ATS/IDSA 優先於 CURB-65；不單獨決定住院。計算前要確認：成人、已臨床診斷社區型肺炎，且非院內感染、非免疫低下。只能由你填：影像顯示肋膜積液、PaO₂（mmHg）。
- **CURB-65／重症 CAP 條件**（`k-cap`）：肺炎嚴重度，不是肺炎診斷。計算前要確認：成人、已臨床診斷社區型肺炎，且非院內感染、非免疫低下。只能由你填：呼吸衰竭需侵入性機械通氣、敗血性休克需升壓劑、多葉肺浸潤、低血壓需積極輸液、P/F ratio（mmHg）。
- **HEART**（`k-heart`）：急診疑似 ACS 的風險分層，不是確診或排除。計算前要確認：急診疑似 ACS 胸痛，且非明確 STEMI、非不穩定。只能由你填：病史對 ACS 的懷疑程度、ECG、同一檢驗的 troponin 正常上限（ng/L）。
- **TIMI（UA／NSTEMI）**（`k-timi`）：UA／NSTEMI 短期事件風險，不用於一般胸痛排除。計算前要確認：已確認為 UA／NSTEMI 情境（非 STEMI）。只能由你填：過去 7 天使用 aspirin、過去 24 小時至少 2 次心絞痛、ST 偏移 ≥0.5 mm。
- **Glasgow-Blatchford／AIMS65**（`k-ugib`）：上消化道出血風險，內視鏡前。計算前要確認：成人、疑似急性上消化道出血，尚未做內視鏡。
- **BISAP**（`k-bisap`）：急性胰臟炎預後；單靠分數不足以預測重症。計算前要確認：已診斷急性胰臟炎；以下資料皆為入院 24 小時內。只能由你填：影像顯示肋膜積液、GCS（3–15）。

## 自動帶入的資料

這些不用再問你，直接採用問診答案。

- **生命徵象與抽血直接帶入**（`a-num`）：年齡、性別、血壓、心跳、呼吸、SpO₂、BUN、Hb、Hct、Platelet、Na、Glucose、Albumin、INR、Troponin。 請留意：不檢查是否為同一時間點的數值。
- **D-dimer 換算單位**（`a-dd`）：問診填 µg/mL FEU，乘 1000 後以 ng/mL FEU 計算。 請留意：請確認貴院報告是 FEU，不是 DDU。
- **體溫直接帶入**（`a-temp`）：帶入重症 CAP 條件與 PSI，並註明量測部位未記錄。 請留意：重症 CAP 原條件是核心體溫 <36°C。
- **咳血**（`a-hemo`）：主訴選「咳血」，或任一主訴的伴隨症狀標「咳血」有／無。用於 Wells、PERC。 請留意：「痰中帶血」不會自動算咳血。
- **黑便**（`a-melena`）：主訴選「黑便」，或問診標「黑便」。用於 Glasgow-Blatchford。
- **暈厥**（`a-sync`）：主訴選「暈厥」，或問診標「暈厥」有／無。用於 Glasgow-Blatchford。 請留意：「快昏倒」不算暈厥。
- **單側腿腫**（`a-leg`）：問診標「單側腫脹」有／無。用於 PERC。
- **血流動力學不穩定**（`a-unst`）：問診標「血流動力不穩」有／無。用於 Wells、PERC。
- **肝硬化 → 肝病「是」**（`a-liver`）：用於 PSI、Glasgow-Blatchford。
- **心衰竭 → 心衰竭「是」**（`a-chf`）：用於 PSI、Glasgow-Blatchford。
- **中風 → 腦血管疾病「是」**（`a-cvd`）：用於 PSI。
- **慢性腎病或透析 → 腎臟病「是」**（`a-renal`）：用於 PSI。
- **冠心病 → 動脈粥樣硬化「是」**（`a-cad`）：用於 HEART。 請留意：勾選即直接給危險因子 2 分。
- **失智且註明護理之家 → 護理之家住民「是」**（`a-nh`）：用於 PSI。
- **WBC ≥4 → 「感染所致 WBC <4000」為「否」**（`a-wbc`）：低於 4 時不自動代答，請你判斷原因。

## 只提示、由你回答

問診有相近資料，但意思不完全相同。

- **近期手術、久臥或長途旅行**（`h-surg`）：Wells 問「臥床 ≥3 日或近 4 週手術」；PERC 問「近 4 週需住院的手術或外傷」。 請留意：問診沒有記錄確切時間。
- **下肢腫脹、單側腫脹**（`h-dvt`）：Wells 問「DVT 臨床徵象（腿腫及深靜脈壓痛）」。
- **疾病史的癌症**（`h-cancer`）：Wells 問「近 6 個月內治療或緩和治療」；PSI 問「活動性或一年內診斷」。
- **荷爾蒙使用**（`h-horm`）：PERC 問「外源性雌激素」。
- **意識改變**（`h-conf`）：CURB-65、PSI、AIMS65 都只提示，由你確認是否為本次新發。 請留意：PSI 原定義排除已知的慢性意識改變。
- **B 肝、C 肝、肝癌**（`h-hep`）：PSI 問「肝硬化或其他慢性肝病」；Glasgow-Blatchford 問「急慢性肝病」。 請留意：慢性活動性肝炎符合；單純帶原或已治癒的 C 肝不一定，問診沒有區分，所以只提示。
- **中風**（`h-stroke`）：HEART 問「已知動脈粥樣硬化疾病」，僅缺血性中風符合。
- **高血壓、糖尿病、高血脂、目前吸菸**（`h-risk`）：HEART 填危險因子數；TIMI 問是否 ≥3 項。只列出已知項目，不自動加總。 請留意：家族史和 BMI 問診沒有專用欄位。
- **冠心病**（`h-cad`）：TIMI 問「冠狀動脈狹窄 ≥50%」。
- **Troponin 數值**（`h-trop`）：TIMI 問「心肌標記升高」；HEART 要另填正常上限。
- **體溫、心率、呼吸、pCO₂、WBC**（`h-sirs`）：BISAP 問「SIRS ≥2 項」。只列出數值，不自動判定。
- **血液氣體 pH**（`h-ph`）：PSI 要動脈 pH，問診沒有記錄動脈或靜脈。

## 整體規則

所有工具共用。

- **其餘工具的帶入**（`g-same`）：題目名稱與單位完全相同才帶入問診數值，並提醒確認採檢時點。治療前、糞便、肋膜液、最高得分值、核心體溫、血氣等題目不帶入。
- **沒填就是未知**（`g-unk`）：不當成「無」或正常，分數改以可能範圍呈現。疾病沒勾選也是未知。
- **問診答案互相矛盾時**（`g-conf`）：同一症狀在不同主訴一有一無，視為未知並提示。
- **適用條件要全部答「是」**（`g-gate`）：有一項不是就不計算；未滿 18 歲也不計算。
- **資料一改就要重算**（`g-stale`）：收案資料改變後，工具和寄信都會被擋下，要重新產生鑑別。
- **計算結果另寄一封信**（`g-mail`）：按「寄送計算結果」才寄，主旨同為 new pa，內容相同不重寄。

## 其他診斷的建議工具

- 確診 PE · PESI／ESC 風險／確診 PE · sPESI（已確診時）：`pulmonary (?:thrombo)?-?embol|(?-i:\bPE\b)`，排除 `septic|\bfat\b|amniotic|\bair\b|tumou?r embol`
- 疑似 DVT · Wells／疑似 DVT · 診斷路徑（尚未確診時）：`deep (?:vein|venous) thrombo|(?-i:\bDVT\b)`
- ACS · GRACE：`acute coronary|(?-i:\bACS\b)|STEMI|unstable angina|acute myocardial infarction|ST[- ](?:segment )?elevation`
- 主動脈 · ADD-RS（尚未確診時）：`aortic (?:dissection|syndrome)|intramural ha?ematoma`
- AF · 栓塞風險／HAS-BLED／AF · 抗凝評估流程：`atrial (?:fibrillation|flutter)`
- NYHA 功能分級／H₂FPEF：`heart failure|cardiogenic pulmonary (?:o?edema)`，排除 `right heart failure`
- 暈厥 · CSRS：`syncope`
- QTc 校正／QT · Tisdale：`long QT|QT prolong|torsade`
- 周邊動脈 · ABI／TBI：`peripheral arter|limb isch`
- HCM · 猝死風險（已確診時）：`hypertrophic cardiomyopathy`
- 肋膜積液／肋膜積液 · 引流與病因線索：`pleural effusion|empyema|parapneumonic|ha?emothorax`
- COPD · GOLD 分級與 ABE 分組：`(?-i:\bCOPD\b)|chronic obstructive`
- ARDS · Global 定義（2024）／氧合與 ARDS：`acute respiratory distress|(?-i:\bARDS\b)`
- 氧合與 ARDS／低血氧 · A–a gradient：`hypox[a-z]*mic respiratory failure`
- 肺高壓 · 血行動力學分型／肺高壓 · 四層風險（COMPERA 2.0）：`pulmonary (?:arterial )?hypertension`
- 肺結節 · Brock（PanCan）／肺結節 · Mayo Clinic：`(?:pulmonary|lung) nodule`
- DKA／HHS 條件／高血糖危象緩解：`ketoacidosis|hyperosmolar|(?-i:\bDKA\b|\bHHS\b)`，排除 `alcoholic|starvation`
- 甲狀腺風暴 · BWPS／甲狀腺風暴 · JTA：`thyroid storm|thyrotoxic crisis`
- 黏液水腫昏迷 · Popoveniuc：`myx?o?edema (?:coma|crisis)`
- 甲狀腺功能：`hyperthyroid|hypothyroid|thyrotoxicosis|thyroiditis`
- 低血糖與Whipple triad：`hypoglyc[a-z]*mi`
- 腎上腺功能：`adrenal (?:insufficiency|crisis)`
- 醛固酮／Renin · ARR：`aldosteronism`
- Cushing · 篩檢結果核對：`cushing`
- 鈣／鎂／磷 · 單位與排泄率／高血鈣鑑別 · CCCR：`hypercalc[a-z]*mi`
- 鈣／鎂／磷 · 單位與排泄率：`hypocalc|hypomagnes|hypermagnes|hypophosphat|hyperphosphat`
- 下消化道出血 · Oakland：`lower (?:GI|gastro-?intestinal)(?: tract)? (?:bleed|ha?emorrhage)|diverticular (?:bleed|ha?emorrhage)`
- Child–Pugh／MELD 3.0：`cirrhosis|varice\w* (?:with )?(?:bleed|ha?emorrhage)|hepatorenal|hepatic encephalopathy`
- 腹水與感染評估／腹膜炎 · Runyon：`ascites|bacterial peritonitis`
- 急性膽管炎 · Tokyo 2018：`cholangitis`，排除 `sclerosing|primary biliary|autoimmune`
- 急性膽囊炎 · Tokyo 2018：`cholecystitis`，排除 `^\W*chronic`
- 酒精相關肝炎 · DF／MELD 3.0：`alcohol\w*(?:[- ](?:associated|related))? hepatitis`
- 急性肝衰竭 · King’s College：`acute liver failure|fulminant hepat`，排除 `on-chronic`
- 肝損傷型態／疑似 DILI · updated RUCAM 2016：`drug[- ]induced (?:liver|hepat)|(?-i:\bDILI\b)`
- 肝損傷型態：`hepatitis|liver injury`，排除 `alcohol`
- 肝纖維化指標：`steatohepatitis|steatotic|fatty liver|hepatic fibrosis`
- 潰瘍性結腸炎 · Truelove–Witts／Mayo：`ulcerative colitis`
- Crohn’s disease · Harvey–Bradshaw：`crohn`
- 貧血與造血反應：`an[a]?emia`，排除 `leuk`
- HIT · 4Ts（尚未確診時）：`heparin[- ]induced|(?-i:\bHIT\b)`
- ISTH overt DIC · 2025：`disseminated intravascular|(?-i:\bDIC\b)`
- 疑似TTP · PLASMIC（尚未確診時）：`thrombotic (?:thrombocytopenic|microangiopath)|(?-i:\bTTP\b)`
- 腫瘤溶解 · Cairo–Bishop：`tumou?r lysis`
- 骨髓瘤 · SLiM-CRAB：`(?:multiple|plasma cell) myeloma`，排除 `smou?ldering`
- CRS · ASTCT 2019：`cytokine release`
- Sepsis-3／qSOFA／SOFA 原版：`\bsepsis\b|septic shock|urosepsis`
- Duke-ISCVID 2023：`endocarditis`，排除 `marantic|nonbacterial`
- ANC 與發燒條件／MASCC／FN 門診與感染評估：`neutropeni[ac] (?:fever|sepsis)|febrile neutropenia`
- HScore：`h[a]?emophagocytic`
- 4AT · 譫妄篩檢：`delirium`
- TIA · ABCD²：`transient isch|(?-i:\bTIA\b)`
- 疑似中風 · 急性評估清單／NIHSS · 分項計算：`(?:isch?emic|acute|h[a]?emorrhagic) stroke|cerebral infarct|intracerebral h|cerebrovascular accident`
- 酒精戒斷 · CIWA-Ar：`alcohol withdrawal|delirium tremens`
- 痛風 · ACR／EULAR：`\bgout`
- SLE · EULAR／ACR：`lupus`，排除 `drug[- ]induced|anticoagulant`
- RA · 2010分類條件（尚未確診時）：`rheumatoid arthritis`
- RA · CDAI／SDAI（已確診時）：`rheumatoid arthritis`
- 成人Still病 · Yamaguchi：`adult[- ]onset still|still'?s disease`
- Sjögren · 2016分類：`sj[oö]gren`
- 全身性硬化症 · 2013分類：`systemic sclerosis|scleroderma`
- GBS · mEGOS（2011）／GBS · EGOS（2007）：`guillain`
- AKI 分期／AKI · 病因評估／FENa／FEUrea：`acute kidney injury|(?-i:\bAKI\b)|acute (?:renal failure|tubular)`
- 腎功能與 G／A 分類：`chronic kidney disease|(?-i:\bCKD\b)`
- 橫紋肌溶解 · McMahon：`rhabdomyolysis`
- 低血鈉與滲透壓：`hyponatr`
- 高血鈉與自由水缺乏量：`hypernatr`
- 高／低血鉀 · 尿鉀比值：`hypokal|hyperkal`
- 動脈血氣 ABG／酸鹼分析：`(?:metabolic|lactic|respiratory) (?:acidosis|alkalosis)`

## 依據

- PE：2026 AHA/ACC/ACCP/ACEP/CHEST 等急性肺栓塞指引，表 3 — https://www.ahajournals.org/doi/10.1161/CIR.0000000000001415
- 肺炎：2019 ATS/IDSA CAP 指引（PSI 優先於 CURB-65）— https://pmc.ncbi.nlm.nih.gov/articles/PMC6812437/ 。2025 ATS 更新的摘要未提到評分工具有變動，全文未核對。
- PSI 各項定義：引用 Fine 1997 的試驗計畫書附錄 — https://cdn.clinicaltrials.gov/large-docs/42/NCT04779242/Prot_000.pdf ，原始論文未核對。
- ACS：2025 ACC/AHA ACS 指引（GRACE、TIMI 用於風險分層，不作診斷）— https://www.ahajournals.org/doi/10.1161/CIR.0000000000001309
- 上消化道出血：ACG 2021 指引，肝病與心衰竭定義 — https://www.darmzentrum-bern.ch/fileadmin/darmzentrum/Education/Bible_Class/2022/upper_GI_bleeding/ACG_-_Upper_GI_Bleed_2021.pdf
- 急性胰臟炎：ACG 2024 指引摘要 — https://www.guidelinecentral.com/guideline/12896/
- 其他診斷的對照只依 Compass 工具本身的用途配對，未逐一查證指引。
