import unittest
from intake import Intake, SECTIONS

class IntakeTest(unittest.TestCase):
    def test_unknown_is_not_negative_and_eight_dimensions_present(self):
        case = Intake()
        text = case.summary()
        self.assertIn("未知／未詢問", text)
        for label in ("L｜", "Q｜性質", "Q｜疼痛程度", "O｜", "P｜", "E｜", "R｜", "A｜"):
            self.assertIn(label, text)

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
        case.set_measurements({'bun':'25', 'creatinine':'1.2'}, '14:00')
        self.assertIn('BUN：25 mg/dL（時間：14:00）', case.summary())
        with self.assertRaises(ValueError):
            case.set_measurements({'bun':'30', 'creatinine':'nan'}, '15:00')
        self.assertEqual(case.measurements['bun']['value'], 25)
        case.set_measurements({'bun':''}, '')
        self.assertNotIn('BUN：', case.summary())

if __name__ == "__main__":
    unittest.main()
