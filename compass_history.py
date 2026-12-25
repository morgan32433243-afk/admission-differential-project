"""One table that carries history, symptoms and drugs into every Compass tool that asks the same thing.

Keys are exact Compass question labels. FILL: the intake answer means the same, so it is used.
HINT: related but not equivalent (timing, severity, cause), so it is shown and the clinician answers.
An unticked item is unknown, never "no"; smoking and alcohol default to "denied" in the intake, so
"denied" is never read as an answer either. A "no" only comes from a symptom explicitly marked absent.
"""
import complaints as C
from compass import disease, finding, measured


def treated(*pairs):
    """((disease, treatment), ...): a recorded treatment for a ticked disease."""
    def get(case):
        chosen = case.selected_diseases()
        hit = [f'{d}：{t}' for d, t in pairs if d in chosen and t in (case.treatments.get(d) or {}).get('options', [])]
        return ('yes', '疾病史：' + '、'.join(hit)) if hit else (None, '')
    return get


def present(*options):
    """Yes when any of these findings is marked present and none of them is also marked absent."""
    def get(case):
        hit, absent = [], set()
        for complaint in case.complaints:
            for s in C.sections(complaint):
                hit += [o for o in options if o in case.selections.get(s['key'], [])]
                absent |= {o for o in options if o in case.selections.get(s['key'] + '_no', [])}
        hit = list(dict.fromkeys(hit))
        if absent & set(hit):
            return None, f"問診「{'、'.join(sorted(absent & set(hit)))}」有無矛盾，請確認"
        return ('yes', f"問診「{'、'.join(hit)}」") if hit else (None, '')
    return get


def first(*sources):
    """The first source that answers; otherwise every hint."""
    def get(case):
        got = [s(case) for s in sources]
        return next((g for g in got if g[0] is not None), (None, '；'.join(dict.fromkeys(n for _, n in got if n))))
    return get


def hint(text, *sources):
    """Never answers: turns whatever the sources found into a reminder."""
    def get(case):
        notes = [note for _, note in (s(case) for s in sources) if note]
        return None, '、'.join(dict.fromkeys(notes)) + f'；{text}' if notes else ''
    return get


def cancer(case):
    chosen = case.selections.get('pmh_cancer', [])
    return ('yes', '疾病史：' + '、'.join(case.disease_with_treatment(d) for d in chosen)) if chosen else (None, '')


def smoking(*choices):
    def get(case):
        choice = (case.social.get('cigarette') or {}).get('choice')
        return ('yes', f'個人史：{choice}') if choice in choices else (None, '')
    return get


def drinking(case):
    record = case.social.get('alcohol') or {}
    return None, 'Alcohol：' + ' '.join(filter(None, (record['choice'], record['detail']))) if record.get('choice') not in (None, 'denied') else ''


def female(case):
    value = {'女性': 'yes', '男性': 'no'}.get(case.demographics.get('sex'))
    return value, '基本資料' if value else ''


def statin(case):
    value, note = treated(('高血脂', 'Statin'))(case)
    return ('current', note) if value else (None, '')


def pressure(case):
    parts = [measured(k)(case)[1] for k in ('sbp', 'dbp')]
    return None, '、'.join(p for p in parts if p)


MENTAL = finding('意識改變')
DIURETIC = first(finding('利尿劑'), treated(('心衰竭', 'Diuretics'), ('肝硬化', 'Diuretics')))
STEROID = finding('類固醇使用')
STROKE, HF, AF, CIRRHOSIS = disease('中風'), disease('心衰竭'), disease('心房顫動'), disease('肝硬化')
HTN, DM, COPD, DIALYSIS = disease('高血壓'), disease('糖尿病'), disease('COPD'), disease('透析')
UNSTABLE = finding('血流動力不穩')
SURGERY = present('近期手術', '近期手術或長途旅行', '近期腹部手術', '近期住院或手術')
IMMOBILE = present('久臥或長途旅行', '久臥')
LEG = present('單側腫脹', '下肢腫脹', '凹陷性', '疼痛性')

FILL = {
    '糖尿病': DM, '已知糖尿病': DM, '已知糖尿病史': DM,
    '高血壓病史／接受治療': HTN, '高血壓病史': HTN,
    '心衰竭': HF, '慢性心衰竭': HF, '心衰竭病史': HF, '臨床心衰竭／左室功能障礙': HF, '心衰竭或呼吸衰竭': HF,
    '心衰竭或慢性肺病': disease('心衰竭', 'COPD', hint_only=('氣喘',)), '有 COPD': COPD, '慢性肺病': disease('COPD', hint_only=('氣喘',)),
    '有心衰、肝硬化或明顯鬱血？': disease('心衰竭', '肝硬化'),
    '中風病史': STROKE, '曾中風／TIA': STROKE, '中風／TIA病史': STROKE, '既往中風／TIA／動脈栓塞': STROKE,
    '已知腎功能受損': disease('慢性腎病', '透析'), '目前透析': DIALYSIS,
    '腎異常：透析、腎移植或Cr≥200 µmol/L（約2.26 mg/dL）': disease('透析', hint_only=('慢性腎病',)),
    '有 AKI／明顯腎功能不全？': disease('透析', hint_only=('慢性腎病',)),
    '肝硬化': CIRRHOSIS, '肝異常：肝硬化，或bilirubin>2×ULN且AST／ALT／ALP>3×ULN': CIRRHOSIS,
    'ESC 2024 VA血管疾病：冠心病（如MI、心絞痛、重建或影像顯著CAD）或周邊血管疾病／複雜主動脈斑塊': disease('冠心病'),
    '心臟病史（如CAD、瓣膜病、心肌病、心衰竭、已知心律不整／裝置）': disease('冠心病', '心衰竭', '心房顫動'),
    '冠狀動脈支架／CABG史': treated(('冠心病', 's/p CABG')), '陣發或持續性AF': AF,
    '癌症': cancer, '癌症病史': cancer,
    '目前吸菸': smoking('current smoker'), '目前或曾經吸菸': smoking('current smoker', 'quit'),
    '使用statin': treated(('高血脂', 'Statin')), 'Statin': statin,
    '近期使用利尿劑？': DIURETIC,
    '抗血小板或NSAID使用': first(present('抗血小板藥', '非類固醇消炎藥'), treated(('冠心病', 'On DAPT'), ('中風', 'Antiplatelet'))),
    '有任何途徑類固醇使用／近期減量史': STEROID, '有外源性類固醇暴露（含吸入、外用、注射）': STEROID,
    '正在接受荷爾蒙治療': present('荷爾蒙使用'), '女性（傳統VASc模型性別項）': female,
    '咳血': finding('咳血', present=('hemoptysis',)),
    '噁心、嘔吐或腹瀉': present('噁心', '嘔吐', '腹瀉', '嘔吐或腹瀉', '嘔吐腹瀉'),
    '有休克／持續低血壓等不穩定病況？': UNSTABLE,
    '有低血壓、體液流失或低有效循環容量？': present('血流動力不穩', '低灌流徵象', '脫水徵象', '急性失水', '近期大量失血', '近期大量流失'),
    '近期腎毒性藥物、顯影劑或感染暴露？': present('腎毒性藥物', '近期腎毒性藥物', '近期顯影劑', '近期感染'),
    '有咳血、紫斑、溶血或血小板低下？': present('咳血', '紫斑'),
    '有出血線索': present('血便', '黑便', '吐血', '咖啡色嘔吐物', '鮮血便', '暗紅血便', '活動性出血', '咳血', '血尿'),
    '胸／背／腹痛撕裂樣': present('撕裂'),
}

WHEN, NEW, ACTIVE, FIT = '請確認時間', '請確認是否為本次新發', '請確認是否仍在治療或活動中', '請判斷是否符合'
HINT = {
    **{label: hint(NEW, MENTAL) for label in (
        '意識改變', '意識改變（如 GCS <15）', '意識改變（定向力異常、嗜睡、昏迷）', '意識障礙', '新出現意識改變／肝性腦病變', 'ACVPU 意識狀態', '目前意識', '肝性腦病變')},
    '有抽搐或意識明顯變化？': hint(NEW, present('抽搐', '意識改變')),
    '已排除影響水分排泄的腎功能不全？': hint(FIT, disease('慢性腎病', '透析')), '已排除相關甲狀腺功能異常？': hint(FIT, disease('甲狀腺疾病')),
    '臨床容量狀態': hint(FIT, present('脫水徵象', '周邊水腫', '下肢水腫', '低灌流徵象')),
    '傳統VASc血管疾病：既往MI、PAD或主動脈斑塊': hint('須有 MI、PAD 或主動脈斑塊', disease('冠心病')),
    '缺血性心臟病史（如MI、陽性負荷試驗、缺血胸痛／硝酸鹽、病理Q波）': hint(FIT, disease('冠心病')),
    '已知CAD（MI／CABG／PCI）或≥3項危險因子（HTN、血脂、DM、近90天吸菸、早發CAD家族史）；只在18–50歲加分':
        hint(FIT, disease('冠心病'), disease('高血壓', '高血脂', '糖尿病'), smoking('current smoker')),
    '既往冠狀動脈介入': hint('請選類型', treated(('冠心病', 's/p PCI'))), '慢性心血管疾病': hint(FIT, disease('冠心病', '心衰竭', '心房顫動')),
    '初級預防：無已知ASCVD（MI、冠心症、中風／TIA、PAD）或心血管疾病': hint('可能不屬初級預防', disease('冠心病', '中風', '心衰竭', '心房顫動')),
    '心房顫動': hint('請確認目前是否為 AF', AF, present('心律不規則', '不規則心跳感')), '已確認臨床AF（不是僅裝置偵測AHRE）': hint(FIT, AF),
    '已確認臨床AF，且已另行評估特殊抗凝適應症': hint(FIT, AF),
    '有高血壓？': hint('請確認目前血壓', HTN, pressure), '有高血壓？（代謝性鹼中毒追查）': hint('請確認目前血壓', HTN, pressure),
    '未控制高血壓（SBP>160mmHg）': hint(FIT, HTN, pressure), '低血壓': hint(FIT, pressure), '低血壓或休克': hint(FIT, UNSTABLE, pressure),
    '平均動脈壓 MAP': hint('請填實測或計算值', pressure),
    '血行動力學不穩定（心跳停止、阻塞性休克或持續低血壓）': hint(FIT, UNSTABLE),
    '過去一週 ≥2次透析，或 ≥24h 連續靜脈血液透析': hint('請確認過去一週次數', DIALYSIS),
    '採尿時有利尿劑作用？': hint(WHEN, DIURETIC), '使用loop利尿劑': hint('請確認是否為 loop 類', DIURETIC),
    '重大出血史／出血傾向（如貧血）': hint(FIT, present('先前腸胃道出血')),
    '過量飲酒（本版採≥8 drinks／週；需核對標準飲量）': hint('請確認飲量', drinking), '目前飲酒：女性>2、男性>3杯／日（每杯10g ethanol）': hint('請確認飲量', drinking),
    **{label: hint(ACTIVE, cancer) for label in (
        '活動性癌症', '下肢：活動性癌症', '活動癌症', '癌症治療中、近6月治療或緩和治療', '目前癌症', '近一年有活動癌症', '活動癌症：局部／遠端轉移或近6個月化療／放療', '播散性惡性腫瘤')},
    **{label: hint(WHEN, SURGERY) for label in ('過去一個月內手術或骨折', '近1個月內創傷或手術')},
    **{label: hint(WHEN, IMMOBILE, SURGERY) for label in ('臥床 ≥3日或近12週全麻／區域麻醉大手術', '下肢：臥床 ≥3 日或 12 週內大手術')},
    **{label: hint(FIT, LEG) for label in ('整條腿腫脹', '凹陷水腫主要在症狀側', '下肢：整條腿腫脹', '下肢：症狀側凹陷水腫', '下肢深靜脈觸壓痛且單側水腫')},
    '有發燒、腹痛或其他感染徵象': hint(FIT, present('發燒', '腹痛')), '有符合臨床定義的發燒': hint(FIT, present('發燒'), measured('temperature')),
    '腹水': hint('請選程度', present('移動性濁音', '腹部膨隆', '近期腹水引流')),
    '靜脈pH': hint('未記錄動脈或靜脈', measured('ph')), '動脈 pH': hint('未記錄動脈或靜脈', measured('ph')),
}
TABLE = {**FILL, **HINT}
