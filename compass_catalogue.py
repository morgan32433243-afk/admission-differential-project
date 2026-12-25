"""All Clinical Compass tools, read from Compass itself, plus which diagnoses suggest them.

compass.TOOLS holds the eight tools with a hand-made form (extra gates, intake findings and
history carried over). Every other tool gets its form straight from Compass: nothing is
retyped here, so a new or changed Compass tool shows up without editing this project.
"""
from __future__ import annotations

import re

import compass
import compass_history as history
from compass import Field, Tool, measured

GROUPS = {'cardio-tools': '心臟血管', 'chest-tools': '胸腔與血栓', 'endo-tools': '內分泌與代謝', 'gi-tools': '消化與肝膽',
          'heme-tools': '血液與腫瘤', 'icu-tools': '感染與重症', 'neuro-tools': '風濕、神經與老年', 'renal-tools': '腎臟與電解質'}
CUSTOM = {t.engine or t.key: key for key, t in compass.TOOLS.items() if key != 'bisap'}  # 胰臟炎完整版另外保留

# 只有題目名稱與單位都完全相同才帶入。治療前、糞便、肋膜液、最高得分值、核心體溫等題目不在表內，保持未填。
_CELLS = ('×10³/µL', '×10⁹/L')
SAME = {(label, unit): key for key, labels, units in (
    ('age', ('年齡', '年齡（整歲）'), ('歲',)), ('sbp', ('收縮壓',), ('mmHg',)), ('dbp', ('舒張壓',), ('mmHg',)),
    ('hr', ('心率', '心率（整數）'), ('/min',)), ('rr', ('呼吸頻率',), ('/min',)), ('temperature', ('體溫',), ('°C',)),
    ('spo2', ('SpO₂', 'SpO₂（整數）', '氧飽和度'), ('%',)), ('wbc', ('WBC',), _CELLS), ('platelets', ('血小板',), _CELLS),
    ('hb', ('Hemoglobin',), ('g/dL',)), ('hct', ('Hematocrit', '血液 Hct'), ('%',)), ('mcv', ('MCV',), ('fL',)),
    ('bun', ('BUN', 'BUN（非urea）', '血液尿素氮 BUN'), ('mg/dL',)),
    ('creatinine', ('Creatinine', 'Serum creatinine', '血清 Creatinine', '血清 creatinine', '目前 Creatinine'), ('mg/dL',)),
    ('albumin', ('Albumin', '血清 Albumin'), ('g/dL',)), ('ast', ('AST',), ('U/L',)), ('alt', ('ALT',), ('U/L',)), ('alp', ('ALP',), ('U/L',)),
    ('ldh', ('LDH', '血清 LDH'), ('U/L',)), ('bilirubin', ('Total bilirubin', '總 Bilirubin', '總Bilirubin'), ('mg/dL',)),
    ('inr', ('INR', 'PT-INR'), ('', '比值')), ('crp', ('CRP',), ('mg/dL',)), ('tsh', ('TSH',), ('mIU/L',)),
    ('bhb', ('直接β-hydroxybutyrate（β-OHB）',), ('mmol/L',)), ('hco3', ('HCO₃⁻',), ('mmol/L',)),
    ('sodium', ('實測Na（非校正值）', 'Na', 'Na⁺', '血鈉', '血清 Na', '實測血清 Na', '目前 Na'), ('mmol/L',)),
    ('potassium', ('K', '血鉀', '血清 K'), ('mmol/L', 'mEq/L')), ('chloride', ('Cl⁻',), ('mmol/L',)),
    ('glucose', ('Glucose', '血糖', '血糖 Glucose', '血漿葡萄糖'), ('mg/dL',))) for label in labels for unit in units}
NOTE = '問診'
LATER = {'resolution', 'lille'}  # 問的是治療後的追蹤值，入院數值不可帶入

# (符合, 排除, 工具, 何時)；何時：''＝都可以，'pre'＝尚未確診，'post'＝已確診
MORE = (
    (r'pulmonary (?:thrombo)?-?embol|(?-i:\bPE\b)', r'septic|\bfat\b|amniotic|\bair\b|tumou?r embol', ('pesi', 'spesi'), 'post'),
    (r'deep (?:vein|venous) thrombo|(?-i:\bDVT\b)', None, ('dvt', 'dvtpath'), 'pre'),
    (r'acute coronary|(?-i:\bACS\b)|STEMI|unstable angina|acute myocardial infarction|ST[- ](?:segment )?elevation', None, ('grace',), ''),
    (r'aortic (?:dissection|syndrome)|intramural ha?ematoma', None, ('addrs',), 'pre'),
    (r'atrial (?:fibrillation|flutter)', None, ('af', 'bled', 'af-decision'), ''),
    (r'heart failure|cardiogenic pulmonary (?:o?edema)', r'right heart failure', ('nyha', 'h2fpef'), ''),
    (r'syncope', None, ('csrs',), ''), (r'long QT|QT prolong|torsade', None, ('qtc', 'tisdale'), ''),
    (r'peripheral arter|limb isch', None, ('abi',), ''), (r'hypertrophic cardiomyopathy', None, ('hcm',), 'post'),
    (r'pleural effusion|empyema|parapneumonic|ha?emothorax', None, ('pleural', 'pleuralflow'), ''),
    (r'(?-i:\bCOPD\b)|chronic obstructive', None, ('gold',), ''),
    (r'acute respiratory distress|(?-i:\bARDS\b)', None, ('ardsglobal', 'oxygen'), ''),
    (r'hypox[a-z]*mic respiratory failure', None, ('oxygen', 'aagradient'), ''),
    (r'pulmonary (?:arterial )?hypertension', None, ('phhemo', 'phrisk'), ''), (r'(?:pulmonary|lung) nodule', None, ('brock', 'mayo'), ''),
    (r'ketoacidosis|hyperosmolar|(?-i:\bDKA\b|\bHHS\b)', r'alcoholic|starvation', ('crisis', 'resolution'), ''),
    (r'thyroid storm|thyrotoxic crisis', None, ('bwps', 'jta'), ''), (r'myx?o?edema (?:coma|crisis)', None, ('myxedema',), ''),
    (r'hyperthyroid|hypothyroid|thyrotoxicosis|thyroiditis', None, ('thyroid',), ''), (r'hypoglyc[a-z]*mi', None, ('hypo',), ''),
    (r'adrenal (?:insufficiency|crisis)', None, ('adrenal',), ''), (r'aldosteronism', None, ('arr',), ''), (r'cushing', None, ('cushing',), ''),
    (r'hypercalc[a-z]*mi', None, ('minerals', 'cccr'), ''),
    (r'hypocalc|hypomagnes|hypermagnes|hypophosphat|hyperphosphat', None, ('minerals',), ''),
    (r'lower (?:GI|gastro-?intestinal)(?: tract)? (?:bleed|ha?emorrhage)|diverticular (?:bleed|ha?emorrhage)', None, ('oakland',), ''),
    (r'cirrhosis|varice\w* (?:with )?(?:bleed|ha?emorrhage)|hepatorenal|hepatic encephalopathy', None, ('child', 'meld'), ''),
    (r'ascites|bacterial peritonitis|decompensated (?:liver )?cirrhosis|hepatic encephalopathy|hepatorenal', None, ('ascites', 'runyon'), ''), (r'cholangitis', r'sclerosing|primary biliary|autoimmune', ('cholangitis',), ''),
    (r'cholecystitis', r'^\W*chronic', ('cholecystitis',), ''), (r'alcohol\w*(?:[- ](?:associated|related))? hepatitis', None, ('maddrey', 'meld'), ''),
    (r'acute liver failure|fulminant hepat', r'on-chronic', ('kcc',), ''),
    (r'drug[- ]induced (?:liver|hepat)|(?-i:\bDILI\b)', None, ('injury', 'rucam'), ''), (r'hepatitis|liver injury', r'alcohol', ('injury',), ''),
    (r'steatohepatitis|steatotic|fatty liver|hepatic fibrosis', None, ('fibrosis',), ''),
    (r'ulcerative colitis', None, ('uc',), ''), (r'crohn', None, ('hbi',), ''),
    (r'an[a]?emia', r'leuk', ('anemia',), ''), (r'heparin[- ]induced|(?-i:\bHIT\b)', None, ('hit',), 'pre'),
    (r'disseminated intravascular|(?-i:\bDIC\b)', None, ('dic',), ''),
    (r'thrombotic (?:thrombocytopenic|microangiopath)|(?-i:\bTTP\b)', None, ('plasmic',), 'pre'),
    (r'tumou?r lysis', None, ('tls',), ''), (r'(?:multiple|plasma cell) myeloma', r'smou?ldering', ('myeloma',), ''),
    (r'cytokine release', None, ('crs',), ''), (r'\bsepsis\b|septic shock|urosepsis', None, ('news', 'sepsis', 'sofa'), ''),
    (r'endocarditis', r'marantic|nonbacterial', ('duke2023',), ''), (r'neutropeni[ac] (?:fever|sepsis)|febrile neutropenia', None, ('anc', 'mascc', 'fnpath'), ''),
    (r'h[a]?emophagocytic', None, ('hscore',), ''), (r'delirium', None, ('fourat',), ''),
    (r'transient isch|(?-i:\bTIA\b)', None, ('abcd2',), ''),
    (r'(?:isch?emic|acute|h[a]?emorrhagic) stroke|cerebral infarct|intracerebral h|cerebrovascular accident', None, ('strokeflow', 'nihss'), ''),
    (r'alcohol withdrawal|delirium tremens', None, ('ciwa',), ''), (r'\bgout', None, ('gout',), ''),
    (r'lupus', r'drug[- ]induced|anticoagulant', ('sle',), ''), (r'rheumatoid arthritis', None, ('raclass',), 'pre'), (r'rheumatoid arthritis', None, ('ra',), 'post'),
    (r"adult[- ]onset still|still'?s disease", None, ('yamaguchi',), ''), (r'sj[oö]gren', None, ('sjogren',), ''),
    (r'systemic sclerosis|scleroderma', None, ('ssc',), ''), (r'guillain', None, ('megos', 'egos'), ''),
    (r'acute kidney injury|(?-i:\bAKI\b)|acute (?:renal failure|tubular)', None, ('aki', 'akipath', 'fraction'), ''),
    (r'chronic kidney disease|(?-i:\bCKD\b)', None, ('renal',), ''), (r'rhabdomyolysis', None, ('mcmahon',), ''),
    (r'hyponatr', None, ('sodium',), ''), (r'hypernatr', None, ('water',), ''), (r'hypokal|hyperkal', None, ('potassium',), ''),
    (r'(?:metabolic|lactic|respiratory) (?:acidosis|alkalosis)', None, ('abg',), ''),
)
# 只看診斷本身，不看後面的誘因或併發症（例如 "… precipitated by sepsis"）
TAIL = re.compile(r'\b(?:due to|secondary to|precipitated by|triggered by|caused by|complicated by|related to|from|without)\b.*', re.I)
_cache = {}


def _same(key):
    get = measured(key)

    def source(case):
        value, _ = get(case)
        return value, NOTE if value is not None else ''
    return source


def _field(raw, tool=''):
    key, label = raw['key'], raw['label']
    known = history.TABLE.get(label, compass.nothing)
    if raw.get('checkbox'):
        return Field(key, label, label, 'check')
    if raw.get('options'):
        options = tuple((v, t) for v, t in raw['options'] if v != '')
        if [v for v, _ in options] == ['yes', 'no'] and [t for _, t in options] == ['是', '否']:
            return Field(key, label, label, source=known)
        source = compass.sex if '性別' in label and {v for v, _ in options} == {'male', 'female'} else known
        return Field(key, label, label, 'choice', source, options)
    same = None if tool in LATER else SAME.get((label, raw['unit']))
    return Field(key, label, label, 'num', _same(same) if same else known,
                 limits=(raw['min'], raw['max']), unit=raw['unit'])


def load():
    """{tool id: (group, Tool)} for every Compass tool, reread when the Compass commit changes."""
    version = compass.version()
    if _cache.get('version') != version or '版本不明' in version:
        tools = {}
        for raw in compass.bridge({'list': True}):
            custom = CUSTOM.get(raw['id'])
            tool = compass.TOOLS[custom] if custom else Tool(raw['id'], raw['title'], raw['desc'], (), tuple(_field(f, raw['id']) for f in raw['fields']), ('',))
            tools[tool.key] = (raw['group'], tool)
        _cache.update(version=version, tools=tools)
    return _cache['tools']


def recommend(sections, tools):
    """{tool key: [diagnoses]}: the hand-made eight first, then the others in the order of the differential."""
    found = compass.recommend(sections)
    items = sections['main_differential'] + sections['must_not_miss']
    blocked = {t for item in items if item['certainty'] == 'confirmed' for p, x, ts, when in MORE if when == 'pre' and _match(item, p, x) for t in ts}
    for item in items:
        for pattern, exclude, keys, when in MORE:
            if _match(item, pattern, exclude) and (when != 'post' or item['certainty'] == 'confirmed'):
                for key in keys:
                    if key in tools and key not in blocked and item['english_diagnosis'] not in found.setdefault(key, []):
                        found[key].append(item['english_diagnosis'])
    return found


def _match(item, pattern, exclude):
    name = TAIL.sub('', item['english_diagnosis'])
    return re.search(pattern, name, re.I) and not (exclude and re.search(exclude, name, re.I))


def search(text, tools):
    words = text.casefold().split()
    hits = [(not all(w in t.name.casefold() for w in words), key) for key, (group, t) in tools.items()
            if words and all(w in f'{key} {t.name} {t.purpose} {GROUPS.get(group, group)}'.casefold() for w in words)]
    return [key for _, key in sorted(hits, key=lambda h: h[0])]
