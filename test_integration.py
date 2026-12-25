import json
import unittest
from model_runner import parse_answer

class ModelOutputTest(unittest.TestCase):
    def test_all_candidates_retained_and_sections_distinct(self):
        item = {'english_diagnosis':'Example', 'certainty':'possible', 'support':'input', 'missing':'unknown'}
        result = parse_answer(json.dumps({'main_differential':[item] * 10, 'must_not_miss':[item]}))
        self.assertEqual(len(result['main_differential']), 10)
        self.assertEqual(len(result['must_not_miss']), 1)

    def test_missing_section_is_failure_not_false_reassurance(self):
        with self.assertRaises(RuntimeError):
            parse_answer('{"main_differential": []}')

if __name__ == '__main__':
    unittest.main()
