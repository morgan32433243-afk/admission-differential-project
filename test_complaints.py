from copy import deepcopy
import complaints as c
from intake import SECTIONS
from discord_prototype import GROUPS


def test_validate_and_groups():
    assert c.validate() == []
    assert all(set(m['suggested_labs']) <= set(GROUPS) for m in c.COMPLAINTS.values())
    assert c.COMPLAINT_ORDER == list(c.COMPLAINTS)


def test_unique_keys_and_legacy_exception():
    seen = set()
    for key, m in c.COMPLAINTS.items():
        for s in sum((m[p] for p in ('hpi','associated','history','exam')), []):
            assert key == 'abdominal_pain' or s['key'].startswith(key + '_')
            assert s['key'] not in seen
            seen.add(s['key'])
        for field, _ in m['free_text']:
            assert field.startswith(key + '_')
            assert field not in seen
            seen.add(field)


def test_abdominal_legacy_content():
    expected = [x for x in SECTIONS if x[0] not in ('pmh_chronic','pmh_cancer')]
    abdomen = c.COMPLAINTS['abdominal_pain']
    assert abdomen['legacy_sections'] == expected
    for s in sum((abdomen[p] for p in ('hpi','associated','history','exam')), []):
        original = next(x for x in expected if x[0] == s['key'])
        assert (s['title'], s['options']) == (original[1], original[2])
    assert [x[0] for x in expected[-3:]] == ['associated_no','history_no','exam_no']


def test_all_modules_are_drafts():
    assert len(c.COMPLAINTS) == 31
    for m in c.COMPLAINTS.values():
        assert m['differentials']['main'] and m['differentials']['must_not_miss']
        assert m['review_status'] == 'needs_human_review'
        assert m['related_complaints']

def test_review_questions_are_available_in_form_and_model_context():
    assert set(c.REVIEW_PROMPTS) == set(c.COMPLAINTS)
    for key, module in c.COMPLAINTS.items():
        assert (key + '_review', '重要細節及檢查時間／前值') in c.notes_fields(key)
        assert module['review_prompt'] in c.model_context([key])
    assert '即使無典型感染症狀' in c.model_context(['abdominal_distension'])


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
