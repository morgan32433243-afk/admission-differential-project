"""Builds the clinician review page and COMPASS_REVIEW.md from the live tables in compass.py.
Item ids are the keys of saved answers: never rename one; add new ids instead."""
import html, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import compass, compass_catalogue as catalogue

# (id, 標題, 目前規則, 請特別看)
TRIGGERS = [
 ('t-pe', '肺栓塞 → Wells／YEARS、PERC', '診斷寫肺栓塞、PE 或 VTE 時推薦。已確診，或敗血性、脂肪、羊水、空氣、腫瘤栓塞不推薦。', 'PERC 要先確認 PE 機率 <15%（例如 Wells <2）才計算。依 2026 AHA/ACC PE 指引表 3。'),
 ('t-pna', '肺炎 → CURB-65／重症 CAP、PSI', '診斷含 pneumonia 時推薦。院內型、呼吸器相關、術後、肺囊蟲、機化性、嗜酸性、間質性不推薦。', 'PSI 排在 CURB-65 前面，依 2019 ATS/IDSA；兩者只用於非免疫低下成人。吸入性、病毒性肺炎仍推薦，由適用條件把關。'),
 ('t-acs', 'ACS → HEART、TIMI', '診斷寫 ACS、NSTEMI、不穩定型心絞痛、心肌缺血或梗塞時推薦。只寫 STEMI 不推薦；已確診時不推薦 HEART。', '供需失衡（type 2）也會推薦，由適用條件把關。'),
 ('t-ugib', '上消化道出血 → Glasgow-Blatchford、AIMS65', '診斷寫上消化道出血、靜脈曲張出血、潰瘍出血或 Mallory-Weiss 時推薦。下消化道出血不推薦。', '靜脈曲張出血也用同一組分數。'),
 ('t-panc', '急性胰臟炎 → BISAP', '診斷含 pancreatitis 時推薦。慢性、自體免疫，或只是誘因、併發症中提到時不推薦。', 'ACG 2024：單靠分數或影像不足以預測重症，表單已註明。'),
]
AUTO = [
 ('a-num', '生命徵象與抽血直接帶入', '年齡、性別、血壓、心跳、呼吸、SpO₂、BUN、Hb、Hct、Platelet、Na、Glucose、Albumin、INR、Troponin。', '不檢查是否為同一時間點的數值。'),
 ('a-dd', 'D-dimer 換算單位', '問診填 µg/mL FEU，乘 1000 後以 ng/mL FEU 計算。', '請確認貴院報告是 FEU，不是 DDU。'),
 ('a-temp', '體溫直接帶入', '帶入重症 CAP 條件與 PSI，並註明量測部位未記錄。', '重症 CAP 原條件是核心體溫 <36°C。'),
 ('a-hemo', '咳血', '主訴選「咳血」，或任一主訴的伴隨症狀標「咳血」有／無。用於 Wells、PERC。', '「痰中帶血」不會自動算咳血。'),
 ('a-melena', '黑便', '主訴選「黑便」，或問診標「黑便」。用於 Glasgow-Blatchford。', ''),
 ('a-sync', '暈厥', '主訴選「暈厥」，或問診標「暈厥」有／無。用於 Glasgow-Blatchford。', '「快昏倒」不算暈厥。'),
 ('a-leg', '單側腿腫', '問診標「單側腫脹」有／無。用於 PERC。', ''),
 ('a-unst', '血流動力學不穩定', '問診標「血流動力不穩」有／無。用於 Wells、PERC。', ''),
 ('a-liver', '肝硬化 → 肝病「是」', '用於 PSI、Glasgow-Blatchford。', ''),
 ('a-chf', '心衰竭 → 心衰竭「是」', '用於 PSI、Glasgow-Blatchford。', ''),
 ('a-cvd', '中風 → 腦血管疾病「是」', '用於 PSI。', ''),
 ('a-renal', '慢性腎病或透析 → 腎臟病「是」', '用於 PSI。', ''),
 ('a-cad', '冠心病 → 動脈粥樣硬化「是」', '用於 HEART。', '勾選即直接給危險因子 2 分。'),
 ('a-nh', '失智且註明護理之家 → 護理之家住民「是」', '用於 PSI。', ''),
 ('a-wbc', 'WBC ≥4 → 「感染所致 WBC <4000」為「否」', '低於 4 時不自動代答，請你判斷原因。', ''),
]
HINTS = [
 ('h-surg', '近期手術、久臥或長途旅行', 'Wells 問「臥床 ≥3 日或近 4 週手術」；PERC 問「近 4 週需住院的手術或外傷」。', '問診沒有記錄確切時間。'),
 ('h-dvt', '下肢腫脹、單側腫脹', 'Wells 問「DVT 臨床徵象（腿腫及深靜脈壓痛）」。', ''),
 ('h-cancer', '疾病史的癌症', 'Wells 問「近 6 個月內治療或緩和治療」；PSI 問「活動性或一年內診斷」。', ''),
 ('h-horm', '荷爾蒙使用', 'PERC 問「外源性雌激素」。', ''),
 ('h-conf', '意識改變', 'CURB-65、PSI、AIMS65 都只提示，由你確認是否為本次新發。', 'PSI 原定義排除已知的慢性意識改變。'),
 ('h-hep', 'B 肝、C 肝、肝癌', 'PSI 問「肝硬化或其他慢性肝病」；Glasgow-Blatchford 問「急慢性肝病」。', '慢性活動性肝炎符合；單純帶原或已治癒的 C 肝不一定，問診沒有區分，所以只提示。'),
 ('h-stroke', '中風', 'HEART 問「已知動脈粥樣硬化疾病」，僅缺血性中風符合。', ''),
 ('h-risk', '高血壓、糖尿病、高血脂、目前吸菸', 'HEART 填危險因子數；TIMI 問是否 ≥3 項。只列出已知項目，不自動加總。', '家族史和 BMI 問診沒有專用欄位。'),
 ('h-cad', '冠心病', 'TIMI 問「冠狀動脈狹窄 ≥50%」。', ''),
 ('h-trop', 'Troponin 數值', 'TIMI 問「心肌標記升高」；HEART 要另填正常上限。', ''),
 ('h-sirs', '體溫、心率、呼吸、pCO₂、WBC', 'BISAP 問「SIRS ≥2 項」。只列出數值，不自動判定。', ''),
 ('h-ph', '血液氣體 pH', 'PSI 要動脈 pH，問診沒有記錄動脈或靜脈。', ''),
]
GENERAL = [
 ('g-same', '其餘工具的帶入', '題目名稱與單位完全相同才帶入問診數值，並提醒確認採檢時點。治療前、糞便、肋膜液、最高得分值、核心體溫、血氣等題目不帶入。', ''),
 ('g-unk', '沒填就是未知', '不當成「無」或正常，分數改以可能範圍呈現。疾病沒勾選也是未知。', ''),
 ('g-conf', '問診答案互相矛盾時', '同一症狀在不同主訴一有一無，視為未知並提示。', ''),
 ('g-gate', '適用條件要全部答「是」', '有一項不是就不計算；未滿 18 歲也不計算。', ''),
 ('g-stale', '資料一改就要重算', '收案資料改變後，工具和寄信都會被擋下，要重新產生鑑別。', ''),
 ('g-mail', '計算結果另寄一封信', '按「寄送計算結果」才寄，主旨同為 new pa，內容相同不重寄。', ''),
]

def tool_items():
    for t in compass.TOOLS.values():
        fields = [f.label for f in t.fields if f.kind != 'intake' and f.source is compass.nothing]
        yield ('k-' + t.key, t.name, t.purpose + '。計算前要確認：' + '；'.join(g.label for g in t.gates) + '。' +
               ('只能由你填：' + '、'.join(fields) + '。' if fields else ''), '')

def history_items():
    import compass_history as h
    where = {}
    for _, tool in catalogue.load().values():
        for f in tool.fields: where.setdefault(f.label, []).append(tool.name)
    return [(title, [f"{label}（{'、'.join(where.get(label, []))}）" for label in table]) for title, table in (('直接帶入「是」', h.FILL), ('只提示，由醫師回答', h.HINT))]

def more_items():
    when = {'': '', 'pre': '（尚未確診時）', 'post': '（已確診時）'}
    names = catalogue.load()
    return ['／'.join(names[k][1].name for k in keys) + when[w] + f'：`{pattern}`' + (f'，排除 `{x}`' if x else '') for pattern, x, keys, w in catalogue.MORE]

SOURCES = '''## 依據

- PE：2026 AHA/ACC/ACCP/ACEP/CHEST 等急性肺栓塞指引，表 3 — https://www.ahajournals.org/doi/10.1161/CIR.0000000000001415
- 肺炎：2019 ATS/IDSA CAP 指引（PSI 優先於 CURB-65）— https://pmc.ncbi.nlm.nih.gov/articles/PMC6812437/ 。2025 ATS 更新的摘要未提到評分工具有變動，全文未核對。
- PSI 各項定義：引用 Fine 1997 的試驗計畫書附錄 — https://cdn.clinicaltrials.gov/large-docs/42/NCT04779242/Prot_000.pdf ，原始論文未核對。
- ACS：2025 ACC/AHA ACS 指引（GRACE、TIMI 用於風險分層，不作診斷）— https://www.ahajournals.org/doi/10.1161/CIR.0000000000001309
- 上消化道出血：ACG 2021 指引，肝病與心衰竭定義 — https://www.darmzentrum-bern.ch/fileadmin/darmzentrum/Education/Bible_Class/2022/upper_GI_bleeding/ACG_-_Upper_GI_Bleed_2021.pdf
- 急性胰臟炎：ACG 2024 指引摘要 — https://www.guidelinecentral.com/guideline/12896/
- 敗血症：2026 SSC 指引，篩檢用 NEWS、NEWS2、MEWS 或 SIRS，優於單用 qSOFA，故 NEWS2 排第一 — https://link.springer.com/article/10.1007/s00134-026-08361-1 （只看摘要）
- 肝硬化腹水：AASLD 2021、EASL 2018，因腹水或併發症住院應做診斷性腹水穿刺，故失代償時加推腹水工具（只看摘要）
- DKA／HHS：2024 ADA/EASD 共識；低血鈉：2014 歐洲指引，未找到新版；AKI：KDIGO 2012，2026 版仍為草案；心房顫動：2024 ESC（均只看摘要，工具未變更）
- 其他診斷的對照只依 Compass 工具本身的用途配對，未逐一查證指引。
'''

SECTIONS = [('什麼診斷推薦什麼工具', '依 AI 寫出的英文診斷名稱比對。', TRIGGERS),
            ('每個工具的適用條件', '全部答「是」才會計算。', list(tool_items())),
            ('自動帶入的資料', '這些不用再問你，直接採用問診答案。', AUTO),
            ('只提示、由你回答', '問診有相近資料，但意思不完全相同。', HINTS),
            ('整體規則', '所有工具共用。', GENERAL)]
ids = [i[0] for _, _, items in SECTIONS for i in items]
assert len(ids) == len(set(ids))

def main(url=''):
    here = Path(__file__).parent
    data = [{'title': t, 'lead': l, 'items': [dict(zip(('id', 'name', 'rule', 'look'), i)) for i in items]} for t, l, items in SECTIONS]
    page = (here / 'template.html').read_text(encoding='utf-8')
    (here / 'index.html').write_text(page.replace('/*DATA*/', json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')), encoding='utf-8')
    lines = ['# Clinical Compass 對照規則審閱', '', f'由 `review/build.py` 產生。使用者 2026-12-25 授權由 Claude 依指引決定；未經臨床驗證。', '']
    if url: lines += [f'線上勾選頁（私人）：{url}', '']
    for t, l, items in SECTIONS:
        lines += [f'## {t}', '', l, ''] + [f"- **{n}**（`{i}`）：{r}" + (f' 請留意：{k}' if k else '') for i, n, r, k in items] + ['']
    lines += ['## 病史、症狀與用藥的共用對照', '', '`compass_history.py`：同一題目在所有工具採同一規則。未勾選不當成「否」；菸酒預設 denied 也不當成「否」。', '']
    for t, rows in history_items(): lines += [f'### {t}', ''] + ['- ' + r for r in rows] + ['']
    lines += ['## 其他診斷的建議工具', ''] + ['- ' + i for i in more_items()] + ['', SOURCES]
    (ROOT / 'COMPASS_REVIEW.md').write_text('\n'.join(lines), encoding='utf-8')
    print(len(ids), 'items', (here / 'index.html').stat().st_size, 'bytes')

if __name__ == '__main__':
    main(*sys.argv[1:])
