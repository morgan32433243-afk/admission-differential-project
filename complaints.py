"""主訴資料草稿：僅供合成病例與醫師審閱，尚未接入介面。"""
import re
from copy import deepcopy
from intake import SECTIONS

CATEGORIES = ['腸胃肝膽', '心肺', '感染與全身', '神經', '腎泌尿', '血液腫瘤', '異常檢驗']
LAB_KEYS = {'blood_cbc1','blood_cbc2','blood_cbc3','blood_cbc4','blood_inflam','blood_renal','blood_liver','blood_lyte1','blood_lyte2','blood_gas','blood_bil1','blood_bil2','blood_cardiac','blood_coag','urine','blood_other'}

def section(key, title, options, kind='tristate'):
    return {'key': key, 'title': title, 'options': options.split('、') if isinstance(options, str) else list(options), 'type': kind}

def module(key, label, category, hpi, associated, history, exam, red_flags, main, must, labs, imaging, hint, related=(), free=()):
    def tri(name, title, values):
        return [section(key + '_' + name, title, values)] if values else []
    return {'label':label, 'category':category, 'hpi':hpi,
            'associated':tri('associated', '伴隨症狀', associated),
            'history':tri('history', '相關病史與用藥', history),
            'exam':tri('exam', '理學檢查', exam),
            'free_text':[(key+'_'+k, v) for k,v in free],
            'red_flags':red_flags.split('、'),
            'differentials':{'main':main.split('; '), 'must_not_miss':must.split('; ')},
            'suggested_labs':labs.split(), 'suggested_imaging':imaging.split('、') if imaging else [],
            'model_hint':hint, 'related_complaints':list(related), 'review_status':'needs_human_review'}

def h(key, name, options, typ='multi'):
    return section(key+'_'+name[0], name[1], options, typ)

COMPLAINTS = {}
legacy = [deepcopy(x) for x in SECTIONS if x[0] not in ('pmh_chronic','pmh_cancer')]
abd = {k: section(k,t,o, 'tristate' if k in ('associated','history','exam') else 'multi') for k,t,o in legacy}
COMPLAINTS['abdominal_pain'] = module('abdominal_pain','腹痛','腸胃肝膽',
    [abd[k] for k in ('location','quality','onset','course','precipitating','exacerbating','relieving','radiation')], '', '', '',
    '休克或灌流不足、腹膜刺激徵、突發劇烈疼痛',
    'Gastroenteritis; Biliary colic; Acute pancreatitis; Constipation',
    'Acute mesenteric ischemia; Perforated peptic ulcer; Ruptured abdominal aortic aneurysm; Ectopic pregnancy; Acute appendicitis; Acute cholangitis; Bowel obstruction',
    'blood_cbc1 blood_renal blood_lyte1 blood_liver blood_bil1 blood_bil2 urine', '腹部超音波、腹部電腦斷層',
    '依位置、時序及生命徵象判讀；育齡者確認懷孕可能，腹膜炎或缺血徵象需立即評估。',
    ('gi_bleeding',), [('severity','疼痛分數及時間')])
for part in ('associated','history','exam'):
    COMPLAINTS['abdominal_pain'][part] = [abd[part]]
COMPLAINTS['abdominal_pain']['legacy_sections'] = legacy
# 原始陰性區段保留於 legacy_sections；三態項目不將「其他」視為否定。
COMPLAINTS['dyspnea'] = module('dyspnea','呼吸喘','心肺',
 [h('dyspnea',('onset','起始與病程'),'突發、逐漸、持續、間歇'), h('dyspnea',('trigger','誘發與姿勢'),'活動、平躺、夜間陣發、休息時')],
 '咳嗽、咳痰、發燒、胸痛、咳血、下肢腫脹', '近期手術、久臥或長途旅行、懷孕或產後、荷爾蒙使用',
 '呼吸窘迫、喘鳴、濕囉音、單側呼吸音降低、頸靜脈怒張',
 '無法完整說話、嚴重低氧、意識改變、血流動力不穩',
 'Heart failure; Pneumonia; Chronic obstructive pulmonary disease exacerbation; Asthma exacerbation; Pleural effusion; Metabolic acidosis; Anemia',
 'Pulmonary embolism; Tension pneumothorax; Acute coronary syndrome',
 'blood_cbc1 blood_renal blood_lyte1 blood_gas blood_cardiac blood_coag','胸部X光、依情況肺血管電腦斷層、心臟超音波',
 '評估氧氣需求與呼吸功；血氧正常不排除肺栓塞，酸中毒和貧血亦可表現為呼吸喘。',('chest_pain','fever'), [('duration','發作時間與持續多久')])
COMPLAINTS['fever'] = module('fever','發燒','感染與全身',
 [h('fever',('course','發燒時間與型態'),'突發、持續、間歇、反覆')],
 '咳嗽或呼吸喘、排尿疼痛或頻尿、腹痛或腹瀉、右上腹痛或黃疸、皮膚紅腫、頭痛或頸部僵硬、管路或植入物局部異常、畏寒',
 '近期抗生素、近期住院或手術、血管內導管或植入物、靜脈藥物使用、近期侵入性牙科處置、新增藥物',
 '意識改變、呼吸窘迫、腹部壓痛、皮膚局部紅腫、心雜音、腦膜刺激徵',
 '低血壓或休克、意識改變、呼吸窘迫、腦膜刺激徵',
 'Pneumonia; Urinary tract infection; Biliary infection; Cellulitis; Drug fever; Malignancy-associated fever; Autoimmune disease; Thromboembolism',
 'Sepsis; Bacteremia; Infective endocarditis; Acute bacterial meningitis; Acute cholangitis',
 'blood_cbc1 blood_inflam blood_renal blood_liver blood_bil1 blood_gas urine', '依感染源選擇胸部X光或腹部超音波',
 '依局部線索、器材及感染性心內膜炎風險尋找感染源；培養依情況取得，亦須考慮非感染性發燒。',('dyspnea','abdominal_pain'), [('temperature','最高溫及發燒時間')])
COMPLAINTS['chest_pain'] = module('chest_pain','胸痛','心肺',
 [h('chest_pain',('location','位置'),'胸骨後、左胸、右胸、瀰漫'),h('chest_pain',('quality','性質'),'壓迫、刺痛、撕裂、灼熱'),h('chest_pain',('course','時間與病程'),'持續、間歇、反覆'),h('chest_pain',('onset','起始方式'),'突發、逐漸'),h('chest_pain',('precipitating','誘發因素'),'活動後發作、進食後發作、咳嗽後發作、外傷後發作'),h('chest_pain',('exacerbating','加重因素'),'呼吸加劇、活動加劇、平躺加劇、按壓加劇'),h('chest_pain',('relieving','緩解因素'),'休息、前傾、藥物'),h('chest_pain',('radiation','放射位置'),'背部、下顎、左臂、右臂')],
 '呼吸喘、冒冷汗、噁心、暈厥、咳血', '近期手術或長途旅行、近期嘔吐、古柯鹼使用', '血流動力不穩、雙側脈搏差異、單側呼吸音減弱、心包摩擦音',
 '血流動力不穩、突發撕裂痛、呼吸窘迫、暈厥',
 'Gastroesophageal reflux disease; Musculoskeletal chest pain; Pericarditis; Pneumonia',
 'Acute coronary syndrome; Aortic dissection; Pulmonary embolism; Tension pneumothorax; Esophageal rupture',
 'blood_cbc1 blood_renal blood_cardiac blood_coag', '胸部X光、依情況主動脈或肺血管電腦斷層',
 '先評估心電圖及不穩定徵象；症狀不典型或初次檢驗正常不能排除急性冠心症。',('dyspnea','syncope'), [('severity','疼痛分數與發作時間')])
COMPLAINTS['altered_consciousness'] = module('altered_consciousness','意識改變','神經',
 [h('altered_consciousness',('onset','起始與病程'),'突發、逐漸、波動、持續'),h('altered_consciousness',('baseline','相對平時狀態'),'新發、較平時惡化、基線未知')],
 '發燒、頭痛、抽搐、局部無力、呼吸喘、嘔吐', '近期頭部外傷、鎮靜藥或毒物暴露、近期藥物調整、最後正常時間可確認',
 '局部神經缺損、瞳孔異常、頸部僵硬、撲翼性震顫、呼吸抑制',
 '氣道受威脅、低血糖、局部神經缺損、持續抽搐',
 'Sepsis; Electrolyte disturbance; Hepatic encephalopathy; Uremic encephalopathy; Drug or toxin effect; Hypercapnia; Postictal state',
 'Acute ischemic stroke; Intracranial hemorrhage; Hypoglycemia; Status epilepticus; Bacterial meningitis',
 'blood_cbc1 blood_renal blood_liver blood_lyte1 blood_lyte2 blood_gas blood_other urine','頭部電腦斷層、依情況腦部磁振造影',
    '立即確認血糖、氣道與最後正常時間；基線未知不等於正常，考慮多重病因。',('fever',), [('last_well','最後正常時間與基線')])
COMPLAINTS['gi_bleeding'] = module('gi_bleeding','腸胃道出血','腸胃肝膽',
 [h('gi_bleeding',('appearance','出血型態'),'吐血、咖啡色嘔吐物、黑便、鮮血便、暗紅血便'),h('gi_bleeding',('course','時間與次數'),'首次、反覆、持續')],
 '腹痛、暈厥、頭暈、嘔吐後出血、體重減輕', '抗凝血劑、抗血小板藥、非類固醇消炎藥、先前腸胃道出血',
 '意識改變、皮膚濕冷、腹部壓痛、腹膜刺激徵',
 '大量持續出血、低血壓或休克、意識改變、呼吸道受威脅',
 'Peptic ulcer bleeding; Mallory-Weiss tear; Diverticular bleeding; Colorectal cancer; Angiodysplasia',
 'Variceal bleeding; Ischemic colitis; Massive upper gastrointestinal hemorrhage',
 'blood_cbc1 blood_renal blood_liver blood_coag', '依情況電腦斷層血管攝影',
 '先評估灌流與氣道，確認出血量及用藥；黑便或血便不能單獨確定出血部位。',('abdominal_pain','syncope'), [('amount','出血量、次數與時間')])
COMPLAINTS['syncope'] = module('syncope','暈厥','心肺',
 [h('syncope',('setting','發作情境'),'站立、起身、運動、排尿或排便、疼痛或情緒刺激'),h('syncope',('recovery','恢復情況'),'迅速恢復、恢復緩慢、未知')],
 '胸痛、心悸、呼吸喘、黑便或出血、前驅噁心或冒汗', '近期藥物調整、家族猝死、近期大量失血',
 '血流動力不穩、心雜音、局部神經缺損、外傷跡象',
 '運動中暈厥、持續低血壓、胸痛、心悸後昏厥',
 'Vasovagal syncope; Orthostatic hypotension; Medication-related hypotension',
 'Cardiac arrhythmia; Aortic stenosis; Pulmonary embolism; Acute blood loss; Acute coronary syndrome',
 'blood_cbc1 blood_renal blood_lyte1 blood_liver blood_cardiac','依情況心臟超音波',
 '確認是否短暫意識喪失及目擊經過；評估心電圖、姿勢與高風險心因性線索。',('chest_pain','gi_bleeding'), [('duration','發作時間及目擊經過')])
COMPLAINTS['weakness'] = module('weakness','全身無力','感染與全身',
 [h('weakness',('course','發作與病程'),'突發、逐漸、持續、波動'),h('weakness',('function','功能影響'),'活動耐受下降、站立困難、行走困難、日常活動受影響')],
 '發燒、食慾下降、體重減輕、嘔吐或腹瀉、呼吸喘', '近期藥物調整、攝取不足、近期大量流失',
 '脫水徵象、局部神經缺損、肌力下降、意識改變',
 '低血壓、低血糖、呼吸肌無力、突發局部神經缺損',
 'Electrolyte disturbance; Anemia; Infection; Dehydration; Hypothyroidism; Malignancy; Medication adverse effect',
 'Hypoglycemia; Adrenal insufficiency; Sepsis; Acute ischemic stroke',
 'blood_cbc1 blood_renal blood_liver blood_lyte1 blood_lyte2 blood_other urine','依臨床線索選擇影像',
 '釐清疲倦、全身肌力下降或局部無力，注意血糖、脫水、藥物與電解質；避免未詢問視為陰性。',('fever','altered_consciousness'), [('duration','持續時間與平時功能')])

COMPLAINT_ORDER = list(COMPLAINTS)

def validate(complaints=None):
    data = COMPLAINTS if complaints is None else complaints
    errors, seen = [], set()
    for key, m in data.items():
        def err(message): errors.append(f'{key}: {message}')
        if not re.fullmatch(r'[a-z0-9_]+', key): err('invalid module key')
        if len(m['label']) > 12 or m['category'] not in CATEGORIES: err('label or category')
        sections = sum((m[p] for p in ('hpi','associated','history','exam')), [])
        if len(sections) > 12: err('too many sections')
        options_seen = set()
        for s in sections:
            k = s['key']
            if not re.fullmatch(r'[a-z0-9_]+', k) or (key != 'abdominal_pain' and not k.startswith(key+'_')): err('invalid section key '+k)
            if k in seen: err('duplicate key '+k)
            seen.add(k)
            if s['type'] not in ('multi','single','tristate'): err('invalid type')
            if len(s['title']) > 40 or len(s['options']) > 20 or any(len(x)>40 for x in s['options']): err('section limits')
            if len(set(s['options'])) != len(s['options']): err('duplicate options')
            # 腹痛相容舊模板：各獨立問題中的「其他」原樣保留。
            if key != 'abdominal_pain' and options_seen.intersection(s['options']): err('repeated option across sections')
            options_seen.update(s['options'])
            if s['type'] == 'tristate' and any(x not in ('無','否認','其他') and re.search(r'^(無|否認|未|沒有|不曾|不會)', x) for x in s['options']): err('negative tristate option')
        if len(m['free_text']) > 5: err('too many free text fields')
        for k, label in m['free_text']:
            if not re.fullmatch(r'[a-z0-9_]+', k) or (key != 'abdominal_pain' and not k.startswith(key+'_')) or len(label)>40: err('invalid free text')
            if k in seen: err('duplicate key '+k)
            seen.add(k)
        if set(m['suggested_labs']) - LAB_KEYS: err('unknown labs')
        if not all(m['differentials'].get(x) for x in ('main','must_not_miss')): err('missing differential')
        if m['review_status'] != 'needs_human_review' or len(m['model_hint']) > 150: err('review status or hint')
        if not m['red_flags'] or any(not x for x in m['red_flags']): err('missing red flags')
        if any(k not in data for k in m['related_complaints']): err('unknown related complaint')
    return errors
