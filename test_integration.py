import json
import subprocess
import unittest
from model_runner import parse_answer

class CompassTest(unittest.TestCase):
    def run_bridge(self, request):
        return subprocess.run(['node', 'compass_bridge.mjs'], input=json.dumps(request), text=True, capture_output=True)

    def test_complete_bisap_and_missing_data(self):
        request = {'tool':'bisap', 'confirmed_pancreatitis':True, 'within24':True, 'values':{'age':'65','bun':'30','gcs':'15','sirs':'yes','effusion':'no'}}
        result = self.run_bridge(request)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)['score']['min'], 3)
        request['values'].pop('bun')
        score = json.loads(self.run_bridge(request).stdout)['score']
        self.assertFalse(score['complete'])
        self.assertIn('BUN >25 mg/dL', score['missing'])

    def test_requires_explicit_applicability(self):
        result = self.run_bridge({'tool':'bisap','confirmed_pancreatitis':False,'within24':True,'values':{}})
        self.assertNotEqual(result.returncode, 0)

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
