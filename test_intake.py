import unittest
from intake import Intake, SECTIONS

class IntakeTest(unittest.TestCase):
    def test_unknown_is_not_negative_and_eight_dimensions_present(self):
        case = Intake()
        text = case.summary()
        # 摘要只列已填項目（使用者 2026-12-15）；未填不得變成否認
        self.assertIn("〔腹痛〕\n尚未填答（均為未知）", text)
        self.assertIn("未列出者為未知／未詢問，不能視為陰性", text)
        self.assertNotIn("否認", text)
        for key, option in (("location", "右上腹"), ("quality", "絞痛"), ("onset", "突發"), ("course", "持續"),
                            ("precipitating", "進食後發作"), ("exacerbating", "進食加劇"), ("relieving", "休息緩解"), ("associated", "發燒")):
            case.set_selection(key, [option])
        case.set_values({"pain": "6"})
        text = case.summary()
        for label in ("L｜", "Q｜性質", "Q｜疼痛程度", "O｜", "P｜", "E｜", "R｜", "A｜"):
            self.assertIn(label, text)
        self.assertNotIn("尚未填答", text)

    def test_selection_correction_and_validation(self):
        case = Intake()
        case.set_selection("location", ["右上腹"])
        case.set_selection("location", ["上腹"])
        self.assertNotIn("右上腹", case.summary())
        with self.assertRaises(ValueError):
            case.set_selection("radiation", ["無放射", "背部"])
        with self.assertRaises(ValueError):
            case.set_selection("location", ["錯誤"])

    def test_invalid_pain_does_not_save_other_values(self):
        case = Intake()
        for invalid in ("nan", "11", "-1", "abc"):
            with self.assertRaises(ValueError):
                case.set_values({"pain": invalid, "other": "不應保存"})
        self.assertEqual(case.values, {})
        case.set_values({"pain": "7", "other": "否認嘔吐"})
        self.assertIn("否認嘔吐", case.summary())

    def test_positive_negative_conflicts(self):
        case = Intake()
        case.set_selection('associated', ['嘔吐'])
        with self.assertRaises(ValueError):
            case.set_selection('associated_no', ['嘔吐'])
        case.set_selection('associated', [])
        case.set_selection('associated_no', ['嘔吐'])
        self.assertIn('明確否認：伴隨症狀：嘔吐', case.summary())

    def test_measurement_units_time_and_atomic_rejection(self):
        case = Intake()
        case.set_measurements({'bun':'25', 'creatinine':'1.2'})
        self.assertIn('BUN：25 mg/dL\n', case.summary())
        self.assertNotIn('時間：', case.summary())
        with self.assertRaises(ValueError):
            case.set_measurements({'bun':'30', 'creatinine':'nan'})
        self.assertEqual(case.measurements['bun']['value'], 25)
        case.set_measurements({'bun':''})
        self.assertNotIn('BUN：', case.summary())

    def test_pmh_clickable_and_surgery_meds_allergy_default_none(self):
        case = Intake()
        text = case.summary()
        for line in ('手術史：無', '用藥：無', '過敏：無'):
            self.assertNotIn(line, text)
        case.set_selection('pmh_chronic', ['高血壓', '糖尿病'])
        case.set_selection('pmh_cancer', ['肝癌'])
        case.set_values({'allergy': 'penicillin 起疹', 'disease_history': 'HCC s/p TACE'})
        text = case.summary()
        self.assertIn('疾病史｜慢性病：高血壓、糖尿病', text)
        self.assertIn('疾病史｜癌症：肝癌', text)
        self.assertIn('過敏：penicillin 起疹', text)
        self.assertIn('其他疾病／癌症細節：HCC s/p TACE', text)
        case.set_values({'allergy': ''})
        self.assertNotIn('過敏：無', case.summary())
        with self.assertRaises(ValueError):
            case.set_selection('pmh_chronic', ['不存在'])

    def test_abdominal_surgery_overrides_default_no_surgery(self):
        case = Intake()
        case.set_selection('history', ['腹部手術'])
        self.assertIn('手術史：有腹部手術（細節未填）', case.summary())

    def test_social_history_abc_substance(self):
        case = Intake()
        for line in ('Alcohol: 未知／未詢問', 'Betel nut: 未知／未詢問', 'Cigarette: 未知／未詢問', 'Substance use: 未知／未詢問'):
            self.assertIn(line, case.summary())
        case.set_social('alcohol', 'quit', '5')
        case.set_social('betel', 'denied')
        case.set_social('cigarette', 'current smoker', '1 PPD × 30 years')
        case.set_social('substance', 'other', 'occasional cannabis')
        text = case.summary()
        for line in ('Alcohol: quit for 5 years', 'Betel nut: denied',
                     'Cigarette: current smoker (1 PPD × 30 years)', 'Substance use: occasional cannabis'):
            self.assertIn(line, text)
        with self.assertRaises(ValueError):
            case.set_social('alcohol', 'quit', '')
        self.assertIn('Alcohol: quit for 5 years', case.summary())
        case.set_social('alcohol', 'denied')
        self.assertIn('Alcohol: denied', case.summary())
        with self.assertRaises(ValueError):
            case.set_social('alcohol', 'invalid')

    def test_disease_treatments(self):
        from intake import TREATMENTS
        self.assertIn('s/p TACE', TREATMENTS['肝癌'])
        self.assertNotIn('s/p TACE', TREATMENTS['肺癌'])
        self.assertTrue(all(len(v) <= 24 for v in TREATMENTS.values()))
        case = Intake()
        with self.assertRaises(ValueError):
            case.set_treatment('糖尿病', ['Insulin'])
        case.set_selection('pmh_chronic', ['糖尿病', '冠心病'])
        case.set_selection('pmh_cancer', ['肝癌'])
        case.set_treatment('糖尿病', ['Insulin', 'OHA'])
        case.set_treatment('肝癌', ['s/p TACE'], 'BCLC B, 2023')
        with self.assertRaises(ValueError):
            case.set_treatment('冠心病', ['HD'])
        text = case.summary()
        self.assertIn('疾病史｜慢性病：糖尿病（OHA、Insulin）、冠心病', text)
        self.assertIn('疾病史｜癌症：肝癌（s/p TACE、BCLC B, 2023）', text)
        case.set_selection('pmh_chronic', ['冠心病'])
        self.assertNotIn('糖尿病', case.treatments)
        case.set_treatment('肝癌', [], '')
        self.assertIn('疾病史｜癌症：肝癌\n', case.summary())

    def test_tocc_defaults_denied(self):
        case = Intake()
        for line in ('Travel: 未知／未詢問', 'Occupation: 未知／未詢問', 'Contact: 未知／未詢問', 'Cluster: 未知／未詢問'):
            self.assertIn(line, case.summary())
        case.set_social('travel', 'overseas travel', 'Vietnam, 2 weeks ago')
        case.set_social('occupation', 'other', 'poultry farmer')
        case.set_social('contact', 'TB contact')
        text = case.summary()
        for line in ('Travel: overseas travel (Vietnam, 2 weeks ago)', 'Occupation: poultry farmer', 'Contact: TB contact', 'Cluster: 未知／未詢問'):
            self.assertIn(line, text)
        self.assertLess(text.index('【TOCC】'), text.index('Travel:'))
        with self.assertRaises(ValueError):
            case.set_social('travel', 'overseas travel', '')

    def test_lab_groups_and_qualitative(self):
        from discord_prototype import GROUPS
        from intake import MEASURES
        self.assertTrue(all(len(keys) <= 5 for _, keys in GROUPS.values()))
        blood = [k for name, (_, keys) in GROUPS.items() if name.startswith('blood') or name == 'urine' for k in keys]
        lab_keys = [k for k in MEASURES if k not in ('age', 'sbp', 'dbp', 'hr', 'rr', 'temperature', 'spo2')]
        self.assertEqual(sorted(blood), sorted(lab_keys))
        self.assertNotIn('ckmb', MEASURES)
        case = Intake()
        case.set_measurements({'ph': '7.31', 'inr': '1.4', 'lactate': '3.2', 'glucose': '250'})
        case.set_qualitative('nitrite', '陽性')
        case.set_qualitative('pregnancy', '陰性')
        text = case.summary()
        for line in ('- pH：7.31\n', '- INR：1.4\n', '- Lactate：3.2 mmol/L', '- Glucose：250 mg/dL',
                     '- 尿 Nitrite：陽性', '- 驗孕：陰性'):
            self.assertIn(line, text)
        self.assertNotIn('尿 Ketone', text)
        case.set_qualitative('nitrite', None)
        self.assertNotIn('Nitrite', case.summary())
        with self.assertRaises(ValueError):
            case.set_qualitative('nitrite', '弱陽性')

    def test_culture_validation(self):
        case = Intake()
        self.assertNotIn('微生物培養', case.summary())
        with self.assertRaises(ValueError):
            case.set_culture('blood_culture', 'positive', '')
        with self.assertRaises(ValueError):
            case.set_culture('other_culture', 'pending', '')
        case.set_culture('other_culture', 'pending', 'ascites')
        case.set_culture('sputum_culture', 'negative')
        text = case.summary()
        self.assertIn('Other culture: pending (ascites)', text)
        self.assertIn('Sputum culture: no growth', text)
        case.set_culture('sputum_culture', 'not_sent')
        self.assertNotIn('Sputum', case.summary())

    def test_cbc_items_in_user_order(self):
        from intake import MEASURES
        cbc = ['WBC', 'RBC', 'Hb', 'Hct', 'MCV', 'MCH', 'MCHC', 'Platelet', 'Neutrophil', 'Band', 'Lymphocyte', 'Monocyte', 'Eosinophil', 'Basophil']
        labels = [MEASURES[k][0] for k in MEASURES]
        self.assertEqual(labels[labels.index('WBC'):labels.index('WBC') + 14], cbc)
        case = Intake()
        case.set_measurements({'platelets': '150', 'mcv': '88', 'wbc': '9'})
        text = case.summary()
        self.assertLess(text.index('WBC'), text.index('MCV'))
        self.assertLess(text.index('MCV'), text.index('Platelet'))

if __name__ == "__main__":
    unittest.main()
