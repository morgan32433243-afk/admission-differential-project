"""Synthetic-case abdominal pain intake; no diagnosis or external services."""
from dataclasses import dataclass, field
import math

SECTIONS = [
    ("location", "L｜位置", ["右上腹", "上腹", "左上腹", "右側腹", "臍周", "左側腹", "右下腹", "下腹", "左下腹", "瀰漫性", "其他"]),
    ("quality", "Q｜性質", ["絞痛", "悶痛", "刺痛", "灼熱", "壓迫感", "其他"]),
    ("onset", "O｜起始方式", ["突發", "逐漸發作", "不確定"]),
    ("course", "Q｜時間與病程", ["持續", "間歇", "反覆發作", "不確定"]),
    ("precipitating", "P｜誘發因素", ["進食後發作", "活動後發作", "外傷後發作", "其他"]),
    ("exacerbating", "E｜加重因素", ["進食加劇", "活動加劇", "咳嗽加劇", "按壓加劇", "其他"]),
    ("relieving", "R｜緩解因素", ["休息緩解", "排便緩解", "姿勢改變緩解", "藥物緩解", "其他"]),
    ("radiation", "補充｜疼痛放射", ["背部", "右肩", "鼠蹊部", "無放射", "其他"]),
    ("associated", "A｜伴隨症狀", ["發燒", "噁心", "嘔吐", "腹瀉", "便秘", "血便", "黑便", "黃疸", "排尿症狀", "其他"]),
    ("pmh_chronic", "疾病史｜慢性病", ["高血壓", "糖尿病", "高血脂", "冠心病", "心衰竭", "心房顫動", "中風", "慢性腎病", "透析", "肝硬化",
                                      "B型肝炎", "C型肝炎", "COPD", "氣喘", "失智", "帕金森氏症", "痛風", "甲狀腺疾病", "攝護腺肥大", "骨質疏鬆"]),
    ("pmh_cancer", "疾病史｜癌症", ["肝癌", "大腸直腸癌", "肺癌", "乳癌", "胃癌", "胰臟癌", "攝護腺癌", "頭頸癌", "血液腫瘤", "其他癌症"]),
    ("history", "相關病史", ["腹部手術", "膽結石", "肝膽疾病", "腸胃疾病", "其他"]),
    ("exam", "理學檢查", ["腹部壓痛", "反彈痛", "腹部僵硬", "其他"]),
    ("associated_no", "明確否認：伴隨症狀", ["發燒", "噁心", "嘔吐", "腹瀉", "便秘", "血便", "黑便", "黃疸", "排尿症狀"]),
    ("history_no", "明確否認：相關病史", ["腹部手術", "膽結石", "肝膽疾病", "腸胃疾病"]),
    ("exam_no", "明確沒有：檢查結果", ["腹部壓痛", "反彈痛", "腹部僵硬"]),
]

MEASURES = {
    'age':('年齡','歲'), 'sbp':('收縮壓','mmHg'), 'dbp':('舒張壓','mmHg'), 'hr':('心率','次/min'), 'rr':('呼吸頻率','次/min'),
    'temperature':('體溫','°C'), 'spo2':('SpO₂','%'),
    # 抽血：2026-12-15 使用者確認項目（刪除 CK-MB）及分組順序；順序即摘要順序。
    # 血球：使用者 2026-12-15 指定項目與順序；Band 依使用者要求加回（接在 Neutrophil 後）
    'wbc':('WBC','×10³/µL'), 'rbc':('RBC','×10⁶/µL'), 'hb':('Hb','g/dL'), 'hct':('Hct','%'),
    'mcv':('MCV','fL'), 'mch':('MCH','pg'), 'mchc':('MCHC','g/dL'), 'platelets':('Platelet','×10³/µL'),
    'neutrophil':('Neutrophil','%'), 'band':('Band','%'), 'lymphocyte':('Lymphocyte','%'), 'monocyte':('Monocyte','%'),
    'eosinophil':('Eosinophil','%'), 'basophil':('Basophil','%'),
    'crp':('CRP','mg/dL'), 'procalcitonin':('Procalcitonin','ng/mL'),
    'bun':('BUN','mg/dL'), 'creatinine':('Creatinine','mg/dL'),
    'ast':('AST','U/L'), 'alt':('ALT','U/L'), 'albumin':('Albumin','g/dL'), 'glucose':('Glucose','mg/dL'),
    'sodium':('Na','mmol/L'), 'potassium':('K','mmol/L'), 'chloride':('Cl','mmol/L'),
    'calcium':('Ca','mg/dL'), 'magnesium':('Mg','mg/dL'), 'phosphate':('P','mg/dL'),
    'ph':('pH','—'), 'pco2':('pCO₂','mmHg'), 'hco3':('HCO₃⁻','mmol/L'), 'lactate':('Lactate','mmol/L'),
    'bilirubin':('總 bilirubin','mg/dL'), 'direct_bilirubin':('Direct bilirubin','mg/dL'), 'alp':('ALP','U/L'), 'ggt':('γ-GT','U/L'),
    'lipase':('Lipase','U/L'), 'amylase':('Amylase','U/L'),
    'troponin':('Troponin I／hs-Troponin','ng/L'), 'ck':('CK','U/L'), 'ntprobnp':('NT-proBNP','pg/mL'),
    'pt':('PT','sec'), 'inr':('INR','ratio'), 'aptt':('aPTT','sec'), 'ddimer':('D-dimer','µg/mL FEU'),
    'urine_wbc':('尿 WBC','/HPF'), 'urine_rbc':('尿 RBC','/HPF'),
    'ammonia':('Ammonia','µg/dL'),
    'bhb':('β-hydroxybutyrate','mmol/L'), 'tsh':('TSH','µIU/mL'),
    'uric_acid':('Uric acid','mg/dL'), 'ldh':('LDH','U/L'),
}
# 陰陽性檢驗：點選切換 未驗 → 陽性 → 陰性 → 未驗
QUALITATIVE = {'nitrite': '尿 Nitrite', 'urine_ketone': '尿 Ketone', 'pregnancy': '驗孕'}
# 快篩（2026-12-15 使用者要求加入；項目為 Claude 預設，待使用者確認）
RAPID_TESTS = {'flu_a': 'Influenza A', 'flu_b': 'Influenza B', 'covid': 'COVID-19', 'rsv': 'RSV',
               'dengue_ns1': 'Dengue NS1', 'pneumococcal_ag': '尿液肺炎鏈球菌抗原', 'legionella_ag': '尿液退伍軍人菌抗原'}
# 微生物培養：預設未送（摘要不列）。value: (英文名, 陽性時提示, 已送時提示)
CULTURES = {
    'blood_culture': ('Blood culture', '菌種（必填）', None),
    'urine_culture': ('Urine culture', '菌種（必填）', None),
    'sputum_culture': ('Sputum culture', '菌種（必填）', None),
    'other_culture': ('Other culture', '檢體及菌種（必填）', '檢體（必填）'),
}
CULTURE_STATES = {'not_sent': '未送', 'pending': '已送待報告', 'negative': '陰性', 'positive': '陽性'}

# 慢性病／癌症治療快速選項（2026-12-15 使用者確認草稿）；每項另有「自填」。
_CANCER_COMMON = ["s/p operation", "Under C/T", "s/p C/T", "R/T", "Target therapy", "Immunotherapy", "Hormone therapy",
                  "Palliative care", "Hospice care", "Remission", "Recurrence", "Metastasis"]
TREATMENTS = {
    "高血壓": ["Under medication", "Lifestyle control", "Poor compliance"],
    "糖尿病": ["Diet control", "OHA", "Insulin", "GLP-1 RA", "Poor control"],
    "高血脂": ["Statin", "Non-statin therapy", "Diet control"],
    "冠心病": ["Medical treatment", "s/p PCI", "s/p CABG", "On DAPT"],
    "心衰竭": ["GDMT", "s/p ICD", "s/p CRT", "Diuretics"],
    "心房顫動": ["Anticoagulant (DOAC)", "Anticoagulant (warfarin)", "Rate control", "Rhythm control", "s/p ablation", "No anticoagulation"],
    "中風": ["Antiplatelet", "Anticoagulant", "s/p thrombolysis", "s/p thrombectomy", "With residual deficit"],
    "慢性腎病": ["Conservative treatment", "Pre-dialysis care"],
    "透析": ["HD", "PD", "Permcath", "AV fistula", "AV graft"],
    "肝硬化": ["Diuretics", "s/p EVL", "Beta-blocker", "s/p TIPS", "Listed for transplant"],
    "B型肝炎": ["Antiviral therapy", "No treatment (carrier)"],
    "C型肝炎": ["s/p DAA (SVR)", "Under DAA", "No treatment"],
    "COPD": ["Inhaler (LAMA/LABA)", "Inhaler + ICS", "Home oxygen", "Home NIV"],
    "氣喘": ["Controller inhaler", "Reliever only", "Biologics"],
    "失智": ["Under medication", "Bedridden", "Nursing home resident"],
    "帕金森氏症": ["Under medication", "s/p DBS"],
    "痛風": ["Urate-lowering therapy", "Colchicine prophylaxis", "No regular medication"],
    "甲狀腺疾病": ["Levothyroxine", "Antithyroid drug", "s/p RAI", "s/p thyroidectomy"],
    "攝護腺肥大": ["Alpha-blocker", "5-ARI", "s/p TURP", "Foley catheter"],
    "骨質疏鬆": ["Bisphosphonate", "Denosumab", "Teriparatide", "Calcium + vitamin D"],
}
_CANCER_EXTRA = {"肝癌": ["s/p TACE", "s/p RFA"], "攝護腺癌": ["ADT"], "血液腫瘤": ["s/p HSCT"]}
for _cancer in ["肝癌", "大腸直腸癌", "肺癌", "乳癌", "胃癌", "胰臟癌", "攝護腺癌", "頭頸癌", "血液腫瘤", "其他癌症"]:
    TREATMENTS[_cancer] = _CANCER_COMMON + _CANCER_EXTRA.get(_cancer, [])
PMH_KEYS = ('pmh_chronic', 'pmh_cancer')

# 預設為「無」；使用者點選後輸入內容才改為「有」。
DEFAULT_NONE = {'surgery': '手術史', 'medication': '用藥', 'allergy': '過敏'}

# 個人病史 ABC + Substance use，預設 denied（同手術／用藥／過敏）。value: (選項, 需補充時的提示, 補充是否必填)
SOCIAL = {
    'alcohol': ('Alcohol', [('denied', None, False), ('social drinking', None, False), ('regular drinking', None, False),
                            ('heavy drinking', '量（選填，例如 每天 1 瓶米酒）', False), ('quit', '戒幾年（例如 5）', True)]),
    'betel': ('Betel nut', [('denied', None, False), ('current chewing', '量（選填）', False), ('quit', '戒幾年（例如 5）', True)]),
    'cigarette': ('Cigarette', [('denied', None, False), ('current smoker', '量（選填，例如 1 PPD × 30 years）', False),
                                ('quit', '戒幾年（例如 5）', True)]),
    'substance': ('Substance use', [('denied', None, False), ('current use', '物質種類（必填）', True),
                                    ('quit', '物質及戒幾年（例如 amphetamine, 3）', True)]),
}
SOCIAL_OTHER = ('other', '內容（必填）', True)
# TOCC：同 ABC 預設 denied（使用者 2026-12-15）。Occupation 在介面上是按鈕，點開輸入職業（存成 other）。
TOCC = {
    'travel': ('Travel', [('denied', None, False), ('domestic travel', '地點、時間（選填）', False),
                          ('overseas travel', '國家、時間（必填）', True)]),
    'occupation': ('Occupation', [('denied', None, False)]),
    'contact': ('Contact', [('denied', None, False), ('sick contact', '對象、症狀（選填）', False),
                            ('animal contact', '動物種類（選填）', False), ('TB contact', None, False)]),
    'cluster': ('Cluster', [('denied', None, False), ('family cluster', '症狀（選填）', False),
                            ('workplace/school cluster', '症狀（選填）', False)]),
}
HISTORY_FIELDS = {**SOCIAL, **TOCC}

def social_text(choice, detail):
    """quit + 數字 → quit for N years；其他補充放括號；other 直接用輸入內容。"""
    detail = (detail or '').strip()
    if choice == 'other':
        return detail
    if choice == 'quit' and detail:
        return f'quit for {detail} years' if detail.replace('.', '', 1).isdigit() else f'quit ({detail})'
    return f'{choice} ({detail})' if detail else choice

def _complaints():
    # complaints.py 匯入本檔的 SECTIONS；延遲匯入避免循環。
    import complaints
    return complaints

# 舊腹痛相關病史與共用疾病史重疊：相關病史標「無」但共用疾病史有勾 → 列入需確認。
PMH_OVERLAP = {'肝膽疾病': ['肝硬化', 'B型肝炎', 'C型肝炎', '肝癌'], '腸胃疾病': ['胃癌', '大腸直腸癌']}
# 主訴模組的用藥問題標「無」，但疾病史治療選了同類藥 → 需確認。
DRUG_OVERLAP = {'抗凝血劑': ['Anticoagulant (DOAC)', 'Anticoagulant (warfarin)', 'Anticoagulant'],
                '抗血小板藥': ['Antiplatelet', 'On DAPT']}

def compact(lines):
    """摘要只列已填項目（使用者 2026-12-15）：刪除未知／未勾選行與空的區段標題；已選主訴但未填答時註明。"""
    kept = [x for x in lines if '：未知／未' not in x and not x.endswith('：未勾選')]
    out = []
    for i, line in enumerate(kept):
        following = kept[i + 1] if i + 1 < len(kept) else '【'
        if line.startswith('【') and following.startswith('【'):
            continue
        out.append(line)
        if line.startswith('〔') and (following.startswith('〔') or following.startswith('【')):
            out.append('尚未填答（均為未知）')
    return out

@dataclass
class Intake:
    selections: dict = field(default_factory=dict)
    values: dict = field(default_factory=dict)
    measurements: dict = field(default_factory=dict)
    demographics: dict = field(default_factory=dict)
    social: dict = field(default_factory=dict)
    treatments: dict = field(default_factory=dict)
    qualitative: dict = field(default_factory=dict)
    cultures: dict = field(default_factory=dict)
    # 主訴（依點選順序）。預設腹痛：沿用舊「腹痛測試／腹痛總覽測試」行為；「新病人」入口會清空。
    complaints: list = field(default_factory=lambda: ['abdominal_pain'])

    def set_complaints(self, keys):
        c = _complaints()
        if any(k not in c.COMPLAINTS for k in keys) or len(set(keys)) != len(keys):
            raise ValueError('無效主訴')
        # 取消主訴不刪答案：重新勾回時資料仍在；摘要只列目前主訴。
        self.complaints = list(keys)

    def section_def(self, key):
        """回傳 (title, options, type)；支援舊 SECTIONS 與主訴模組（含三態的 _no 夥伴）。"""
        legacy = next((s for s in SECTIONS if s[0] == key), None)
        if legacy:
            _, section = _complaints().find_section(key)
            return legacy[1], legacy[2], section['type'] if section else 'multi'
        base = key[:-3] if key.endswith('_no') else key
        _, section = _complaints().find_section(base)
        if not section or (base != key and section['type'] != 'tristate'):
            return None
        options = section['options']
        if base != key:
            options = [o for o in options if o not in _complaints().NOT_NEGATABLE]
        return section['title'], options, section['type']

    def toggle_option(self, key, option):
        """multi／single：點選切換。single 只保留一項；腹痛「無放射」與其他放射互斥。"""
        title, options, kind = self.section_def(key) or (None, [], None)
        if option not in options or kind == 'tristate':
            raise ValueError('無效選項')
        yes = list(self.selections.get(key, []))
        if option in yes:
            yes.remove(option)
        elif kind == 'single' or (key == 'radiation' and option == '無放射'):
            yes = [option]
        else:
            if key == 'radiation' and '無放射' in yes:
                yes.remove('無放射')
            yes.append(option)
        self.set_selection(key, yes)

    def tristate(self, key, option):
        if option in self.selections.get(key, []):
            return '有'
        if option in self.selections.get(key + '_no', []):
            return '無'
        return '未知'

    def cycle_tristate(self, key, option):
        """未知 → 有 → 無 → 未知；「其他／不確定」只有 未知 ↔ 有。"""
        definition = self.section_def(key)
        if not definition or definition[2] != 'tristate' or option not in definition[1]:
            raise ValueError('無效選項')
        yes = list(self.selections.get(key, []))
        no = list(self.selections.get(key + '_no', []))
        if option in yes:
            yes.remove(option)
            if option not in _complaints().NOT_NEGATABLE:
                no.append(option)
        elif option in no:
            no.remove(option)
        else:
            yes.append(option)
        self.selections[key], self.selections[key + '_no'] = yes, no

    def answered(self, complaint):
        """該主訴已填的區段數＋補充欄數（用於介面顯示與已取消主訴的保留提示）。"""
        c = _complaints()
        n = sum(1 for s in c.sections(complaint)
                if self.selections.get(s['key']) or self.selections.get(s['key'] + '_no'))
        return n + sum(1 for k, _ in c.notes_fields(complaint) if k != 'other' and self.values.get(k))

    def conflicts(self):
        """可能矛盾：只提示，不自動改資料。"""
        c, out = _complaints(), []
        marks = {}
        for complaint in self.complaints:
            for s in c.sections(complaint):
                for o in self.selections.get(s['key'], []):
                    marks.setdefault(o, set()).add('有')
                for o in self.selections.get(s['key'] + '_no', []):
                    marks.setdefault(o, set()).add('無')
                    parts = {p.strip() for p in o.replace('或', '、').split('、')}
                    for other in self.complaints:
                        if other != complaint and parts & set(c.COMPLAINT_TERMS.get(other, [])):
                            out.append(f"已選主訴「{c.COMPLAINTS[other]['label']}」，但{c.COMPLAINTS[complaint]['label']}的「{o}」標為無")
        out += [f'「{o}」在不同主訴中同時標為有與無' for o, v in marks.items() if v == {'有', '無'} and o not in c.NOT_NEGATABLE]
        if 'abdominal_pain' in self.complaints:
            denied = self.selections.get('history_no', [])
            for item, diseases in PMH_OVERLAP.items():
                hit = [d for d in diseases if d in self.selected_diseases()]
                if item in denied and hit:
                    out.append(f"相關病史「{item}」標為無，但疾病史勾選了 {'、'.join(hit)}")
            if '腹部手術' in denied and self.values.get('surgery') not in (None, '', '無'):
                out.append('相關病史「腹部手術」標為無，但手術史有填寫；請確認手術部位')
            if '腹部手術' in self.selections.get('history', []) and self.values.get('surgery') == '無':
                out.append('相關病史「腹部手術」標為有，但手術史標為無；請確認')
        treatments = {o for r in self.treatments.values() for o in r['options']}
        for complaint in self.complaints:
            for s in c.sections(complaint):
                for item, drugs in DRUG_OVERLAP.items():
                    if item in self.selections.get(s['key'] + '_no', []) and treatments & set(drugs):
                        out.append(f"「{item}」標為無，但疾病史治療有 {'、'.join(sorted(treatments & set(drugs)))}")
        return list(dict.fromkeys(out))

    def set_culture(self, key, state, detail=''):
        if key not in CULTURES or state not in CULTURE_STATES:
            raise ValueError('無效培養結果')
        detail = (detail or '').strip()
        _, positive_prompt, pending_prompt = CULTURES[key]
        if state == 'not_sent':
            self.cultures.pop(key, None)
            return
        need = positive_prompt if state == 'positive' else pending_prompt if state in ('pending', 'negative') else None
        if need and not detail:
            raise ValueError(f'{CULTURES[key][0]}：{need}')
        self.cultures[key] = {'state': state, 'detail': detail}

    def culture_line(self, key):
        record = self.cultures.get(key)
        state = record['state'] if record else 'not_sent'
        text = {'not_sent': 'not sent', 'pending': 'pending', 'negative': 'no growth', 'positive': 'positive'}[state]
        if record and record['detail']:
            text += f" ({record['detail']})"
        return f'{CULTURES[key][0]}: {text}'

    def set_qualitative(self, key, result):
        if key not in {**QUALITATIVE, **RAPID_TESTS} or result not in ('陽性', '陰性', None):
            raise ValueError('無效檢驗結果')
        if result is None:
            self.qualitative.pop(key, None)
        else:
            self.qualitative[key] = result

    def selected_diseases(self):
        return [d for key in PMH_KEYS for d in self.selections.get(key, [])]

    def set_treatment(self, disease, options, detail=''):
        if disease not in self.selected_diseases():
            raise ValueError(f'請先勾選「{disease}」')
        if not set(options).issubset(TREATMENTS[disease]):
            raise ValueError('無效治療選項')
        detail = (detail or '').strip()
        if options or detail:
            self.treatments[disease] = {'options': [o for o in TREATMENTS[disease] if o in options], 'detail': detail}
        else:
            self.treatments.pop(disease, None)

    def treatment_text(self, disease):
        record = self.treatments.get(disease)
        if not record:
            return ''
        return '、'.join(record['options'] + ([record['detail']] if record['detail'] else []))

    def disease_with_treatment(self, disease):
        text = self.treatment_text(disease)
        return f'{disease}（{text}）' if text else disease

    def set_social(self, key, choice, detail=''):
        if key not in HISTORY_FIELDS:
            raise ValueError('無效欄位')
        options = {o[0]: o for o in HISTORY_FIELDS[key][1] + [SOCIAL_OTHER]}
        if choice == 'unknown':
            self.social.pop(key, None)
            return
        if choice not in options:
            raise ValueError('無效選項')
        if options[choice][2] and not (detail or '').strip():
            raise ValueError(f'{HISTORY_FIELDS[key][0]}：{options[choice][1]}')
        self.social[key] = {'choice': choice, 'detail': (detail or '').strip()}

    def social_line(self, key):
        record = self.social.get(key)
        text = social_text(record['choice'], record['detail']) if record else '未知／未詢問'
        return f'{HISTORY_FIELDS[key][0]}: {text}'

    def set_sex(self, value):
        if value not in ('男性', '女性'):
            raise ValueError('無效選項')
        self.demographics['sex'] = value

    def set_selection(self, key, values):
        section = self.section_def(key)
        if not section or not set(values).issubset(section[1]):
            raise ValueError("無效選項")
        if "無放射" in values and len(values) > 1:
            raise ValueError("無放射不能與其他放射位置同時選擇")
        partner = key[:-3] if key.endswith('_no') else key + '_no'
        conflicts = set(values) & set(self.selections.get(partner, []))
        if conflicts:
            names = '、'.join(v for v in values if v in conflicts)
            raise ValueError(f'「{names}」已在另一頁選為相反答案；請先到另一頁取消該項，再回來選擇。')
        self.selections[key] = list(values)
        if key in PMH_KEYS:
            selected = set(self.selected_diseases())
            self.treatments = {d: t for d, t in self.treatments.items() if d in selected}

    def set_measurements(self, values):
        if not set(values).issubset(MEASURES):
            raise ValueError('無效數值欄位')
        clean = {}
        for key, raw in values.items():
            raw = raw.strip()
            if not raw:
                clean[key] = None
                continue
            try:
                n = float(raw)
            except ValueError:
                raise ValueError(f'{MEASURES[key][0]} 請輸入數字') from None
            if not math.isfinite(n) or n < 0:
                raise ValueError(f'{MEASURES[key][0]} 請輸入非負有限數字')
            clean[key] = {'value':n, 'unit':MEASURES[key][1]}
        self.measurements.update(clean)

    def set_values(self, values):
        allowed = {"pain", "duration", "vitals", "labs", "other", "disease_history", "surgery", "medication", "allergy", "personal_history", "exam_notes", "imaging"} | _complaints().free_text_keys()
        if not set(values).issubset(allowed):
            raise ValueError("無效欄位")
        pain = values.get("pain", "").strip()
        if pain:
            try:
                n = float(pain)
            except ValueError:
                raise ValueError("疼痛分數請填 0–10 的數字") from None
            if not 0 <= n <= 10:
                raise ValueError("疼痛分數請填 0–10 的數字")
        self.values.update({k: v.strip() for k, v in values.items()})

    def summary(self):
        c = _complaints()
        labels = '、'.join(c.COMPLAINTS[k]['label'] for k in self.complaints) or '未選'
        lines = ["【基本資料與主訴】", f"主訴：{labels}（虛構案例）"]
        def measure(keys):
            for key in keys:
                record = self.measurements.get(key)
                if record:
                    unit = '' if record['unit'] in ('—', 'ratio') else ' ' + record['unit']
                    lines.append(f"- {MEASURES[key][0]}：{record['value']:g}{unit}")
        def value(key, label):
            lines.append(f"{label}：{self.values.get(key) or '未知／未提供'}")
        def section(key):
            title = self.section_def(key)[0]
            yes = self.selections.get(key, [])
            no = self.selections.get(key + '_no', [])
            lines.append(f"{title}：{'、'.join(yes) if yes else '未知／未詢問'}")
            if no:
                default = ('明確沒有｜' if key.endswith('exam') else '明確否認｜') + title
                negative_title = next((t for k, t, _ in SECTIONS if k == key + '_no'), default)
                lines.append(f"{negative_title}：{'、'.join(no)}")
        measure(['age'])
        lines.append("性別（病史記錄）：" + self.demographics.get('sex', '未選'))
        lines.append("【Present illness】")
        if not self.complaints:
            lines.append('主訴未選；Present illness 未知')
        shown_sections, shown_fields = set(), set()
        for complaint in self.complaints:
            lines.append(f"〔{c.COMPLAINTS[complaint]['label']}〕")
            shared = False
            for s in c.sections(complaint):
                if s['key'] in shown_sections:
                    shared = True
                else:
                    section(s['key'])
                    shown_sections.add(s['key'])
            if shared:
                lines.append('共用問診見前述相關主訴。')
            for key, label in c.notes_fields(complaint):
                if key == 'pain':
                    label = 'Q｜疼痛程度（0–10）'
                elif key == 'duration':
                    label = '發作時間／病程'
                if key != 'other' and key not in shown_fields:
                    value(key, label)
                    shown_fields.add(key)
        value('other', '其他補充及明確陰性')
        lines.append('【疾病史】')
        for key in ('pmh_chronic', 'pmh_cancer'):
            _, title, _ = next(s for s in SECTIONS if s[0] == key)
            chosen = [self.disease_with_treatment(d) for d in self.selections.get(key, [])]
            lines.append(f"{title}：{'、'.join(chosen) if chosen else '未勾選'}")
        value('disease_history', '其他疾病／癌症細節')
        abdominal = 'abdominal_pain' in self.complaints
        for key, label in DEFAULT_NONE.items():
            detail = self.values.get(key)
            if not detail and key == 'surgery' and abdominal and '腹部手術' in self.selections.get('history', []):
                detail = '有腹部手術（細節未填）'
            lines.append(f"{label}：{detail or '未知／未詢問'}")
        lines.append('【個人病史】')
        lines.extend(self.social_line(key) for key in SOCIAL)
        value('personal_history', '其他個人病史及生活習慣')
        lines.append('【TOCC】')
        lines.extend(self.social_line(key) for key in TOCC)
        lines.append('【理學檢查與生命徵象】')
        value('exam_notes', '理學檢查補充')
        measure(['sbp', 'dbp', 'hr', 'rr', 'temperature', 'spo2'])
        value('vitals', '生命徵象補充')
        lines.append('【抽血與其他檢驗】')
        measure([k for k in MEASURES if k not in ('age', 'sbp', 'dbp', 'hr', 'rr', 'temperature', 'spo2')])
        lines.extend(f'- {label}：{self.qualitative[key]}' for key, label in QUALITATIVE.items() if key in self.qualitative)
        value('labs', '檢驗／影像及時間（原補充欄）')
        lines.append('【快篩】')
        rapid = [f'- {label}：{self.qualitative[key]}' for key, label in RAPID_TESTS.items() if key in self.qualitative]
        lines.extend(rapid or ['快篩：未知／未驗'])
        lines.append('【微生物培養】')
        lines.extend(self.culture_line(k) for k in CULTURES if k in self.cultures)
        if not self.cultures:
            lines.append('微生物培養：未知／未送')
        lines.append('【影像與其他檢查】')
        value('imaging', '影像、心電圖等：種類、時間及結果')
        uncovered = list(dict.fromkeys(t for k in self.complaints for t in c.UNCOVERED_TESTS.get(k, [])))
        if uncovered:
            lines.append('【本工具未設欄位的檢查】')
            lines.append(f"{'、'.join(uncovered)}：無結構化欄位，結果未知（已做請寫在影像與其他檢查）；不代表未做或正常")
        conflicts = self.conflicts()
        if conflicts:
            lines.append('【需確認：可能矛盾】')
            lines.extend('- ' + x for x in conflicts)
        return '\n'.join(compact(lines) + ['只列已填項目；未列出者為未知／未詢問，不能視為陰性。'])
