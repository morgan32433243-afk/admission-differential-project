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

# 第二批：主訴各自保有不同的病程、相關風險與危急鑑別。
_BATCH2 = [
('dizziness','頭暈眩暈','神經','旋轉感、快要昏倒、走路不穩、頭重腳輕','姿勢改變、翻身誘發、持續發作、反覆發作','耳鳴、聽力下降、嘔吐、複視、胸痛','近期新藥、近期頭部外傷','眼震、步態不穩、局部神經缺損','突發局部神經缺損、無法站立、持續意識改變','Benign paroxysmal positional vertigo; Vestibular neuritis; Orthostatic hypotension','Posterior circulation stroke; Cardiac arrhythmia; Intracranial hemorrhage','blood_cbc1 blood_renal blood_lyte1 blood_liver','依情況腦部磁振造影','先區分旋轉感、近暈厥與平衡障礙；持續症狀合併神經異常時留意中樞病因。'),
('headache','頭痛','神經','突發、漸進、反覆、持續','單側、雙側、枕部、全頭','發燒、頸部僵硬、視力改變、嘔吐','抗凝血劑、近期頭部外傷、懷孕或產後','意識改變、腦膜刺激徵、局部神經缺損','雷擊樣頭痛、發燒合併頸部僵硬、新發神經缺損','Migraine; Tension-type headache; Sinusitis','Subarachnoid hemorrhage; Bacterial meningitis; Cerebral venous thrombosis; Intracranial mass lesion','blood_cbc1 blood_inflam blood_coag','依情況頭部電腦斷層或腦部磁振造影','釐清達到最劇烈的時間；腦膜刺激徵未出現不排除中樞神經感染。'),
('focal_weakness','單側肢體無力','神經','突然發作、逐漸惡化、短暫後改善、持續','左側、右側、上肢、下肢、臉部','口齒不清、視野改變、感覺異常、頭痛','抗凝血劑、近期外傷、近期手術','顏面不對稱、單側肌力下降、失語、注視偏斜','突發局部神經缺損、氣道受威脅、意識惡化','Peripheral nerve injury; Migraine with aura; Postictal paralysis','Acute ischemic stroke; Intracranial hemorrhage; Hypoglycemia; Spinal cord compression','blood_cbc1 blood_liver blood_lyte1 blood_coag','緊急頭部電腦斷層、依情況腦血管攝影','記錄最後正常時間及血糖；症狀改善仍需考慮短暫性腦缺血。'),
('seizure','抽搐','神經','首次發作、反覆發作、持續發作','全身性動作、局部動作、發作後嗜睡','發燒、頭部外傷、頭痛、舌咬傷','抗癲癇藥漏服、近期戒酒、新增藥物','意識改變、局部神經缺損、腦膜刺激徵','持續抽搐、呼吸受損、反覆發作未恢復意識','Epileptic seizure; Medication withdrawal; Psychogenic nonepileptic seizure','Status epilepticus; Hypoglycemia; Intracranial hemorrhage; Bacterial meningitis','blood_cbc1 blood_liver blood_renal blood_lyte1 blood_lyte2 blood_gas','依情況頭部電腦斷層','確認目擊過程、持續時間、恢復狀態及血糖；首次發作應找誘因。'),
('palpitation','心悸','心肺','突發起止、漸進、持續、反覆','規則心跳感、不規則心跳感、運動相關','胸痛、呼吸喘、暈厥、發燒','刺激性物質使用、近期藥物調整、家族猝死','心律不規則、低灌流徵象、心雜音','暈厥、持續胸痛、低血壓','Sinus tachycardia; Atrial fibrillation; Supraventricular tachycardia; Hyperthyroidism','Ventricular tachycardia; Acute coronary syndrome; Pulmonary embolism','blood_cbc1 blood_lyte1 blood_lyte2 blood_cardiac blood_other','依情況心臟超音波','紀錄發作期間心電圖及血流動力狀態；間歇發作時正常心電圖不能排除心律不整。'),
('cough_hemoptysis','咳嗽咳血','心肺','急性、持續、反覆、痰中帶血','乾咳、濃痰、鮮血、血塊','發燒、呼吸喘、胸痛、體重減輕','抗凝血劑、結核接觸、近期住院','呼吸窘迫、局部呼吸音異常、低灌流徵象','大量咳血、呼吸道受威脅、低氧或休克','Acute bronchitis; Pneumonia; Bronchiectasis; Lung cancer','Massive pulmonary hemorrhage; Pulmonary embolism; Tuberculosis','blood_cbc1 blood_inflam blood_coag blood_gas','胸部X光、依情況胸部電腦斷層','區分咳血、吐血與鼻咽出血；確認量及氣道風險，依風險評估傳染性。'),
('leg_edema','下肢水腫','心肺','單側、雙側、突然發生、逐漸出現','凹陷性、疼痛性、反覆發作','呼吸喘、平躺喘、發燒、局部疼痛','近期手術或長途旅行、新增藥物、荷爾蒙使用','單側腫脹、局部紅熱、頸靜脈怒張、肺部濕囉音','呼吸窘迫、低血壓、單側急性腫痛','Heart failure; Chronic venous insufficiency; Medication-associated edema; Hypoalbuminemia','Deep venous thrombosis; Pulmonary embolism; Necrotizing soft tissue infection','blood_cbc1 blood_renal blood_liver blood_lyte1 urine','依情況下肢靜脈超音波、心臟超音波','單側與雙側及時間軸有助辨別局部與全身原因，注意血栓及感染。'),
('nausea_vomiting','噁心嘔吐','腸胃肝膽','急性、反覆、持續','食物、膽汁樣、咖啡色、鮮血','腹痛、腹脹、腹瀉、頭痛','近期腹部手術、新增藥物、懷孕可能','脫水徵象、腹部壓痛、腹膜刺激徵','吐血、休克、腹膜刺激徵、意識改變','Gastroenteritis; Medication adverse effect; Gastroparesis','Bowel obstruction; Diabetic ketoacidosis; Intracranial hemorrhage; Ectopic pregnancy','blood_cbc1 blood_renal blood_liver blood_lyte1 blood_bil2 blood_gas','依情況腹部電腦斷層','記錄量與性質、最後排便排氣及懷孕可能；無腹痛不能完全排除危急病因。'),
('diarrhea','腹瀉','腸胃肝膽','急性、持續、反覆、夜間發作','水樣、血便、黏液便','發燒、腹痛、嘔吐、體重減輕','近期抗生素、近期住院、近期旅行','脫水徵象、腹部壓痛、腹膜刺激徵','休克、嚴重脫水、血便合併劇痛','Acute infectious diarrhea; Medication-associated diarrhea; Inflammatory bowel disease','Clostridioides difficile infection; Ischemic colitis; Toxic megacolon','blood_cbc1 blood_renal blood_lyte1 blood_gas','依情況腹部電腦斷層','確認次數、水分流失、血便及抗生素暴露；糞便檢驗依情況選擇。'),
('jaundice','黃疸','腸胃肝膽','急性、漸進、反覆','尿色變深、糞便顏色變淡、皮膚搔癢','發燒、右上腹痛、體重減輕','新增藥物、近期手術、近期輸血','鞏膜黃染、右上腹壓痛、意識改變','發燒合併腹痛與黃疸、低血壓、意識改變','Choledocholithiasis; Viral hepatitis; Drug-induced liver injury; Pancreatic cancer','Acute cholangitis; Acute liver failure; Hemolysis','blood_cbc1 blood_liver blood_bil1 blood_coag blood_renal','肝膽超音波、依情況腹部電腦斷層','依膽紅素型態及肝膽酵素區分肝細胞與膽汁鬱積表現，注意急性膽管炎。'),
('urinary_symptoms','排尿症狀','腎泌尿','頻尿、解尿疼痛、血尿、尿量減少、排尿困難','急性、反覆、逐漸惡化','發燒、側腹痛、下腹痛、嘔吐','近期導尿、近期泌尿道處置、腎毒性藥物','肋脊角敲痛、下腹膨隆、低灌流徵象','無尿、敗血症徵象、血塊阻塞或尿滯留','Urinary tract infection; Urinary tract stone; Benign prostatic obstruction','Obstructive uropathy; Pyelonephritis with obstruction; Bladder cancer','urine blood_cbc1 blood_renal blood_lyte1','腎臟及膀胱超音波、依情況電腦斷層','區分尿量減少、滯留與血尿；感染合併阻塞可能需要立即處理。'),
('back_flank_pain','背腰痛','腎泌尿','突發、漸進、持續、間歇','背部、單側腰部、放射至鼠蹊','發燒、血尿、排尿困難、肢體無力','近期外傷、靜脈藥物使用、近期脊椎處置','肋脊角敲痛、脊椎中線壓痛、局部神經缺損','尿滯留合併神經缺損、休克、發燒合併神經缺損','Musculoskeletal back pain; Urinary tract stone; Pyelonephritis','Abdominal aortic aneurysm; Spinal epidural abscess; Cauda equina syndrome; Obstructed infected urinary tract','urine blood_cbc1 blood_inflam blood_renal','依情況腎臟超音波或脊椎磁振造影','區分腎絞痛及脊椎危險徵象，詢問會陰感覺與膀胱功能。'),
]
for key,label,category,course,pattern,associated,history,exam,flags,main,must,labs,imaging,hint in _BATCH2:
    COMPLAINTS[key] = module(key,label,category,[h(key,('course','發作與病程'),course),h(key,('pattern','表現與情境'),pattern)], associated,history,exam,flags,main,must,labs,imaging,hint,free=[('details','時間、程度及補充')])

_BATCH3 = [
('abdominal_distension','腹脹腹水','腸胃肝膽','急性、漸進、反覆','腹圍增加、早飽、排氣減少','腹痛、發燒、嘔吐、呼吸喘','近期腹部手術、近期腹水引流','腹部膨隆、腹膜刺激徵、移動性濁音','休克、腹膜刺激徵、呼吸窘迫','Ascites; Constipation; Bowel obstruction','Spontaneous bacterial peritonitis; Perforated viscus; Mesenteric ischemia','blood_cbc1 blood_renal blood_liver blood_lyte1 blood_coag','腹部超音波、依情況腹部電腦斷層','區分腹水、腸道脹氣及阻塞；有腹水且感染疑慮時確認腹水檢查。'),
('dysphagia','吞嚥困難','腸胃肝膽','急性、漸進、間歇','固體食物困難、液體困難、吞嚥起始困難、食物卡住','嗆咳、體重減輕、吞嚥疼痛','近期食道處置、頭頸部放射治療','口水無法吞嚥、構音障礙、局部神經缺損','無法吞口水、呼吸窘迫、突發神經缺損','Esophageal stricture; Esophageal motility disorder; Gastroesophageal reflux disease','Esophageal cancer; Acute ischemic stroke; Esophageal food impaction','blood_cbc1 blood_renal blood_lyte1','依情況胸部電腦斷層或吞嚥攝影','先區分口咽與食道性吞嚥困難，確認氣道與吸入風險。'),
('weight_loss','體重減輕','感染與全身','急性、漸進、持續','食慾減少、攝取受限、體重下降','發燒、夜間盜汗、腹瀉、吞嚥困難','新增藥物、近期手術、生活環境改變','肌肉流失、淋巴結腫大、脫水徵象','嚴重脫水、意識改變、無法進食飲水','Malignancy; Hyperthyroidism; Depression; Medication adverse effect; Malnutrition','Tuberculosis; Occult malignancy; Adrenal insufficiency','blood_cbc1 blood_renal blood_liver blood_lyte1 blood_other','依臨床線索選擇胸部X光或腹部影像','確認客觀體重變化、時間與基線，兼顧惡性腫瘤、感染、內分泌及社會因素。'),
('anemia_bleeding_tendency','貧血出血傾向','血液腫瘤','新發、已知長期、逐漸惡化','瘀青、牙齦出血、月經量增加、糞便顏色變黑','疲倦、呼吸喘、頭暈、體重減輕','抗凝血劑、抗血小板藥、近期輸血','蒼白、瘀點、活動性出血、淋巴結腫大','活動性大量出血、休克、胸痛或呼吸窘迫','Iron deficiency anemia; Anemia of chronic inflammation; Vitamin deficiency anemia','Acute blood loss; Hemolytic anemia; Acute leukemia; Thrombotic thrombocytopenic purpura','blood_cbc1 blood_cbc2 blood_cbc3 blood_cbc4 blood_renal blood_liver blood_coag blood_other','依出血部位及病因選擇影像','比較基線與變化速度，區分出血、溶血及生成不足；缺乏的鐵與溶血檢驗需另行處理。'),
('skin_rash','皮疹','感染與全身','突發、漸進、反覆','局部、廣泛、紫斑、水泡、黏膜受累','發燒、疼痛、搔癢、呼吸困難','新增藥物、近期抗生素、近期接觸史','皮膚剝落、局部紅熱','黏膜受累合併皮膚剝落、紫斑合併休克、呼吸困難','Drug eruption; Urticaria; Cellulitis; Contact dermatitis','Stevens-Johnson syndrome; Necrotizing soft tissue infection; Meningococcemia; Anaphylaxis','blood_cbc1 blood_renal blood_liver blood_inflam','依深部感染疑慮選擇影像','核對新藥與起疹時間，評估黏膜、全身毒性及皮膚疼痛程度。'),
('joint_pain','關節痛腫','感染與全身','急性、漸進、反覆','單一關節、多個關節、對稱分布','發燒、皮疹、外傷、活動受限','近期關節注射、人工關節、近期感染','關節紅熱腫、局部傷口','發燒合併急性單關節腫痛、敗血症徵象','Crystal-induced arthritis; Osteoarthritis; Rheumatoid arthritis','Septic arthritis; Gonococcal arthritis; Necrotizing soft tissue infection','blood_cbc1 blood_inflam blood_renal','依情況關節X光或超音波','先區分單關節與多關節；疑感染性關節炎時需考慮關節液檢驗，不能單靠血液檢查排除。'),
('fall_elderly','老年跌倒','感染與全身','目擊跌倒、無人目擊、反覆跌倒','絆倒、起身後跌倒、短暫意識喪失','頭痛、胸痛、發燒、局部疼痛','抗凝血劑、近期藥物調整、行走輔具使用','頭部外傷、局部神經缺損、肢體變形','頭部外傷合併意識改變、休克、疑骨折','Mechanical fall; Orthostatic hypotension; Medication adverse effect; Infection','Intracranial hemorrhage; Hip fracture; Cardiac arrhythmia; Acute ischemic stroke','blood_cbc1 blood_renal blood_lyte1 blood_liver','依傷勢選擇頭部電腦斷層或骨骼X光','釐清跌倒前症狀與基線功能；未目擊跌倒不能預設為單純絆倒。'),
('hyperglycemia','高血糖','異常檢驗','偶然發現、症狀就醫、已知長期、近期惡化','口渴、多尿、攝取減少、急性失水','腹痛、嘔吐、意識改變、呼吸喘','胰島素漏用、類固醇使用、近期感染','脫水徵象、深快呼吸','意識改變、休克、深快呼吸','Poorly controlled diabetes mellitus; Stress hyperglycemia; Medication-induced hyperglycemia','Diabetic ketoacidosis; Hyperosmolar hyperglycemic state; Sepsis','blood_renal blood_liver blood_lyte1 blood_lyte2 blood_gas blood_other','依感染源選擇影像','釐清基線、胰島素及感染誘因；評估酮體、酸鹼與滲透壓，缺少的檢驗需另補。'),
('hyponatremia','低血鈉','異常檢驗','偶然發現、症狀就醫、已知長期、近期下降','嘔吐、腹瀉、攝取不足、大量飲水','頭痛、噁心、意識改變、抽搐','利尿劑、新增藥物、近期輸液','脫水徵象、周邊水腫','抽搐、昏迷、嚴重意識改變','Hypovolemic hyponatremia; Syndrome of inappropriate antidiuretic hormone secretion; Medication-associated hyponatremia','Severe symptomatic hyponatremia; Adrenal insufficiency; Hyperglycemia-associated translocational hyponatremia','blood_renal blood_liver blood_lyte1 blood_other urine','依臨床線索選擇影像','比較既有鈉值與下降時間，確認血糖及滲透壓；尿鈉與血尿滲透壓未在現有群組。'),
('hyperkalemia','高血鉀','異常檢驗','偶然發現、症狀就醫、已知長期、近期上升','攝取增加、排尿減少、組織損傷','肌肉無力、心悸、胸痛','近期腎毒性藥物、保鉀利尿劑、補鉀藥物','心律不規則、肌力下降、低灌流徵象','心電圖異常、嚴重肌肉無力、血流動力不穩','Impaired renal potassium excretion; Medication-associated hyperkalemia; Pseudohyperkalemia','Life-threatening hyperkalemia; Cardiac arrhythmia; Rhabdomyolysis','blood_renal blood_lyte1 blood_lyte2 blood_gas blood_cardiac','依臨床線索選擇影像','確認心電圖與檢體溶血，依腎功能、藥物及酸鹼狀態判讀，不應因懷疑偽高鉀延誤評估。'),
('acute_kidney_injury','急性腎損傷','異常檢驗','偶然發現、症狀就醫、已知長期、近期上升','尿量減少、攝取不足、嘔吐腹瀉、排尿困難','發燒、血尿、呼吸喘、下肢水腫','近期顯影劑、腎毒性藥物、近期手術','脫水徵象、膀胱膨隆、周邊水腫','無尿、高血鉀徵象、肺水腫、尿毒性意識改變','Prerenal azotemia; Acute tubular injury; Urinary tract obstruction; Drug-induced kidney injury','Obstructive uropathy with infection; Severe hyperkalemia; Rapidly progressive glomerulonephritis','blood_renal blood_lyte1 blood_lyte2 blood_gas urine','腎臟及膀胱超音波','比較基線肌酸酐與尿量、釐清時間及用藥；阻塞、尿沉渣與額外尿液檢驗需依情況評估。'),
]
for key,label,category,course,pattern,associated,history,exam,flags,main,must,labs,imaging,hint in _BATCH3:
    first = '發現情境與病程' if category == '異常檢驗' else '發作與病程'
    second = '症狀與可能原因' if category == '異常檢驗' else '表現與情境'
    COMPLAINTS[key] = module(key,label,category,[h(key,('course',first),course),h(key,('pattern',second),pattern)], associated,history,exam,flags,main,must,labs,imaging,hint,free=[('details','時間、程度及補充')])

# 常見併存主訴；僅供建議，並非診斷或必選。
_RELATED = {
 'abdominal_pain':['gi_bleeding','nausea_vomiting'], 'altered_consciousness':['fever','focal_weakness','seizure'],
 'dizziness':['syncope','focal_weakness'], 'headache':['fever','altered_consciousness'],
 'focal_weakness':['altered_consciousness','dizziness'], 'seizure':['altered_consciousness','headache'],
 'palpitation':['chest_pain','syncope'], 'cough_hemoptysis':['dyspnea','fever'],
 'leg_edema':['dyspnea'], 'nausea_vomiting':['abdominal_pain','diarrhea'],
 'diarrhea':['abdominal_pain','nausea_vomiting'], 'jaundice':['abdominal_pain','fever'],
 'urinary_symptoms':['fever','back_flank_pain'], 'back_flank_pain':['urinary_symptoms','fever'],
 'abdominal_distension':['abdominal_pain','dyspnea'], 'dysphagia':['weight_loss','cough_hemoptysis'],
 'weight_loss':['fever','weakness'], 'anemia_bleeding_tendency':['gi_bleeding','weakness'],
 'skin_rash':['fever','joint_pain'], 'joint_pain':['fever','skin_rash'],
 'fall_elderly':['syncope','weakness'], 'hyperglycemia':['altered_consciousness','nausea_vomiting'],
 'hyponatremia':['altered_consciousness','seizure'], 'hyperkalemia':['weakness','palpitation'],
 'acute_kidney_injury':['urinary_symptoms','weakness'],
}
for _key, _related in _RELATED.items():
    COMPLAINTS[_key]['related_complaints'] = _related

# 第一批新增入口：分別記錄症狀與實際觀察，不能把主訴直接當作確診。
_ADDITIONS = [
 ('chest_discomfort','胸悶或胸部不適','心肺','突然、逐漸、持續、反覆','活動時、休息時、呼吸相關、進食相關',
  '呼吸喘、冒冷汗、噁心、暈厥、背痛','心血管疾病、近期手術、荷爾蒙使用','血流動力不穩、脈搏差異、呼吸窘迫',
  '血流動力不穩、呼吸窘迫、暈厥','Gastroesophageal reflux disease; Musculoskeletal chest discomfort; Pneumonia',
  'Acute coronary syndrome; Aortic dissection; Pulmonary embolism; Pneumothorax',
  'blood_cbc1 blood_renal blood_cardiac','依臨床情況選擇胸部X光或其他影像',
  '記錄起病與持續時間、心電圖及心血管風險；不典型表現不能排除急性冠心症。',('chest_pain','dyspnea')),
 ('low_oxygen','血氧下降或需氧增加','心肺','突然、逐漸、持續、波動','室內空氣下降、氧氣需求增加、基線未知',
  '呼吸喘、咳嗽、發燒、胸痛、意識改變','既往氧氣使用、近期手術、久臥','呼吸窘迫、單側呼吸音降低、濕囉音',
  '呼吸窘迫、血流動力不穩、意識惡化','Pneumonia; Heart failure; Atelectasis; Chronic lung disease exacerbation',
  'Pulmonary embolism; Pneumothorax; Acute respiratory failure',
  'blood_cbc1 blood_renal blood_gas','依情況胸部X光或肺血管影像',
  '確認量測品質、基線與目前氧氣設備及流量；血氧值應結合臨床狀態。',('dyspnea','fever')),
 ('hypoglycemia','血糖過低','異常檢驗','偶然發現、症狀就醫、反覆、持續','攝取減少、近期藥物變更、近期運動',
  '冒汗、心悸、意識改變、抽搐、局部無力','胰島素使用、降血糖藥使用、腎功能異常','意識程度下降、局部神經缺損、低灌流徵象',
  '意識改變、抽搐、無法安全吞嚥','Medication-associated hypoglycemia; Reduced intake; Infection-related hypoglycemia',
  'Severe hypoglycemia; Sepsis; Adrenal insufficiency',
  'blood_renal blood_lyte1 blood_liver','依臨床線索選擇影像',
  '確認實測血糖、採檢時間及症狀，注意降糖藥暴露與反覆低血糖；症狀需即時評估。',('altered_consciousness','seizure')),
 ('speech_difficulty','言語困難或口齒不清','神經','突然、逐漸、短暫後改善、持續','說話困難、理解困難、口齒不清、基線未知',
  '肢體無力、感覺異常、視力改變、頭痛','抗凝血劑、近期外傷、既往中風','顏面不對稱、單側肌力下降、注視偏斜',
  '突發神經症狀、意識惡化、氣道受威脅','Migraine with aura; Postictal deficit; Medication effect',
  'Acute ischemic stroke; Intracranial hemorrhage; Hypoglycemia',
  'blood_cbc1 blood_lyte1 blood_coag','依情況緊急頭部影像及血管影像',
  '記錄最後正常時間、血糖與基線；即使症狀改善仍需考慮短暫性腦缺血。',('focal_weakness','altered_consciousness')),
 ('numbness','肢體麻木或感覺異常','神經','突然、逐漸、持續、反覆','單側、雙側、上肢、下肢、局部範圍',
  '肢體無力、言語困難、視力改變、背痛','糖尿病、近期外傷、抗凝血劑使用','局部神經缺損、步態不穩、肌力下降',
  '突發局部神經症狀、呼吸受損、意識惡化','Peripheral neuropathy; Nerve compression; Metabolic disturbance',
  'Acute ischemic stroke; Intracranial hemorrhage; Spinal cord compression',
  'blood_cbc1 blood_renal blood_lyte1 blood_other','依臨床線索選擇腦部或脊椎影像',
  '釐清分布、起始與最後正常時間、伴隨肌力及膀胱腸道變化。',('focal_weakness','back_flank_pain')),
 ('reduced_intake','食慾或進食量下降','感染與全身','突然、漸進、持續、反覆','食慾下降、進食量減少、飲水量減少、基線未知',
  '體重減輕、吞嚥困難、噁心、腹痛','近期藥物調整、生活環境改變、既往吞嚥問題','脫水徵象、意識改變、肌肉流失',
  '無法進食飲水、意識惡化、低灌流','Medication adverse effect; Infection; Depression; Malnutrition',
  'Sepsis; Bowel obstruction; Acute kidney injury',
  'blood_cbc1 blood_renal blood_lyte1 blood_liver','依臨床線索選擇影像',
  '釐清下降時間、平時攝取、吞嚥及障礙原因；不預設飲食下降的病因。',('weight_loss','dysphagia')),
 ('constipation','便秘或排便減少','腸胃肝膽','突然、漸進、持續、反覆','排便頻率減少、排便困難、糞便變硬、排氣減少',
  '腹痛、腹脹、嘔吐、血便','近期腹部手術、近期藥物調整、既往便秘','腹部膨隆、腹部壓痛、腹膜刺激徵',
  '持續嘔吐、腹膜刺激徵、休克','Functional constipation; Medication-associated constipation; Fecal impaction',
  'Bowel obstruction; Perforated viscus; Colorectal malignancy',
  'blood_cbc1 blood_renal blood_lyte1','依臨床情況選擇腹部影像',
  '記錄平時與目前排便、最後排便及排氣時間、腹部手術和用藥。',('abdominal_pain','abdominal_distension')),
 ('gait_change','步態改變或無法行走','神經','突然、漸進、持續、反覆','步態不穩、站立困難、行走困難、基線未知',
  '頭暈、肢體無力、感覺異常、背痛','近期跌倒、近期藥物調整、行走輔具使用','局部神經缺損、肌力下降、肢體變形',
  '突發神經症狀、無法站立、疑似骨折','Medication adverse effect; Deconditioning; Orthostatic hypotension',
  'Acute ischemic stroke; Spinal cord compression; Hip fracture',
  'blood_cbc1 blood_renal blood_lyte1','依臨床線索選擇腦部、脊椎或骨骼影像',
  '釐清步態基線及改變時間，區分平衡、肌力、疼痛及神經症狀。',('dizziness','fall_elderly')),
 ('wound','傷口或潰瘍','感染與全身','突然、漸進、持續、反覆','局部傷口、潰瘍、範圍擴大、分泌物',
  '發燒、局部疼痛、局部紅腫、肢體麻木','糖尿病、免疫抑制、近期手術','周邊紅熱、皮膚變色、低灌流徵象',
  '快速擴大、全身低灌流、疼痛明顯加劇','Pressure injury; Venous ulcer; Local wound infection',
  'Necrotizing soft tissue infection; Sepsis; Limb ischemia',
  'blood_cbc1 blood_inflam blood_renal','依深部感染或血流疑慮選擇檢查',
  '記錄部位、起始、範圍、分泌物、疼痛與循環狀態；勿只依外觀排除深部感染。',('skin_rash','fever')),
 ('vision_change','視力突然改變或複視','神經','突然、漸進、持續、反覆','單眼、雙眼、視野缺損、複視',
  '頭痛、肢體無力、言語困難、眼痛','近期外傷、既往眼病、抗凝血劑使用','瞳孔異常、眼球運動異常、局部神經缺損',
  '突然視力喪失、突發神經缺損、意識惡化','Ocular disease; Migraine with aura; Cranial nerve dysfunction',
  'Acute ischemic stroke; Retinal vascular occlusion; Acute angle-closure glaucoma',
  'blood_cbc1 blood_lyte1','依情況安排眼科檢查或腦部影像',
  '記錄最後正常時間、單雙眼、視力或視野與眼球運動症狀；突發變化需即時評估。',('focal_weakness','headache')),
 ('poor_oral_intake','無法進食或飲水','感染與全身','突然、漸進、持續、反覆','飲食困難、飲水困難、無法吞口水、基線未知',
  '吞嚥疼痛、嘔吐、呼吸喘、意識改變','既往吞嚥問題、近期藥物調整、神經疾病','脫水徵象、呼吸窘迫、局部神經缺損',
  '無法吞口水、呼吸窘迫、嚴重意識改變','Dysphagia; Medication adverse effect; Nausea or vomiting',
  'Esophageal food impaction; Acute ischemic stroke; Bowel obstruction',
  'blood_cbc1 blood_renal blood_lyte1','依情況選擇吞嚥或其他檢查',
  '釐清不能進食飲水的具體原因、開始時間、最後攝取及氣道狀態。',('dysphagia','reduced_intake')),
 ('chills','畏寒或寒顫','感染與全身','突然、漸進、持續、反覆','主觀畏寒、寒顫發作、測得體溫異常、基線未知',
  '發燒、咳嗽、排尿疼痛、腹痛','免疫抑制、血管內導管、近期抗生素','意識改變、呼吸窘迫、皮膚局部紅腫',
  '低血壓、意識改變、呼吸窘迫','Respiratory infection; Urinary tract infection; Drug reaction',
  'Sepsis; Bacteremia; Acute cholangitis',
  'blood_cbc1 blood_inflam blood_renal blood_liver urine','依臨床線索選擇影像',
  '記錄實測體溫、發作時間及感染風險；未發燒不能排除嚴重感染。',('fever','dyspnea')),
 ('skin_pruritus','皮膚搔癢','感染與全身','突然、漸進、持續、反覆','局部、廣泛、夜間加劇、皮疹伴隨',
  '黃疸、發燒、體重減輕、呼吸困難','新增藥物、腎臟疾病、肝膽疾病','皮膚剝落、黏膜受累、鞏膜黃染',
  '呼吸困難、低血壓、皮膚剝落或黏膜受累','Dermatitis; Drug eruption; Cholestasis; Uremic pruritus',
  'Anaphylaxis; Severe cutaneous adverse reaction; Biliary obstruction',
  'blood_cbc1 blood_renal blood_liver blood_bil1','依臨床線索選擇影像',
  '記錄分布、是否有皮疹、藥物時間與全身症狀；未知資料不能當陰性。',('skin_rash','jaundice')),
 ('generalized_edema','全身腫脹','感染與全身','突然、漸進、持續、反覆','臉部、上肢、下肢、腹部',
  '呼吸喘、尿量減少、發燒、皮膚搔癢','心臟疾病、腎臟疾病、肝臟疾病','周邊水腫、呼吸窘迫、低灌流徵象',
  '呼吸窘迫、血流動力不穩、快速進展', 'Heart failure; Kidney disease; Liver disease; Medication-associated edema',
  'Anaphylaxis; Pulmonary edema; Acute kidney injury',
  'blood_cbc1 blood_renal blood_liver blood_lyte1 urine','依臨床線索選擇影像',
  '記錄分布、起病、體重與尿量變化，並確認呼吸道及循環狀態。',('leg_edema','dyspnea')),
]
for _key, _label, _category, _course, _pattern, _associated, _history, _exam, _flags, _main, _must, _labs, _imaging, _hint, _related in _ADDITIONS:
    COMPLAINTS[_key] = module(_key, _label, _category,
        [h(_key, ('course', '發作與病程'), _course), h(_key, ('pattern', '表現與情境'), _pattern)],
        _associated, _history, _exam, _flags, _main, _must, _labs, _imaging, _hint,
        _related, [('details', '時間、程度及補充')])

# 原有合併入口及其資料鍵保留；新入口不推測舊答案的具體分項。
SPLIT_VARIANTS = {
    'cough': ('咳嗽', 'cough_hemoptysis', '記錄咳嗽時間、痰量及性質、血絲與呼吸變化。'),
    'hemoptysis': ('咳血', 'cough_hemoptysis', '區分咳血、鼻咽出血及吐血；記錄次數、量與氣道風險。'),
    'nausea': ('噁心', 'nausea_vomiting', '記錄噁心病程、進食與用藥關係及是否伴隨嘔吐。'),
    'vomiting': ('嘔吐', 'nausea_vomiting', '記錄嘔吐次數、量與性質、攝取與排便排氣。'),
    'vertigo': ('眩暈', 'dizziness', '記錄旋轉感、起始持續時間、誘發方式、步態及聽力。'),
    'presyncope': ('頭昏或快昏倒', 'dizziness', '記錄姿勢、前驅症狀、是否意識喪失、心悸與心電圖。'),
    'dysuria': ('排尿疼痛', 'urinary_symptoms', '記錄疼痛部位與病程、發燒、尿液變化及導尿史。'),
    'frequency_urgency': ('頻尿或急尿', 'urinary_symptoms', '區分排尿頻率增加與總尿量增加，記錄夜尿和伴隨症狀。'),
    'urinary_retention': ('排尿困難或尿滯留', 'urinary_symptoms', '記錄最後排尿時間、尿量、下腹膨隆與阻塞徵象。'),
    'oliguria': ('尿量減少或無尿', 'urinary_symptoms', '記錄尿量、時間、基線、攝取及是否能排出膀胱尿液。'),
    'hematuria': ('血尿', 'urinary_symptoms', '記錄肉眼或檢驗發現、時間、血塊、疼痛與抗凝藥。'),
    'back_pain': ('背痛', 'back_flank_pain', '記錄部位、外傷、神經症狀、會陰感覺及膀胱腸道功能。'),
    'flank_pain': ('側腰痛', 'back_flank_pain', '記錄側別、放射、發燒、排尿症狀及阻塞風險。'),
    'bloating': ('腹脹', 'abdominal_distension', '記錄發作時間、腹圍變化、嘔吐及最後排便排氣。'),
    'ascites': ('已知或疑似腹水', 'abdominal_distension', '記錄腹水證據、肝病、近期穿刺及感染或腎功能變化。'),
    'hematemesis': ('吐血或咖啡色嘔吐', 'gi_bleeding', '記錄出血外觀、量與次數、氣道情況及用藥。'),
    'melena': ('黑便', 'gi_bleeding', '記錄顏色、次數、量、近期用藥與循環症狀。'),
    'hematochezia': ('鮮血便或暗紅血便', 'gi_bleeding', '記錄血色、量、次數、腹痛與循環症狀。'),
    'anemia': ('貧血', 'anemia_bleeding_tendency', '記錄血紅素數值及時間、基線、出血及相關症狀。'),
    'bruising_bleeding': ('容易瘀青或出血', 'anemia_bleeding_tendency', '記錄出血位置、時間、程度、藥物與血球凝血結果。'),
    'joint_pain_only': ('關節痛', 'joint_pain', '記錄關節部位、數量、起病、外傷及活動受限。'),
    'joint_swelling': ('關節腫脹', 'joint_pain', '記錄關節部位、起病、紅熱、人工關節及近期處置。'),
    'unilateral_leg_swelling': ('單側下肢腫脹', 'leg_edema', '記錄側別、時間、疼痛、局部皮膚及血栓風險。'),
    'bilateral_leg_edema': ('雙側下肢水腫', 'leg_edema', '記錄時間、對稱性、呼吸症狀、用藥及基線。'),
    'leg_swelling_unspecified': ('下肢腫脹側別未知', 'leg_edema', '先確認單側或雙側、起始時間及疼痛。'),
}
for _key, (_label, _parent, _focus) in SPLIT_VARIANTS.items():
    _item = deepcopy(COMPLAINTS[_parent])
    _item['label'] = _label
    for _group in ('hpi', 'associated', 'history', 'exam'):
        for _i, _section in enumerate(_item[_group]):
            _section['key'] = f'split_{_parent}_{_group}_{_i}'
    _item['free_text'] = [('split_' + _parent + '_details', '共用時間、程度及補充')]
    _item['model_hint'] = _focus
    _item['related_complaints'] = [k for k in _item['related_complaints'] if k != _key]
    COMPLAINTS[_key] = _item

# 相近入口沿用對應領域的問診骨架，再加上獨立的主訴重點。
DERIVED_ENTRIES = {
    'wheezing': ('喘鳴', 'dyspnea', '記錄開始時間、呼吸功、既往氣喘或阻塞性肺病及暴露。'),
    'tachycardia': ('心跳過快', 'palpitation', '記錄心率、測量時間、心電圖、血壓、症狀及基線。'),
    'bradycardia': ('心跳過慢', 'palpitation', '記錄心率、測量時間、心電圖、血壓、症狀與相關藥物。'),
    'odynophagia': ('吞嚥疼痛', 'dysphagia', '區分吞嚥疼痛與吞嚥困難，記錄進食飲水及口水處理能力。'),
    'heartburn': ('胃灼熱或逆流', 'chest_pain', '記錄部位、時間、進食或活動關係及相關胸部症狀。'),
    'rectal_pain': ('肛門或直腸疼痛', 'gi_bleeding', '記錄疼痛時間、排便關聯、出血及局部腫脹。'),
    'abdominal_mass': ('腹部腫塊', 'abdominal_distension', '記錄發現時間、部位、變化、疼痛及相關檢查結果。'),
    'acute_behavior_change': ('記憶或行為急性改變', 'altered_consciousness', '記錄平時認知與功能、最後正常時間、變化速度及藥物。'),
    'generalized_motor_weakness': ('非單側肢體無力', 'weakness', '區分主觀疲倦與客觀肌力下降，記錄分布、進展及呼吸吞嚥功能。'),
    'involuntary_movement': ('不自主動作或顫抖', 'seizure', '記錄目擊動作、持續時間、意識狀態、誘因及藥物。'),
    'localized_inflammation': ('局部紅腫熱痛', 'wound', '記錄部位、起病、擴展速度、疼痛、傷口及循環狀態。'),
    'lymphadenopathy': ('淋巴結或頸部腫塊', 'fever', '記錄位置、出現時間、變化、疼痛、發燒及體重變化。'),
}
for _key, (_label, _parent, _focus) in DERIVED_ENTRIES.items():
    _item = deepcopy(COMPLAINTS[_parent])
    _item['label'] = _label
    for _group in ('hpi', 'associated', 'history', 'exam'):
        for _i, _section in enumerate(_item[_group]):
            _section['key'] = f'{_key}_{_group}_{_i}'
    _item['free_text'] = [(_key + '_details', '時間、程度及補充')]
    _item['model_hint'] = _focus
    _item['related_complaints'] = [k for k in _item['related_complaints'] if k != _key]
    COMPLAINTS[_key] = _item

# 對症狀差異較大的入口使用專屬候選，避免直接沿用不相符的父模組清單。
DIFFERENTIAL_OVERRIDES = {
    'cough': ('Respiratory infection; Asthma; Medication-associated cough', 'Pneumonia; Pulmonary embolism; Lung malignancy'),
    'hemoptysis': ('Respiratory infection; Bronchiectasis; Malignancy', 'Massive hemoptysis; Pulmonary embolism; Tuberculosis'),
    'nausea': ('Medication adverse effect; Gastroenteritis; Metabolic disturbance', 'Bowel obstruction; Diabetic ketoacidosis; Acute coronary syndrome'),
    'vomiting': ('Gastroenteritis; Medication adverse effect; Gastroparesis', 'Bowel obstruction; Diabetic ketoacidosis; Ectopic pregnancy'),
    'vertigo': ('Benign paroxysmal positional vertigo; Vestibular neuritis', 'Posterior circulation stroke; Intracranial hemorrhage'),
    'presyncope': ('Orthostatic hypotension; Vasovagal presyncope; Medication effect', 'Cardiac arrhythmia; Acute blood loss; Acute coronary syndrome'),
    'dysuria': ('Urinary tract infection; Urethritis; Urinary tract stone', 'Obstructed infected urinary tract; Sepsis'),
    'frequency_urgency': ('Urinary tract infection; Overactive bladder; Hyperglycemia', 'Urinary retention with infection; Severe hyperglycemia'),
    'urinary_retention': ('Bladder outlet obstruction; Medication effect; Neurogenic bladder', 'Obstructive kidney injury; Cauda equina syndrome; Obstructed infected urinary tract'),
    'oliguria': ('Volume depletion; Acute kidney injury; Urinary obstruction', 'Severe hyperkalemia; Obstructed infected urinary tract; Shock'),
    'hematuria': ('Urinary tract infection; Urinary tract stone; Malignancy', 'Clot retention; Obstructed infected urinary tract; Glomerulonephritis'),
    'back_pain': ('Musculoskeletal back pain; Vertebral fracture; Degenerative spine disease', 'Cauda equina syndrome; Spinal epidural abscess; Aortic aneurysm'),
    'flank_pain': ('Urinary tract stone; Pyelonephritis; Musculoskeletal pain', 'Obstructed infected urinary tract; Aortic aneurysm; Renal infarction'),
    'bloating': ('Constipation; Ascites; Bowel obstruction', 'Bowel ischemia; Perforated viscus; Spontaneous bacterial peritonitis'),
    'ascites': ('Cirrhosis-associated ascites; Malignant ascites; Cardiac ascites', 'Spontaneous bacterial peritonitis; Perforated viscus'),
    'hematemesis': ('Peptic ulcer bleeding; Variceal bleeding; Mallory-Weiss tear', 'Massive upper gastrointestinal hemorrhage; Variceal bleeding'),
    'melena': ('Peptic ulcer bleeding; Angiodysplasia; Gastrointestinal malignancy', 'Massive upper gastrointestinal hemorrhage; Variceal bleeding'),
    'hematochezia': ('Diverticular bleeding; Hemorrhoids; Angiodysplasia', 'Massive gastrointestinal hemorrhage; Ischemic colitis'),
    'anemia': ('Iron deficiency anemia; Anemia of chronic inflammation; Vitamin deficiency', 'Acute blood loss; Hemolysis; Acute leukemia'),
    'bruising_bleeding': ('Medication-associated bleeding; Thrombocytopenia; Coagulation disorder', 'Major hemorrhage; Thrombotic thrombocytopenic purpura; Acute leukemia'),
    'joint_pain_only': ('Osteoarthritis; Crystal-induced arthritis; Rheumatoid arthritis', 'Septic arthritis; Necrotizing soft tissue infection'),
    'joint_swelling': ('Crystal-induced arthritis; Rheumatoid arthritis; Traumatic joint injury', 'Septic arthritis; Necrotizing soft tissue infection'),
    'unilateral_leg_swelling': ('Venous insufficiency; Cellulitis; Local injury', 'Deep venous thrombosis; Necrotizing soft tissue infection'),
    'bilateral_leg_edema': ('Heart failure; Kidney disease; Medication-associated edema', 'Pulmonary edema; Acute kidney injury'),
    'leg_swelling_unspecified': ('Heart failure; Venous insufficiency; Medication-associated edema', 'Deep venous thrombosis; Pulmonary edema'),
    'bradycardia': ('Medication-associated bradycardia; Sinus node dysfunction; Hypothyroidism', 'High-grade atrioventricular block; Acute coronary syndrome; Hyperkalemia'),
    'odynophagia': ('Esophagitis; Oropharyngeal inflammation; Gastroesophageal reflux disease', 'Esophageal food impaction; Esophageal perforation'),
    'rectal_pain': ('Anal fissure; Hemorrhoids; Perianal abscess', 'Necrotizing soft tissue infection; Severe perianal infection'),
    'abdominal_mass': ('Abdominal wall lesion; Organ enlargement; Ascites', 'Abdominal aortic aneurysm; Abdominal malignancy; Bowel obstruction'),
}
for _key, (_main, _must) in DIFFERENTIAL_OVERRIDES.items():
    COMPLAINTS[_key]['differentials'] = {'main': _main.split('; '), 'must_not_miss': _must.split('; ')}

# 異常結果以觀察值為入口，不將異常本身推定為某種病因。
RESULT_ENTRIES = {
 'hypotension': ('低血壓','blood_cbc1 blood_renal blood_lyte1','Hypovolemia; Medication-associated hypotension; Infection','Sepsis; Hemorrhage; Cardiac arrhythmia','記錄血壓數值及時間、基線、症狀、出血及藥物。'),
 'high_blood_pressure': ('血壓升高','blood_renal blood_lyte1 blood_cardiac','Chronic hypertension; Pain-associated blood pressure elevation; Medication effect','Hypertensive emergency; Acute coronary syndrome; Aortic dissection','記錄重複血壓、時間、基線及胸痛、呼吸喘或神經症狀。'),
 'hypothermia': ('低體溫','blood_cbc1 blood_renal blood_lyte1 blood_other','Environmental exposure; Medication effect; Endocrine disorder','Sepsis; Hypoglycemia; Cardiac arrhythmia','記錄體溫、測量方法、時間、環境暴露與血糖。'),
 'leukocytosis': ('白血球升高','blood_cbc1 blood_cbc3 blood_cbc4','Infection; Inflammation; Medication effect','Sepsis; Hematologic malignancy','記錄數值、分類、時間、趨勢及感染或用藥線索。'),
 'leukopenia': ('白血球或中性球低下','blood_cbc1 blood_cbc3 blood_cbc4','Medication-associated cytopenia; Viral infection; Bone marrow disorder','Neutropenic sepsis; Acute leukemia','記錄白血球、中性球絕對數、時間及發燒或化療情況。'),
 'thrombocytopenia': ('血小板降低','blood_cbc1 blood_liver blood_coag','Medication-associated thrombocytopenia; Infection; Liver disease','Major bleeding; Thrombotic thrombocytopenic purpura; Disseminated intravascular coagulation','記錄血小板趨勢、出血、藥物、檢體與其他血球結果。'),
 'hemoglobin_drop': ('血紅素下降','blood_cbc1 blood_cbc2 blood_renal','Blood loss; Hemolysis; Reduced red cell production','Major hemorrhage; Hemolysis; Acute coronary syndrome','記錄血紅素前後值、時間、出血徵象、輸血及溶血檢驗。'),
 'hypernatremia': ('高血鈉','blood_renal blood_lyte1 blood_other','Water deficit; Renal water loss; Sodium gain','Severe symptomatic hypernatremia; Hypovolemic shock','記錄血鈉前後值及時間、血糖、輸入輸出及神經症狀。'),
 'hypokalemia': ('低血鉀','blood_renal blood_lyte1 blood_lyte2','Gastrointestinal potassium loss; Renal potassium loss; Medication effect','Cardiac arrhythmia; Severe muscle weakness','記錄血鉀及時間、心電圖、鎂值、腎功能、藥物及流失。'),
 'hypercalcemia': ('高血鈣','blood_renal blood_lyte2 blood_liver','Primary hyperparathyroidism; Malignancy-associated hypercalcemia; Medication effect','Severe symptomatic hypercalcemia; Cardiac arrhythmia','記錄總鈣、白蛋白或游離鈣、時間、腎功能與症狀。'),
 'hypocalcemia': ('低血鈣','blood_renal blood_lyte2 blood_liver','Vitamin D deficiency; Hypoparathyroidism; Kidney disease','Severe symptomatic hypocalcemia; Cardiac arrhythmia','記錄總鈣、白蛋白或游離鈣、鎂、心電圖及症狀。'),
 'metabolic_acidosis': ('代謝性酸中毒','blood_renal blood_lyte1 blood_gas blood_other','Kidney dysfunction; Gastrointestinal bicarbonate loss; Lactic acidosis','Diabetic ketoacidosis; Toxic ingestion; Shock','記錄血氣、電解質、乳酸、血糖、酮體、時間及既往值。'),
 'liver_enzymes_high': ('肝酵素上升','blood_cbc1 blood_liver blood_bil1 blood_coag','Viral hepatitis; Drug-induced liver injury; Biliary obstruction','Acute liver failure; Acute cholangitis; Ischemic hepatitis','記錄 AST、ALT、膽紅素、凝血、時間趨勢及藥物。'),
 'bilirubin_high': ('膽紅素上升','blood_cbc1 blood_liver blood_bil1 blood_coag','Biliary obstruction; Hepatocellular injury; Hemolysis','Acute cholangitis; Acute liver failure','記錄總與直接膽紅素、肝酵素、時間、發燒與疼痛。'),
 'creatinine_high': ('肌酸酐上升','blood_renal blood_lyte1 urine','Volume depletion; Medication-associated kidney injury; Urinary obstruction','Severe hyperkalemia; Obstructed infected urinary tract','記錄肌酸酐前後值、時間、尿量與用藥，不預設已符合急性腎損傷。'),
 'proteinuria': ('尿蛋白','blood_renal blood_liver urine','Transient proteinuria; Glomerular disease; Diabetic kidney disease','Rapidly progressive glomerulonephritis; Nephrotic syndrome with complications','記錄尿液檢驗種類、蛋白量、血尿、腎功能及時間。'),
 'abnormal_urine': ('尿液檢查異常','blood_renal urine','Urinary tract infection; Urinary contamination; Kidney disease','Obstructed infected urinary tract; Rapidly progressive glomerulonephritis','記錄具體尿液異常、採檢方式、症狀及腎功能。'),
 'coagulopathy': ('凝血功能異常','blood_cbc1 blood_liver blood_coag','Anticoagulant effect; Liver disease; Vitamin deficiency','Major bleeding; Disseminated intravascular coagulation','記錄 PT、INR、aPTT、時間、出血及抗凝藥。'),
 'high_lactate': ('乳酸上升','blood_cbc1 blood_renal blood_gas','Tissue hypoperfusion; Medication effect; Impaired lactate clearance','Sepsis; Shock; Mesenteric ischemia','記錄乳酸數值、採檢時間、趨勢與血流動力狀態。'),
 'troponin_high': ('心肌酵素上升','blood_cbc1 blood_renal blood_cardiac','Myocardial injury; Kidney disease; Tachyarrhythmia','Acute coronary syndrome; Myocarditis; Pulmonary embolism','記錄心肌酵素種類、數值與前後時間、症狀及心電圖。'),
 'positive_culture': ('培養陽性','blood_cbc1 blood_inflam blood_renal','True infection; Specimen contamination; Colonization','Bacteremia; Sepsis; Infective endocarditis','記錄採檢部位、採檢時間、菌種、培養狀態與臨床背景。'),
}
for _key, (_label, _labs, _main, _must, _focus) in RESULT_ENTRIES.items():
    COMPLAINTS[_key] = module(_key, _label, '異常檢驗',
        [h(_key, ('course', '發現情境與病程'), '偶然發現、新發、既往已知、近期變化'),
         h(_key, ('pattern', '資料狀態'), '有前次結果、有重複檢驗、採檢時間待確認')],
        '發燒、胸痛、呼吸喘、意識改變、出血', '近期藥物調整、近期感染、近期手術',
        '低灌流徵象、呼吸窘迫、局部神經缺損',
        '血流動力不穩、意識惡化、呼吸窘迫', _main, _must, _labs,
        '依臨床情況選擇檢查', _focus, ('weakness',), [('details', '數值、時間、前值與補充')])

OPEN_ENTRIES = {
    'other_complaint': ('其他主訴', '輸入病人或提供者描述的主訴、時間、程度與相關資料。'),
    'multiple_referral': ('多個問題或轉介評估', '記錄轉介原因、各問題與時間、已做檢查及未確認事項。'),
    'existing_condition_worse': ('既有疾病惡化', '記錄既有疾病、平時狀態、具體惡化表現、時間與已知結果。'),
}
for _key, (_label, _focus) in OPEN_ENTRIES.items():
    _item = module(_key, _label, '感染與全身',
        [h(_key, ('course', '發作與病程'), '突然、漸進、持續、反覆')],
        '發燒、胸痛、呼吸喘、意識改變、出血', '近期藥物調整、近期感染、近期手術',
        '低灌流徵象、呼吸窘迫、局部神經缺損',
        '血流動力不穩、意識惡化、呼吸窘迫', 'placeholder', 'placeholder',
        'blood_cbc1 blood_renal blood_lyte1', '依臨床線索選擇檢查', _focus,
        ('weakness',), [('details', '實際主訴或轉介原因及時間')])
    _item['differentials'] = {'main': [], 'must_not_miss': []}
    _item['open_entry'] = True
    COMPLAINTS[_key] = _item

COMPLAINT_ORDER = list(COMPLAINTS)
CATEGORY_ALIASES = {'low_oxygen': ('異常檢驗',), 'tachycardia': ('異常檢驗',), 'bradycardia': ('異常檢驗',)}

def in_category(key, category):
    return COMPLAINTS[key]['category'] == category or category in CATEGORY_ALIASES.get(key, ())

def validate(complaints=None):
    data = COMPLAINTS if complaints is None else complaints
    errors, seen = [], {}
    for key, m in data.items():
        def err(message): errors.append(f'{key}: {message}')
        if not re.fullmatch(r'[a-z0-9_]+', key): err('invalid module key')
        if len(m['label']) > 12 or m['category'] not in CATEGORIES: err('label or category')
        sections = sum((m[p] for p in ('hpi','associated','history','exam')), [])
        if len(sections) > 12: err('too many sections')
        options_seen = set()
        for s in sections:
            k = s['key']
            parent = SPLIT_VARIANTS[key][1] if key in SPLIT_VARIANTS else None
            allowed_prefix = 'split_' + parent + '_' if parent else key + '_'
            if not re.fullmatch(r'[a-z0-9_]+', k) or (key != 'abdominal_pain' and not k.startswith(allowed_prefix)): err('invalid section key '+k)
            if k in seen and (not parent or seen[k] != (parent, s)): err('duplicate key '+k)
            seen[k] = (parent, s)
            if s['type'] not in ('multi','single','tristate'): err('invalid type')
            if len(s['title']) > 40 or len(s['options']) > 20 or any(len(x)>40 for x in s['options']): err('section limits')
            if len(set(s['options'])) != len(s['options']): err('duplicate options')
            # 舊腹痛模板的「其他」及「不確定」分別屬不同問題，原樣保留。
            repeated = options_seen.intersection(s['options'])
            if key == 'abdominal_pain':
                repeated -= {'其他', '不確定'}
            if repeated: err('repeated option across sections')
            options_seen.update(s['options'])
            if s['type'] == 'tristate' and any(x not in ('無','否認','其他') and re.search(r'^(無|否認|未|沒有|不曾|不會)', x) for x in s['options']): err('negative tristate option')
        if len(m['free_text']) > 5: err('too many free text fields')
        for k, label in m['free_text']:
            parent = SPLIT_VARIANTS[key][1] if key in SPLIT_VARIANTS else None
            shared = parent and k == 'split_' + parent + '_details'
            if not re.fullmatch(r'[a-z0-9_]+', k) or (key != 'abdominal_pain' and not (k.startswith(key+'_') or shared)) or len(label)>40: err('invalid free text')
            if k in seen and (not shared or seen[k] != (parent, label)): err('duplicate key '+k)
            seen[k] = (parent if shared else None, label)
        if set(m['suggested_labs']) - LAB_KEYS: err('unknown labs')
        if not m.get('open_entry') and not all(m['differentials'].get(x) for x in ('main','must_not_miss')): err('missing differential')
        if m['review_status'] != 'needs_human_review' or len(m['model_hint']) > 150: err('review status or hint')
        if not m['red_flags'] or any(not x for x in m['red_flags']): err('missing red flags')
        if any(k not in data for k in m['related_complaints']): err('unknown related complaint')
    return errors

# 審閱補充：提示是待確認問題，不是病人資料或完整排除清單。
REVIEW_PROMPTS = {
    'chest_discomfort': '記錄症狀起始及持續時間、誘發因素、心血管病史及心電圖。',
    'low_oxygen': '記錄平時與目前血氧、測量時間、氧氣設備及流量，以及變化速度。',
    'hypoglycemia': '記錄血糖數值及時間、症狀、糖尿病藥物、攝取及是否反覆。',
    'speech_difficulty': '記錄最後正常時間、具體語言問題、血糖與症狀是否改善。',
    'numbness': '記錄分布、起始、最後正常時間、肌力及膀胱腸道變化。',
    'reduced_intake': '記錄平時與目前攝取量、時間、吞嚥情況及體重變化。',
    'constipation': '記錄平時與近期排便、最後排便排氣時間及腹部手術和藥物。',
    'gait_change': '記錄原有活動能力、起病時間及步態改變的具體表現。',
    'wound': '記錄傷口部位、時間、範圍、分泌物、疼痛及肢體循環。',
    'vision_change': '記錄最後正常時間、單眼或雙眼、視力變化及伴隨神經症狀。',
    'poor_oral_intake': '釐清不能進食飲水的原因、最後攝取、吞嚥及氣道狀態。',
    'chills': '記錄實測體溫、寒顫時間、免疫狀態及可能感染線索。',
    'skin_pruritus': '記錄搔癢分布、皮疹、新藥時間及肝腎相關資料。',
    'generalized_edema': '記錄分布、起始速度、體重、尿量與呼吸狀態。',
    'abdominal_pain': '起始與最劇烈時間、排便排氣、懷孕可能及婦科症狀；無典型壓痛仍不能排除嚴重病因。',
    'dyspnea': '平時與目前氧氣支持、惡化速度；考慮上呼吸道阻塞及過敏反應。',
    'fever': '免疫抑制、中性球低下、近期化療及感染源；沒有發燒仍可能有嚴重感染。',
    'chest_pain': '起始與持續時間、心血管病史、心電圖；壓痛或不典型症狀不能排除急性冠心症。',
    'altered_consciousness': '現場血糖、基線、最後正常時間、氧合通氣及藥物暴露；可能有多重病因。',
    'gi_bleeding': '肝硬化或靜脈曲張史、出血量與持續性、血型及交叉試驗；初始生命徵象可正常。',
    'syncope': '目擊經過、姿勢、運動中或仰臥發作、心臟病史與心電圖；前驅症狀不排除心因性原因。',
    'weakness': '區分疲倦、客觀肌力下降與局部缺損；記錄進展、吞嚥及呼吸肌功能、基線。',
    'dizziness': '持續時間、目前症狀、步態及聽力；沒有局部無力不排除後循環中風；眼球運動檢查須適當情境及受訓者。',
    'headache': '起病至最劇烈時間、新型態、免疫抑制或癌症、妊娠產後與血壓。',
    'focal_weakness': '最後正常時間、現場血糖、症狀改善時間；症狀改善仍需考慮中風或TIA。',
    'seizure': '每次持續時間、間隔是否恢復、目擊經過、妊娠產後及血糖。',
    'palpitation': '發作時心率或心電圖、心臟病、家族猝死與暈厥；非發作時心電圖正常不排除間歇心律不整。',
    'cough_hemoptysis': '區分咳嗽及咳血；記錄出血量、反覆情況、氣道、抗凝藥及鼻咽或消化道來源。',
    'leg_edema': '左右差異、起始速度、疼痛及局部感染；依情境評估血栓、全身與藥物原因。',
    'nausea_vomiting': '排便排氣、攝取與尿量、懷孕可能、糖尿病及SGLT2抑制劑；血糖不高仍可能DKA。',
    'diarrhea': '次數、病程、水分流失、食物或接觸史、免疫抑制及抗生素；糞便檢驗依情境選擇。',
    'jaundice': '既往肝病、酒精及藥物、凝血與意識變化；注意急性肝衰竭及膽道感染。',
    'urinary_symptoms': '區分尿少、無尿與尿滯留；記錄發燒、單腎及阻塞風險，注意感染合併阻塞。',
    'back_flank_pain': '雙側神經症狀、會陰感覺及膀胱和腸道功能；注意脊椎與血管危險徵象。',
    'abdominal_distension': '肝硬化腹水非計畫性住院應評估診斷性腹水穿刺；SBP可無典型感染症狀。',
    'dysphagia': '起病時間、吞口水與氣道、固體液體先後變化；注意食物嵌塞或突發神經症狀。',
    'weight_loss': '原始與目前體重、時間、是否非預期；評估營養、吞嚥、精神及社會因素。',
    'anemia_bleeding_tendency': '基線及下降速度、活動性出血、血小板和溶血；鐵學與溶血檢驗另行記錄。',
    'skin_rash': '起疹與新藥時間、皮膚疼痛、黏膜及全身症狀；嚴重藥物反應不必等黏膜受累與剝落同時出現。',
    'joint_pain': '急性單關節腫痛、人工關節與關節液檢查；無發燒不能排除感染性關節炎。',
    'fall_elderly': '跌倒前症狀、頭部撞擊、抗凝藥、負重與基線功能；無目擊不可預設機械性跌倒。',
    'hyperglycemia': 'SGLT2抑制劑、胰島素、酮體、酸鹼及滲透壓；血糖不高仍可能DKA。',
    'hyponatremia': '前次鈉值及時間、血糖、血清與尿滲透壓、尿鈉、藥物、症狀及變化速度。',
    'hyperkalemia': '鉀值及時間、腎功能、透析、藥物、心電圖；正常心電圖不排除危險高血鉀。',
    'acute_kidney_injury': '基線肌酸酐及時間、尿量趨勢、容量、藥物與尿檢；注意阻塞合併感染、高鉀及肺水腫。',
}
REVIEW_PROMPTS.update({k: focus for k, (_, _, focus) in SPLIT_VARIANTS.items()})
REVIEW_PROMPTS.update({k: focus for k, (_, _, focus) in DERIVED_ENTRIES.items()})
REVIEW_PROMPTS.update({k: spec[4] for k, spec in RESULT_ENTRIES.items()})
REVIEW_PROMPTS.update({k: focus for k, (_, focus) in OPEN_ENTRIES.items()})
for _key, _prompt in REVIEW_PROMPTS.items():
    COMPLAINTS[_key]['review_prompt'] = _prompt
    COMPLAINTS[_key]['free_text'].append((_key + '_review', '重要細節及檢查時間／前值'))
COMPLAINTS['joint_pain']['red_flags'].append('急性單關節腫痛，即使無發燒')
COMPLAINTS['skin_rash']['red_flags'].append('皮膚疼痛、黏膜受累或剝落，疑嚴重藥物反應')
COMPLAINTS['abdominal_distension']['model_hint'] = '區分腹水、腸道脹氣及阻塞；肝硬化腹水非計畫性住院應評估診斷性腹水穿刺，即使無典型感染症狀。'
# 同一組細分入口必須保持相同的共用選項。
for _entry in ('cough', 'hemoptysis'):
    COMPLAINTS[_entry]['hpi'][1]['options'].extend(['咳痰量增加', '痰色改變'])
COMPLAINTS['constipation']['hpi'][1]['options'].extend(['停止排便', '停止排氣'])
for _entry in ('bloating', 'ascites'):
    COMPLAINTS[_entry]['hpi'][1]['options'].extend(['停止排便', '停止排氣'])

# ---- 介面整合（Claude Code 2026-12-15）----
# 本工具沒有欄位的檢查：只作提醒，摘要中標示「未設欄位、結果未知」，不可視為已納入或正常。
UNCOVERED_TESTS = {
    'chest_pain': ['心電圖'], 'syncope': ['心電圖'], 'palpitation': ['心電圖'], 'hyperkalemia': ['心電圖'],
    'hypokalemia': ['心電圖'], 'hypocalcemia': ['心電圖'], 'hypercalcemia': ['游離鈣'],
    'chest_discomfort': ['心電圖'], 'high_blood_pressure': ['心電圖'], 'troponin_high': ['心電圖'],
    'gi_bleeding': ['血型及交叉試驗'], 'anemia_bleeding_tendency': ['血型及交叉試驗', '鐵學檢查', '溶血檢查（網狀紅血球、haptoglobin）'],
    'hyponatremia': ['血清滲透壓', '尿滲透壓', '尿鈉'], 'hyperglycemia': ['血清滲透壓'],
    'acute_kidney_injury': ['尿鈉', '尿肌酸酐'],
}
# 有欄位但不在抽血數值分組：提示到哪一區記錄。
ELSEWHERE_TESTS = {
    'fever': ['培養→「微生物培養」區', '快篩→「快篩」區'],
    'urinary_symptoms': ['尿液培養→「微生物培養」區', '尿 Nitrite→「抽血與尿液」區'],
    'abdominal_pain': ['驗孕→「抽血與尿液」區'], 'nausea_vomiting': ['驗孕→「抽血與尿液」區'],
}
for _key, (_, _parent, _) in {**SPLIT_VARIANTS, **DERIVED_ENTRIES}.items():
    if _parent in UNCOVERED_TESTS:
        UNCOVERED_TESTS[_key] = list(UNCOVERED_TESTS[_parent])
    if _parent in ELSEWHERE_TESTS:
        ELSEWHERE_TESTS[_key] = list(ELSEWHERE_TESTS[_parent])
# 主訴本身對應的症狀詞：其他模組把同一症狀標成「無」時列為需確認。
COMPLAINT_TERMS = {
    'abdominal_pain': ['腹痛'], 'dyspnea': ['呼吸喘'], 'fever': ['發燒'], 'chest_pain': ['胸痛'],
    'altered_consciousness': ['意識改變'], 'gi_bleeding': ['血便', '黑便', '吐血'], 'syncope': ['暈厥'],
    'dizziness': ['頭暈'], 'headache': ['頭痛'], 'focal_weakness': ['局部無力'], 'seizure': ['抽搐'],
    'palpitation': ['心悸'], 'cough_hemoptysis': ['咳嗽', '咳血'], 'leg_edema': ['下肢腫脹'],
    'nausea_vomiting': ['噁心', '嘔吐'], 'diarrhea': ['腹瀉'], 'jaundice': ['黃疸'],
    'urinary_symptoms': ['排尿症狀', '血尿'], 'back_flank_pain': ['側腹痛'], 'abdominal_distension': ['腹脹'],
    'dysphagia': ['吞嚥困難'], 'weight_loss': ['體重減輕'], 'skin_rash': ['皮疹'], 'joint_pain': ['關節痛'],
}
# 腹痛舊資料的 4 個 '_no' 夥伴區段沿用 SECTIONS；這兩個選項是「其他／不確定」，只能 未知 ↔ 有。
NOT_NEGATABLE = {'其他', '不確定'}

def sections(key):
    m = COMPLAINTS[key]
    return sum((m[p] for p in ('hpi', 'associated', 'history', 'exam')), [])

def find_section(section_key):
    for key in COMPLAINTS:
        for s in sections(key):
            if s['key'] == section_key:
                return key, s
    return None, None

def notes_fields(key):
    """補充說明表單欄位（≤5）。腹痛沿用舊欄位 pain／duration；所有主訴共用 other。"""
    if key == 'abdominal_pain':
        fields = [('pain', '疼痛分數 0–10'), ('duration', '發作時間及病程'), ('abdominal_pain_review', '重要細節及檢查時間／前值')]
    else:
        fields = list(COMPLAINTS[key]['free_text'])
    return fields + [('other', '其他補充及明確陰性（各主訴共用）')]

def free_text_keys():
    return {k for m in COMPLAINTS.values() for k, _ in m['free_text']}

def model_context(keys):
    """附在送模型的摘要之後；草稿提醒，不是病人資料。"""
    if not keys:
        return ''
    lines = ['\n\nCHIEF-COMPLAINT CHECKLIST (unvalidated draft reminders written in advance, NOT patient findings; '
             'use only to avoid omissions, never as evidence for or against a diagnosis. Lists are not exhaustive; '
             'tests depend on clinical context. A combined negative means each item was explicitly confirmed absent):']
    for key in keys:
        m = COMPLAINTS[key]
        if m.get('open_entry'):
            lines.append(f"- {m['label']}: No predefined diagnostic list. Assess the actual documented concern without assuming a cause. Note: {m['model_hint']}")
        else:
            lines.append(f"- {m['label']}: commonly considered {'; '.join(m['differentials']['main'])}. "
                         f"Must-not-miss candidates: {'; '.join(m['differentials']['must_not_miss'])}. Note: {m['model_hint']}")
        lines.append('  Additional review questions (not patient findings): ' + m['review_prompt'])
        if key in UNCOVERED_TESTS:
            lines.append(f"  Not captured by this form (result unknown unless written in notes): {'、'.join(UNCOVERED_TESTS[key])}")
    return '\n'.join(lines)
