"""Links a finished differential to Clinical Compass tools. Synthetic cases only.

Which tool goes with which diagnosis, and which intake answers may be carried over, are the
fixed tables below: the model never picks a tool, fills a field or computes a score. A field
is prefilled only when the intake item means the same thing; near matches become a hint and
stay unknown until the clinician answers. Mapping is a draft, not clinically validated.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import complaints as C
from intake import MEASURES, PMH_KEYS

COMPASS = Path(os.environ.get('COMPASS_ROOT', '/Users/morgan/clinical-compass-v1'))
SITE = 'https://clinical-compass-morgan-prototype.morgan32433243.chatgpt.site'
YN = {'yes': '是', 'no': '否'}


class CompassError(Exception):
    """User-facing reason a calculation was not done."""


# ── 從問診帶入 ─────────────────────────────────────────────
# 每個函式回傳 (值, 來源說明)；(None, 提示) 表示保持未知。

def measured(key, factor=1, note=''):
    def get(case):
        record = case.measurements.get(key)
        if not record:
            return None, ''
        unit = '' if record['unit'] in ('—', 'ratio') else ' ' + record['unit']
        return round(record['value'] * factor, 6), f"{MEASURES[key][0]} {record['value']:g}{unit}{note}"
    return get


def finding(option, present=(), hint=''):
    """Same-named finding in the currently selected complaints. Contradictory answers → unknown."""
    def get(case):
        marks = {key: 'yes' for key in present if key in case.complaints}
        for complaint in case.complaints:
            for s in C.sections(complaint):
                if option in case.selections.get(s['key'], []):
                    marks[s['key']] = 'yes'
                elif option in case.selections.get(s['key'] + '_no', []):
                    marks[s['key']] = 'no'
        values = set(marks.values())
        if len(values) == 1:
            return values.pop(), f'問診「{option}」'
        return None, f'問診「{option}」有無矛盾，請確認' if values else hint
    return get


def disease(*names, hint_only=()):
    """A ticked disease is a yes; an unticked one is unknown, never a no."""
    def get(case):
        chosen = case.selected_diseases()
        hit = [d for d in names if d in chosen]
        if hit:
            return 'yes', '疾病史：' + '、'.join(hit)
        near = [d for d in hint_only if d in chosen]
        return None, '疾病史有' + '、'.join(near) + '，請判斷是否符合' if near else ''
    return get


def cancer_hint(case):
    chosen = case.selections.get('pmh_cancer', [])
    return None, '疾病史有' + '、'.join(case.disease_with_treatment(d) for d in chosen) + '，請判斷是否符合' if chosen else ''


def seen(text, *options):
    """Hint only: a related but not equivalent intake answer."""
    def get(case):
        hit = [o for o in options for complaint in case.complaints for s in C.sections(complaint)
               if o in case.selections.get(s['key'], [])]
        return None, f"問診有「{'、'.join(dict.fromkeys(hit))}」，{text}" if hit else ''
    return get


def sex(case):
    value = {'男性': 'male', '女性': 'female'}.get(case.demographics.get('sex'))
    return value, '基本資料' if value else ''


def leukopenia(case):
    record = case.measurements.get('wbc')
    if not record:
        return None, ''
    if record['value'] >= 4:
        return 'no', f"WBC {record['value']:g} ×10³/µL"
    return None, f"WBC {record['value']:g} ×10³/µL，請確認是感染所致、非化療"


def nursing_home(case):
    record = case.treatments.get('失智')
    if '失智' in case.selected_diseases() and record and 'Nursing home resident' in record['options']:
        return 'yes', '失智：Nursing home resident'
    return None, ''


def risk_hint(case):
    known = [d for d in ('高血壓', '糖尿病', '高血脂') if d in case.selected_diseases()]
    if (case.social.get('cigarette') or {}).get('choice') == 'current smoker':
        known.append('吸菸')
    return None, '問診已知：' + '、'.join(known) + '；其餘請確認' if known else ''


def sirs_hint(case):
    parts = [measured(k)(case)[1] for k in ('temperature', 'hr', 'rr', 'pco2', 'wbc')]
    parts = [p for p in parts if p]
    return None, '問診數值：' + '、'.join(parts) if parts else ''


def nothing(_case):
    return None, ''


@dataclass(frozen=True)
class Field:
    key: str
    short: str            # 按鈕文字
    label: str            # 完整題目
    kind: str = 'yn'      # yn / check（只有勾或不勾）/ num / choice / intake（只能回問診修改）
    source: object = nothing
    options: tuple = ()   # choice: (值, 文字)
    limits: tuple = ()    # num: (最小, 最大)
    unit: str = ''


def given(key, label, source):
    return Field(key, label, label, 'intake', source)


AGE = given('age', '年齡', measured('age'))
SEX = given('sex', '性別', sex)
HR = given('hr', '心率', measured('hr'))
SBP = given('sbp', '收縮壓', measured('sbp'))
DBP = given('dbp', '舒張壓', measured('dbp'))
RR = given('rr', '呼吸頻率', measured('rr'))
SPO2 = given('spo2', 'SpO₂', measured('spo2'))
TEMP = given('temp', '體溫', measured('temperature', note='（量測部位未記錄）'))
BUN = given('bun', 'BUN', measured('bun'))
UNSTABLE = Field('unstable', '不穩定', '血流動力學不穩定', source=finding('血流動力不穩'))
HEMOPTYSIS = Field('hemoptysis', '咳血', '咳血', source=finding('咳血', present=('hemoptysis',)))
VTE = Field('history', '曾 DVT/PE', '曾有 DVT／PE')
MENTAL = Field('mental', '意識改變', '意識改變（本次新發；失去定向感、嗜睡、昏迷）', source=seen('請確認不是原本就有', '意識改變'))
EFFUSION = Field('effusion', '肋膜積液', '影像顯示肋膜積液')
CAP_GATE = Field('gate', '符合 CAP', '成人、已臨床診斷社區型肺炎，且非院內感染、非免疫低下')


@dataclass(frozen=True)
class Tool:
    key: str
    name: str
    purpose: str
    gates: tuple          # 全部答「是」才計算
    fields: tuple
    shown: tuple          # 要呈現的結果標題開頭（其餘為逐項計分）
    fixed: dict = field(default_factory=dict)
    engine: str = ''      # Compass 的工具代號，空白表示與 key 相同


TOOLS = {t.key: t for t in (
    Tool('wells_pe', 'Wells PE／YEARS', '診斷前機率，不是確診或排除',
         (Field('gate', '適用', '成人、疑似但尚未確診 PE，且非懷孕、未在抗凝治療中'),),
         (AGE, HR, SBP,
          Field('dvt', 'DVT 徵象', 'DVT 臨床徵象（腿腫及深靜脈壓痛）', source=seen('請確認有無深靜脈壓痛', '單側腫脹', '下肢腫脹')),
          Field('likely', 'PE 最可能', 'PE 比其他診斷更可能（臨床判斷）'),
          Field('immobile', '臥床/手術', '臥床 ≥3 日或近 4 週手術', source=seen('請確認時間', '近期手術', '久臥或長途旅行', '近期手術或長途旅行')),
          VTE, HEMOPTYSIS,
          Field('cancer', '活動癌症', '癌症治療中、近 6 個月內治療或緩和治療', source=cancer_hint),
          UNSTABLE,
          given('dd', 'D-dimer', measured('ddimer', 1000, '，×1000 換算為 ng/mL FEU'))),
         ('Wells PE', 'YEARS', '另一流程'), {'ddunit': 'feu'}, 'pe'),
    Tool('perc', 'PERC', '低機率者的排除規則，僅限低臨床機率',
         (Field('lowrisk', '低機率', '醫師判斷 PE 機率 <15%（例如 Wells <2），且為非懷孕的急診成人'),
          Field('roomair', '室內空氣', 'SpO₂ 是在室內空氣下測量')),
         (AGE, HR, SBP, SPO2, UNSTABLE,
          Field('leg', '單側腿腫', '單側腿腫', source=finding('單側腫脹')), HEMOPTYSIS,
          Field('trauma', '手術/外傷', '近 4 週需住院的手術或外傷', source=seen('請確認時間', '近期手術', '近期手術或長途旅行')),
          VTE, Field('estrogen', '雌激素', '使用外源性雌激素', source=seen('請確認是否為雌激素', '荷爾蒙使用'))),
         ('PERC',)),
    Tool('psi', 'PSI（PORT）', '肺炎預後分級，ATS/IDSA 優先於 CURB-65；不單獨決定住院', (CAP_GATE,),
         (AGE, SEX, RR, SBP, TEMP, HR, BUN, given('na', 'Na', measured('sodium')), given('glucose', 'Glucose', measured('glucose')),
          given('hct', 'Hct', measured('hct')), SPO2,
          Field('nursing', '護理之家', '護理之家住民', source=nursing_home),
          Field('neoplastic', '惡性腫瘤', '惡性腫瘤（目前活動性或一年內診斷，皮膚基底／鱗狀細胞癌除外）', source=cancer_hint),
          Field('liver', '肝病', '肝硬化或其他慢性肝病（含慢性活動性肝炎）', source=disease('肝硬化', hint_only=('B型肝炎', 'C型肝炎', '肝癌'))),
          Field('chf', '心衰竭', '充血性心衰竭', source=disease('心衰竭')),
          Field('cvd', '腦血管病', '腦血管疾病（中風或 TIA）', source=disease('中風')),
          Field('renal', '腎臟病', '慢性腎臟病', source=disease('慢性腎病', '透析')),
          MENTAL, EFFUSION,
          Field('ph', '動脈 pH', '動脈 pH（靜脈血氣勿填）', 'num',
                lambda case: (None, f"{measured('ph')(case)[1]}，未記錄動脈或靜脈" if measured('ph')(case)[1] else ''), limits=(6.5, 8)),
          Field('pao2', 'PaO₂', 'PaO₂（mmHg）', 'num', limits=(20, 700))),
         ('第一步', 'PSI 總分')),
    Tool('cap', 'CURB-65／重症 CAP 條件', '肺炎嚴重度，不是肺炎診斷', (CAP_GATE,),
         (AGE, RR, SBP, DBP, BUN, given('platelets', 'Platelet', measured('platelets')), TEMP,
          Field('confusion', '新發混亂', '新發混亂／定向力異常', source=seen('請確認是否為新發混亂', '意識改變')),
          Field('ventilation', '插管通氣', '呼吸衰竭需侵入性機械通氣'),
          Field('pressors', '升壓劑', '敗血性休克需升壓劑'),
          Field('multilobar', '多葉浸潤', '多葉肺浸潤'),
          Field('leukopenia', 'WBC<4000', '感染所致 WBC <4000/µL（非化療）', source=leukopenia),
          Field('fluids', '積極輸液', '低血壓需積極輸液'),
          Field('pf', 'P/F', 'P/F ratio（mmHg）', 'num', limits=(20, 700))),
         ('CURB-65', 'ATS')),
    Tool('heart', 'HEART', '急診疑似 ACS 的風險分層，不是確診或排除',
         (Field('applicable', '適用', '急診疑似 ACS 胸痛，且非明確 STEMI、非不穩定'),),
         (AGE, given('troponin', 'Troponin', measured('troponin')),
          Field('atherosclerosis', '動脈硬化', '已知動脈粥樣硬化疾病（MI、血管重建、缺血性中風、PAD）',
                source=disease('冠心病', hint_only=('中風',))),
          Field('history', '病史', '病史對 ACS 的懷疑程度', 'choice', options=(('0', '輕微'), ('1', '中等'), ('2', '高度'))),
          Field('ecg', 'ECG', 'ECG', 'choice', options=(('0', '正常'), ('1', '非特異再極化異常／LBBB／起搏'), ('2', '顯著 ST 偏移'))),
          Field('risks', '危險因子數', '危險因子數 0–6（血脂、菸、血壓、家族史、糖尿病、BMI>30）', 'num', risk_hint, limits=(0, 6)),
          Field('uln', 'Troponin 上限', '同一檢驗的 troponin 正常上限（ng/L）', 'num', limits=(0.000001, 1e7))),
         ('HEART',)),
    Tool('timi', 'TIMI（UA／NSTEMI）', 'UA／NSTEMI 短期事件風險，不用於一般胸痛排除',
         (Field('applicable', '適用', '已確認為 UA／NSTEMI 情境（非 STEMI）'),),
         (AGE,
          Field('risk3', '≥3 危險因子', '≥3 項冠心病危險因子（血壓、糖尿病、膽固醇、菸、家族史）', source=risk_hint),
          Field('stenosis', '狹窄≥50%', '已知冠狀動脈狹窄 ≥50%', source=disease(hint_only=('冠心病',))),
          Field('aspirin', 'Aspirin', '過去 7 天使用 aspirin'),
          Field('angina', '≥2 次心絞痛', '過去 24 小時至少 2 次心絞痛'),
          Field('st', 'ST 偏移', 'ST 偏移 ≥0.5 mm'),
          Field('marker', '標記升高', '心肌標記升高（依該檢驗上限）', source=lambda case: (None, measured('troponin')(case)[1]))),
         ('TIMI',)),
    Tool('ugib', 'Glasgow-Blatchford／AIMS65', '上消化道出血風險，內視鏡前',
         (Field('gate', '適用', '成人、疑似急性上消化道出血，尚未做內視鏡'),),
         (AGE, SEX, BUN, given('hb', 'Hb', measured('hb')), SBP, HR, given('albumin', 'Albumin', measured('albumin')),
          given('inr', 'INR', measured('inr')),
          Field('melena', '黑便', '黑便', source=finding('黑便', present=('melena',))),
          Field('syncope', '暈厥', '暈厥', source=finding('暈厥', present=('syncope',))),
          Field('liver', '肝病', '已知或有臨床、檢驗證據的急慢性肝病', source=disease('肝硬化', hint_only=('B型肝炎', 'C型肝炎', '肝癌'))),
          Field('failure', '心衰竭', '已知或有臨床、心臟超音波證據的心衰竭', source=disease('心衰竭')), MENTAL),
         ('Glasgow-Blatchford', 'AIMS65')),
    Tool('bisap', 'BISAP', '急性胰臟炎預後；單靠分數不足以預測重症',
         (Field('gate', '已診斷', '已診斷急性胰臟炎'), Field('within24', '24h 內', '以下資料皆為入院 24 小時內')),
         (AGE, BUN, Field('sirs', 'SIRS ≥2', '已確認 SIRS ≥2 項（體溫、心率、呼吸／PaCO₂、WBC）', source=sirs_hint), EFFUSION,
          Field('gcs', 'GCS', 'GCS（3–15）', 'num', limits=(3, 15))),
         ('BISAP',), engine='pancreas'),
)}

# ── 診斷 → 工具 ────────────────────────────────────────────
# (符合, 排除, 工具, 已確診時不建議的工具)
RULES = (
    (r'pulmonary (?:thrombo)?-?embol|venous thromboembol|(?-i:\bPE\b)', r'septic|\bfat\b|amniotic|\bair\b|tumou?r embol',
     ('wells_pe', 'perc'), ('wells_pe', 'perc')),
    (r'pneumonia', r'hospital[- ]acquired|post-?operative|ventilator|nosocomial|pneumocystis|organizing|eosinophilic|interstitial', ('cap', 'psi'), ()),
    (r'acute coronary|(?-i:\bACS\b)|NSTEMI|non[- ]?ST|unstable angina|myocardial (?:ischa?emia|infarction)', None, ('heart', 'timi'), ('heart',)),
    (r'upper (?:GI|gastro-?intestinal)(?: tract)? (?:bleed|ha?emorrhage)|UGIB|varice\w* (?:with )?(?:bleed|ha?emorrhage)|mallory'
     r'|(?:bleeding|ha?emorrhag\w*) (?:\w+ )?(?:peptic|gastric|duodenal)|(?:ulcer|gastritis)\w* (?:with |disease with )?(?:bleed|ha?emorrhage)',
     None, ('ugib',), ()),
    (r'pancreatitis', r'autoimmune|^\W*(?:\w+ )?chronic|pancreatitis[- ](?:associated|related)'
     r'|(?:precipitated by|complications? of|secondary to|due to|caused by).*pancreatitis', ('bisap',), ()),
)
PURE_STEMI = re.compile(r'(?<!N)STEMI|(?<!non-)(?<!non )ST[- ](?:segment )?elevation', re.I)
OTHER_ACS = re.compile(r'NSTEMI|non[- ]?ST|unstable angina|acute coronary|(?-i:\bACS\b)', re.I)


def recommend(sections: dict) -> dict:
    """{tool key: [diagnoses]} in TOOLS order. Empty when nothing in the table matches."""
    found, blocked = {}, set()
    for item in sections['main_differential'] + sections['must_not_miss']:
        name = item['english_diagnosis']
        for pattern, exclude, tools, not_if_confirmed in RULES:
            if not re.search(pattern, name, re.I) or (exclude and re.search(exclude, name, re.I)):
                continue
            if 'heart' in tools and PURE_STEMI.search(name) and not OTHER_ACS.search(name):
                continue
            if item['certainty'] == 'confirmed':
                blocked.update(not_if_confirmed)
            for tool in tools:
                names = found.setdefault(tool, [])
                if name not in names:
                    names.append(name)
    return {key: found[key] for key in TOOLS if key in found and key not in blocked}


def bridge(request, run=subprocess.run):
    """One call into Compass. Raises CompassError with a reason the user can read."""
    try:
        done = run(['node', str(Path(__file__).with_name('compass_bridge.mjs'))], text=True, capture_output=True, timeout=10,
                   input=json.dumps(request), env={**os.environ, 'COMPASS_DIST': str(COMPASS / 'dist')})
    except (OSError, subprocess.TimeoutExpired):
        raise CompassError('Clinical Compass 沒有回應，未計算。') from None
    if done.returncode:
        raise CompassError('Clinical Compass 未計算：' + (done.stderr.strip()[:300] or '未知錯誤'))
    try:
        return json.loads(done.stdout)
    except ValueError:
        raise CompassError('Clinical Compass 回傳格式不符，未採用結果。') from None


# ── 一次計算 ───────────────────────────────────────────────

class Draft:
    """One tool's answers: prefilled from the intake, then completed by the clinician."""

    def __init__(self, tool, case, diagnoses):
        self.tool, self.diagnoses = tool if isinstance(tool, Tool) else TOOLS[tool], list(diagnoses)
        self.values, self.sources, self.hints = {}, {}, {}
        for f in self.tool.gates + self.tool.fields:
            value, note = f.source(case)
            if value is None:
                self.hints[f.key] = note
            else:
                self.values[f.key], self.sources[f.key] = value, note

    def field(self, key):
        return next(f for f in self.tool.gates + self.tool.fields if f.key == key)

    def cycle(self, key):
        """未知 → 是 → 否 → 未知；check 只有未勾 ↔ 勾選"""
        kind = self.field(key).kind
        if kind not in ('yn', 'check'):
            raise CompassError('此欄不是是非題')
        self._set(key, {None: 'yes', 'yes': 'no' if kind == 'yn' else None, 'no': None}[self.values.get(key)])

    def choose(self, key, value):
        if value is not None and value not in dict(self.field(key).options):
            raise CompassError('無效選項')
        self._set(key, value)

    def number(self, key, text):
        f = self.field(key)
        if f.kind != 'num':
            raise CompassError('此欄請回問診修改')
        text = (text or '').strip()
        if not text:
            return self._set(key, None)
        try:
            value = float(text)
        except ValueError:
            raise CompassError(f'{f.short} 請輸入數字') from None
        low, high = f.limits
        if not low <= value <= high or (key in ('risks', 'gcs') and value != int(value)):
            raise CompassError(f"{f.short} 請輸入 {low:g}–{high:g}{' 的整數' if key in ('risks', 'gcs') else ''}")
        self._set(key, value)

    def _set(self, key, value):
        if value is None:
            self.values.pop(key, None)
            self.sources.pop(key, None)
        else:
            self.values[key], self.sources[key] = value, '手動填寫'

    def text(self, f):
        value = self.values.get(f.key)
        if value is None:
            return '未知'
        if f.kind == 'intake' and f.key == 'sex':
            return {'male': '男性', 'female': '女性'}[value]
        return dict(f.options).get(value) or YN.get(value) or f'{value:.10g}' + (' ' + f.unit if f.unit else '')

    def missing(self):
        return [f.short for f in self.tool.fields if f.key not in self.values and f.kind != 'check']

    def calculate(self, run=subprocess.run):
        unmet = [f.label for f in self.tool.gates if self.values.get(f.key) != 'yes']
        if unmet:
            raise CompassError('未確認適用條件，未計算：' + '；'.join(unmet))
        if self.values.get('age', 18) < 18:
            raise CompassError('這些工具只適用成人，未計算。')
        values = {**self.tool.fixed, **{k: v for k, v in self.values.items() if k != 'gate'}}
        result = bridge({'tool': self.tool.engine or self.tool.key, 'values': values}, run)
        try:
            shown = [s for s in result['steps'] if s['title'].startswith(self.tool.shown)]
        except (KeyError, TypeError):
            shown = []
        if not shown:
            raise CompassError('Clinical Compass 回傳格式不符，未採用結果。')
        return self.report(shown, result.get('warnings') or [])

    def report(self, shown, warnings):
        used = [f'{f.short} {self.text(f)}' for f in self.tool.fields if f.key in self.values]
        lines = [f'【{self.tool.name}】{self.tool.purpose}', '對應診斷：' + ('；'.join(self.diagnoses) or '自行選用')]
        lines += [f"▸ {s['title']}：{s['value']}" + (f"\n  {s['detail']}" if s['detail'] else '') for s in shown]
        lines += ['採用資料：' + ('、'.join(used) or '無'), '未填（未當作否或正常）：' + ('、'.join(self.missing()) or '無')]
        lines += ['提醒：' + w for w in warnings]
        return '\n'.join(lines + ['來源：Clinical Compass ' + version()])


def version():
    """Site version and commit, so a saved result can be traced to the formulas used."""
    try:
        label = json.loads((COMPASS / 'roadmap.json').read_text(encoding='utf-8'))['current'].split('：')[0]
        commit = subprocess.run(['git', '-C', str(COMPASS), 'rev-parse', '--short', 'HEAD'], text=True,
                                capture_output=True, timeout=5, check=True).stdout.strip()
        return f'{label}（{commit}）'
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return '（版本不明）'
