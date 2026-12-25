from copy import deepcopy
import complaints as c
from intake import SECTIONS
from discord_prototype import GROUPS


def test_validate_and_groups():
    assert c.validate() == []
    assert all(set(m['suggested_labs']) <= set(GROUPS) for m in c.COMPLAINTS.values())
    assert c.COMPLAINT_ORDER == list(c.COMPLAINTS)


def test_unique_keys_and_legacy_exception():
    seen = {}
    for key, m in c.COMPLAINTS.items():
        for s in sum((m[p] for p in ('hpi','associated','history','exam')), []):
            parent = c.SPLIT_VARIANTS[key][1] if key in c.SPLIT_VARIANTS else None
            assert key == 'abdominal_pain' or s['key'].startswith(('split_' + parent + '_') if parent else (key + '_'))
            assert s['key'] not in seen or seen[s['key']] == parent
            seen[s['key']] = parent
        for field, _ in m['free_text']:
            parent = c.SPLIT_VARIANTS[key][1] if key in c.SPLIT_VARIANTS else None
            shared = parent and field == 'split_' + parent + '_details'
            assert field.startswith(key + '_') or shared
            assert field not in seen or (shared and seen[field] == parent)
            seen[field] = parent if shared else None


def test_abdominal_legacy_content():
    expected = [x for x in SECTIONS if x[0] not in ('pmh_chronic','pmh_cancer')]
    abdomen = c.COMPLAINTS['abdominal_pain']
    assert abdomen['legacy_sections'] == expected
    for s in sum((abdomen[p] for p in ('hpi','associated','history','exam')), []):
        original = next(x for x in expected if x[0] == s['key'])
        assert (s['title'], s['options']) == (original[1], original[2])
    assert [x[0] for x in expected[-3:]] == ['associated_no','history_no','exam_no']


def test_all_modules_are_drafts():
    assert len(c.COMPLAINTS) == 106
    for m in c.COMPLAINTS.values():
        assert m.get('open_entry') or (m['differentials']['main'] and m['differentials']['must_not_miss'])
        assert m['review_status'] == 'needs_human_review'
        assert m['related_complaints']

def test_review_questions_are_available_in_form_and_model_context():
    assert set(c.REVIEW_PROMPTS) == set(c.COMPLAINTS)
    for key, module in c.COMPLAINTS.items():
        assert (key + '_review', '重要細節及檢查時間／前值') in c.notes_fields(key)
        assert module['review_prompt'] in c.model_context([key])
    assert '即使無典型感染症狀' in c.model_context(['abdominal_distension'])

def test_split_variants_keep_legacy_data_and_missing_test_reminders():
    from intake import Intake
    case = Intake()
    case.set_complaints(['gi_bleeding'])
    section = c.sections('gi_bleeding')[0]
    case.set_selection(section['key'], [section['options'][0]])
    before = dict(case.selections)
    case.set_complaints(['hematemesis'])
    assert case.selections == before
    assert not case.answered('hematemesis')
    assert '血型及交叉試驗' in c.UNCOVERED_TESTS['hematemesis']
    case.set_complaints(['gi_bleeding'])
    assert case.selections == before

def test_split_siblings_share_answers_without_changing_legacy():
    from intake import Intake
    case = Intake()
    case.set_complaints(['nausea', 'vomiting'])
    shared = c.sections('nausea')[0]
    assert shared['key'] == c.sections('vomiting')[0]['key']
    case.set_selection(shared['key'], [shared['options'][0]])
    assert case.answered('nausea') and case.answered('vomiting')
    assert case.summary().count(shared['title'] + '：') == 1
    assert '共用問診見前述相關主訴' in case.summary()
    assert not case.answered('nausea_vomiting')

def test_shared_category_entry_and_open_entry_context():
    assert c.in_category('tachycardia', '心肺')
    assert c.in_category('tachycardia', '異常檢驗')
    assert c.in_category('low_oxygen', '異常檢驗')
    context = c.model_context(['other_complaint'])
    assert 'No predefined diagnostic list' in context
    assert 'placeholder' not in context

def test_requested_expansion_is_selectable_without_restoring_old_labels():
    expected = {
        'wheezing', 'tachycardia', 'bradycardia', 'chest_discomfort', 'low_oxygen',
        'poor_oral_intake', 'odynophagia', 'heartburn', 'rectal_pain', 'abdominal_mass',
        'vision_change', 'acute_behavior_change', 'generalized_motor_weakness',
        'involuntary_movement', 'chills', 'localized_inflammation', 'skin_pruritus',
        'lymphadenopathy', 'generalized_edema', 'hypotension', 'high_blood_pressure',
        'hypothermia', 'leukocytosis', 'leukopenia', 'thrombocytopenia', 'hemoglobin_drop',
        'hypernatremia', 'hypokalemia', 'hypercalcemia', 'hypocalcemia', 'metabolic_acidosis',
        'liver_enzymes_high', 'bilirubin_high', 'creatinine_high', 'proteinuria',
        'abnormal_urine', 'coagulopathy', 'high_lactate', 'troponin_high', 'positive_culture',
        'other_complaint', 'multiple_referral', 'existing_condition_worse',
    }
    assert expected <= set(c.COMPLAINTS)
    assert all(key in c.COMPLAINT_ORDER for key in expected)
    assert set(c.SPLIT_VARIANTS) <= set(c.COMPLAINT_ORDER)

def test_expanded_multi_complaint_summary_and_model_context():
    from intake import Intake
    case = Intake()
    case.set_complaints(['cough', 'hemoptysis', 'hypokalemia', 'other_complaint'])
    common = c.sections('cough')[0]
    case.set_selection(common['key'], [common['options'][0]])
    case.set_values({'other_complaint_details': '虛構案例：另有病人描述的問題'})
    summary = case.summary()
    assert '主訴：咳嗽、咳血、低血鉀、其他主訴' in summary
    assert summary.count(common['title'] + '：') == 1
    assert '虛構案例：另有病人描述的問題' in summary
    context = c.model_context(case.complaints)
    assert 'Cardiac arrhythmia' in context
    assert 'No predefined diagnostic list' in context
    assert 'placeholder' not in context


def test_abnormal_results_include_context_and_existing_groups():
    for key in ('hyperglycemia', 'hyponatremia', 'hyperkalemia', 'acute_kidney_injury'):
        module = c.COMPLAINTS[key]
        assert module['category'] == '異常檢驗'
        assert module['hpi'][0]['title'] == '發現情境與病程'
        assert module['hpi'][1]['title'] == '症狀與可能原因'
        assert {'blood_renal', 'blood_lyte1'} <= set(module['suggested_labs'])


def test_validation_detects_bad_data():
    m = deepcopy(c.COMPLAINTS['dyspnea'])
    m['associated'][0]['options'].append('沒有發燒')
    m['suggested_labs'].append('invented_lab')
    m['free_text'].append(('wrong', 'X' * 41))
    errors = c.validate({'dyspnea': m})
    assert any('negative tristate' in e for e in errors)
    assert any('unknown labs' in e for e in errors)
    assert any('invalid free text' in e for e in errors)


def test_validation_enforces_section_limits_and_cross_section_duplicates():
    m = deepcopy(c.COMPLAINTS['dyspnea'])
    m['hpi'][0]['options'].extend(['選項' + str(i) for i in range(21)])
    m['hpi'][1]['options'].append(m['hpi'][0]['options'][0])
    errors = c.validate({'dyspnea': m})
    assert any('section limits' in e for e in errors)
    assert any('repeated option across sections' in e for e in errors)
