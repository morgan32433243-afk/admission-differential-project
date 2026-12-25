import asyncio, json, re, subprocess, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import compass, compass_catalogue as catalogue, compass_history as history, intake, compass_ui, complaints, email_flow
from discord_prototype import IntakeView
from intake import Intake


def dx(name, certainty='suspected'):
    return {'english_diagnosis': name, 'certainty': certainty, 'support': 's', 'missing': 'm'}


def tools(*items):
    return list(compass.recommend({'main_differential': list(items), 'must_not_miss': []}))


def case(*keys, **measures):
    c = Intake(); c.set_complaints(list(keys)); c.set_measurements({k: str(v) for k, v in measures.items()})
    return c


def fill(draft, **values):
    for key, value in values.items():
        f = draft.field(key)
        if f.kind == 'num': draft.number(key, str(value))
        else: draft._set(key, value)
    return draft


def score(report, title):
    return re.search('▸ ' + re.escape(title) + r'[^\n]*：([^\n]+)', report).group(1)


class Recommend(unittest.TestCase):
    def test_expected_names(self):
        for name, expected in {
            'Acute pulmonary embolism': ['wells_pe', 'perc'], 'Suspected PE': ['wells_pe', 'perc'],
            'Community-acquired pneumonia': ['psi', 'cap'], 'Community-acquired pneumonia requiring hospitalization': ['psi', 'cap'],
            'Non-ST-elevation myocardial infarction (NSTEMI)': ['heart', 'timi'], 'Acute coronary syndrome (STEMI/NSTEMI)': ['heart', 'timi'],
            'Unstable angina': ['heart', 'timi'], 'Upper gastrointestinal bleeding': ['ugib'], 'Peptic ulcer bleeding': ['ugib'],
            'Bleeding duodenal ulcer': ['ugib'], 'Esophageal variceal hemorrhage': ['ugib'], 'Esophageal varices with bleeding': ['ugib'],
            'Acute gallstone pancreatitis': ['bisap'], 'Acute on chronic pancreatitis': ['bisap'],
            # names returned by the real models on 2026-12-25
            'Acute cholangitis with possible biliary pancreatitis': ['bisap'], 'Esophagogastric variceal bleeding': ['ugib'],
            'Acute myocardial ischemia or infarction, including supply-demand mismatch': ['heart', 'timi'],
        }.items():
            with self.subTest(name): self.assertEqual(tools(dx(name)), expected)

    def test_unrelated_or_unsuitable_names(self):
        for name in ('Septic pulmonary emboli', 'Hospital-acquired pneumonia', 'Pneumocystis pneumonia', 'ST-elevation myocardial infarction',
                     'STEMI', 'ST-segment elevation myocardial infarction', 'Lower gastrointestinal bleeding', 'Chronic pancreatitis',
                     'Autoimmune pancreatitis', 'Peptic ulcer disease', 'Hypoperfusion', 'Pericarditis', 'Pneumothorax',
                     'Postoperative pneumonia, with or without parapneumonic effusion', 'Pancreatitis-associated visceral artery pseudoaneurysm rupture',
                     'Decompensated cirrhosis or acute-on-chronic liver failure precipitated by bleeding, infection, or pancreatitis'):
            with self.subTest(name): self.assertEqual(tools(dx(name)), [])

    def test_confirmed_drops_pretest_tools(self):
        self.assertEqual(tools(dx('Pulmonary embolism', 'confirmed'), dx('Pulmonary embolism')), [])
        self.assertEqual(tools(dx('NSTEMI', 'confirmed')), ['timi'])


class Prefill(unittest.TestCase):
    def test_unasked_stays_unknown(self):
        for key in compass.TOOLS:
            self.assertEqual(compass.Draft(key, case('fever'), ['x']).values, {}, key)

    def test_three_states_and_conflict(self):
        c = case('chest_pain', 'dyspnea')
        c.cycle_tristate('chest_pain_associated', '咳血')
        self.assertEqual(compass.Draft('wells_pe', c, []).values['hemoptysis'], 'yes')
        c.cycle_tristate('chest_pain_associated', '咳血')
        self.assertEqual(compass.Draft('wells_pe', c, []).values['hemoptysis'], 'no')
        c.cycle_tristate('dyspnea_associated', '咳血')
        d = compass.Draft('wells_pe', c, [])
        self.assertNotIn('hemoptysis', d.values); self.assertIn('矛盾', d.hints['hemoptysis'])

    def test_cancelled_complaint_not_used(self):
        c = case('dyspnea'); c.cycle_tristate('dyspnea_associated', '咳血'); c.set_complaints(['fever'])
        self.assertNotIn('hemoptysis', compass.Draft('wells_pe', c, []).values)

    def test_near_matches_are_hints(self):
        c = case('dyspnea', wbc=3.1); c.cycle_tristate('dyspnea_history', '近期手術'); c.cycle_tristate('dyspnea_history', '荷爾蒙使用')
        c.set_selection('pmh_cancer', ['肺癌']); c.set_selection('pmh_chronic', ['B型肝炎', '中風'])
        pe, perc, cap = (compass.Draft(k, c, []) for k in ('wells_pe', 'perc', 'cap'))
        for d, key in ((pe, 'immobile'), (pe, 'cancer'), (perc, 'estrogen'), (cap, 'leukopenia'),
                       (compass.Draft('psi', c, []), 'liver'), (compass.Draft('heart', c, []), 'atherosclerosis')):
            self.assertNotIn(key, d.values); self.assertTrue(d.hints[key], key)

    def test_disease_never_prefills_no(self):
        c = case('fever'); c.set_selection('pmh_chronic', ['心衰竭'])
        d = compass.Draft('psi', c, [])
        self.assertEqual((d.values.get('chf'), d.values.get('cvd'), d.values.get('liver')), ('yes', None, None))

    def test_ddimer_unit(self):
        self.assertEqual(compass.Draft('wells_pe', case('dyspnea', ddimer=0.55), []).values['dd'], 550)

    def test_option_names_still_exist_in_intake(self):
        names = {o for k in complaints.COMPLAINTS for s in complaints.sections(k) for o in s['options']}
        self.assertLessEqual({'血流動力不穩', '咳血', '意識改變', '單側腫脹', '黑便', '暈厥', '近期手術', '荷爾蒙使用', '久臥或長途旅行',
                              '近期手術或長途旅行', '下肢腫脹'}, names)


class Calculate(unittest.TestCase):
    """Expected values are worked out by hand from each score's published items."""
    def test_wells(self):
        d = fill(compass.Draft('wells_pe', case('dyspnea', age=60, hr=110, sbp=120), []), gate='yes', dvt='yes', likely='no', immobile='yes',
                 history='no', hemoptysis='no', cancer='no', unstable='no')
        self.assertEqual(score(d.calculate(), 'Wells PE'), '6 分')

    def test_perc_needs_both_gates(self):
        d = fill(compass.Draft('perc', case('dyspnea', age=35, hr=80, spo2=98, sbp=120), []), lowrisk='yes', unstable='no', leg='no',
                 hemoptysis='no', trauma='no', history='no', estrogen='no')
        with self.assertRaisesRegex(compass.CompassError, '室內空氣'): d.calculate()
        self.assertIn('符合此規則的完整前提', fill(d, roomair='yes').calculate())

    def test_curb65(self):
        d = fill(compass.Draft('cap', case('fever', age=70, rr=32, sbp=85, dbp=50, bun=30), []), gate='yes', confusion='yes')
        self.assertEqual(score(d.calculate(), 'CURB-65'), '5 分')

    def test_psi(self):  # 72 + CHF 10 = 82 → III
        c = case('fever', age=72, rr=24, sbp=128, temperature=38.4, hr=104, bun=28, sodium=136, glucose=150, hct=38, spo2=93)
        c.set_sex('男性'); c.set_selection('pmh_chronic', ['心衰竭'])
        d = fill(compass.Draft('psi', c, []), gate='yes', nursing='no', neoplastic='no', liver='no', cvd='no', renal='no', mental='no', effusion='no', ph=7.41)
        r = d.calculate(); self.assertEqual(score(r, 'PSI 總分'), '82 分'); self.assertIn('Class III', r)

    def test_heart_and_timi(self):  # 1 + 0 + 1 + 1 + 2
        c = case('chest_pain', age=55, troponin=60)
        d = fill(compass.Draft('heart', c, []), applicable='yes', atherosclerosis='no', history='1', ecg='0', risks=2, uln=14)
        self.assertEqual(score(d.calculate(), 'HEART'), '5 分')
        t = fill(compass.Draft('timi', case('chest_pain', age=70), []), applicable='yes', risk3='yes', stenosis='no', aspirin='yes', angina='yes', st='no', marker='yes')
        self.assertEqual(score(t.calculate(), 'TIMI'), '5 分')

    def test_gbs(self):  # BUN 28 mg/dL≈10 mmol/L 3 or 4, Hb 9 6, SBP 95 2, HR 1, melena 1
        c = case('melena', age=70, bun=40, hb=9, sbp=95, hr=110, albumin=2.8, inr=1.2); c.set_sex('男性')
        d = fill(compass.Draft('ugib', c, []), gate='yes', syncope='no', liver='no', failure='no', mental='no')
        self.assertEqual(d.values['melena'], 'yes')
        r = d.calculate(); self.assertEqual(score(r, 'Glasgow'), '14 分'); self.assertEqual(score(r, 'AIMS65'), '2 分')

    def test_bisap_and_missing_range(self):
        d = fill(compass.Draft('bisap', case('abdominal_pain', age=65, bun=30), []), gate='yes', within24='yes', gcs=15, sirs='yes', effusion='no')
        r = d.calculate(); self.assertEqual(score(r, 'BISAP'), '3 分'); self.assertNotIn('Atlanta 2012', r)
        d.cycle('effusion'); d._set('effusion', None)
        r = d.calculate(); self.assertIn('3–4 分', score(r, 'BISAP')); self.assertIn('未填（未當作否或正常）：肋膜積液', r)

    def test_all_tools_give_range_when_only_gates_answered(self):
        for key, tool in compass.TOOLS.items():
            r = fill(compass.Draft(key, case('fever'), ['x']), **{g.key: 'yes' for g in tool.gates}).calculate()
            self.assertRegex(r, r'\d+(\.\d)?–\d+', key); self.assertRegex(r, r'來源：Clinical Compass v[\d.]+（\w+）')

    def test_refusals(self):
        ok = SimpleNamespace(returncode=0, stdout='{"steps": [], "warnings": []}', stderr='')
        d = fill(compass.Draft('bisap', case('abdominal_pain', age=15), []), gate='yes', within24='yes')
        with self.assertRaisesRegex(compass.CompassError, '成人'): d.calculate()
        d = fill(compass.Draft('bisap', case('abdominal_pain', age=65), []), gate='yes', within24='yes')
        with self.assertRaisesRegex(compass.CompassError, '格式'): d.calculate(run=lambda *a, **k: ok)
        def slow(*a, **k): raise subprocess.TimeoutExpired('node', 10)
        with self.assertRaisesRegex(compass.CompassError, '沒有回應'): d.calculate(run=slow)
        for bad in ('abc', '2', '16', '14.5', 'nan'):
            with self.assertRaises(compass.CompassError): d.number('gcs', bad)

    def test_bridge_allow_list(self):
        for request in ({'tool': 'other', 'values': {}}, {'tool': 'constructor', 'values': {}}, {'tool': 'bisap', 'values': {'x': 1}}, {'tool': 'bisap'}):
            p = subprocess.run(['node', 'compass_bridge.mjs'], input=json.dumps(request), text=True, capture_output=True, cwd=Path(compass.__file__).parent)
            self.assertNotEqual(p.returncode, 0); self.assertEqual(p.stdout, '')


class Screens(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.sections = {'main_differential': [dx('Acute pancreatitis'), dx('Community-acquired pneumonia'), dx('Upper GI bleeding')],
                         'must_not_miss': [dx('Pulmonary embolism'), dx('Acute coronary syndrome')]}

    async def session(self):
        v = IntakeView(1); v.case = case('chest_pain', age=65, bun=30, troponin=20); v.reviewed_summary = v.case.summary()
        return compass_ui.Session(v, v.reviewed_summary, self.sections, 'claude')

    def click(self):
        return SimpleNamespace(user=SimpleNamespace(id=1), followup=SimpleNamespace(send=AsyncMock()),
                               response=SimpleNamespace(send_message=AsyncMock(), edit_message=AsyncMock(), defer=AsyncMock(), send_modal=AsyncMock()))

    def button(self, view, text):
        return next(i for i in view.children if text in (getattr(i, 'label', '') or ''))

    async def test_every_form_fits_discord(self):
        s = await self.session(); self.assertEqual(list(s.tools)[:8], list(compass.TOOLS))
        self.assertLess(len(compass_ui.ToolList(s).heading()), 2000)
        for key in compass.TOOLS:
            form = compass_ui.ToolForm(s, key); rows = form.to_components()
            self.assertLessEqual(len(rows), 5, key); self.assertTrue(all(len(r['components']) <= 5 for r in rows))
            self.assertIn('抽血要修改請回問診', form.heading(), key + ' heading truncated')
            nums = [f for f in form.draft.tool.fields if f.kind == 'num']; self.assertLessEqual(len(nums), 5)
            compass_ui.NumberModal(form, nums)

    async def test_calculate_edit_and_mail(self):
        s = await self.session(); form = compass_ui.ToolForm(s, 'bisap'); i = self.click()
        await self.button(form, '計算').callback(i); self.assertIn('未確認適用條件', i.followup.send.call_args.args[0]); self.assertEqual(s.results, {})
        for name in ('已診斷', '24h'): await self.button(form, name).callback(self.click())
        i = self.click(); await self.button(form, '計算').callback(i)
        self.assertIn('BISAP', s.results['bisap'])
        menu = compass_ui.ToolList(s); s.controller.send_result_email = AsyncMock()
        await self.button(menu, '寄送').callback(self.click())
        self.assertIn('BISAP', s.controller.send_result_email.call_args.kwargs['compass'])
        await self.button(form, 'SIRS').callback(self.click()); self.assertEqual(s.results, {})
        i = self.click(); await self.button(menu, '寄送').callback(i); self.assertIn('還沒有', i.response.send_message.call_args.args[0])

    async def test_changed_intake_blocks_everything(self):
        s = await self.session(); form = compass_ui.ToolForm(s, 'bisap'); s.controller.case.set_measurements({'bun': '10'})
        for name in ('已診斷', '計算'):
            i = self.click(); await self.button(form, name).callback(i)
            self.assertEqual(i.response.send_message.call_args.args[0], compass_ui.STALE)
        self.assertNotIn('gate', form.draft.values)

    async def test_offer(self):
        s = await self.session(); i = self.click()
        await compass_ui.offer(i, s.controller, s.snapshot, self.sections, 'claude'); self.assertIn('BISAP', i.followup.send.call_args.args[0])
        i = self.click(); await compass_ui.offer(i, s.controller, s.snapshot, {'main_differential': [dx('Costochondritis')], 'must_not_miss': []}, 'claude')
        self.assertIn('沒有對應', i.followup.send.call_args.args[0])
        with patch('compass_catalogue.load', side_effect=compass.CompassError), self.assertLogs('compass_ui'):
            self.assertEqual(len((await self.session()).all), 8)  # the hand-made forms still open
        with patch('compass_ui.Session', side_effect=RuntimeError), self.assertLogs('compass_ui'):
            i = self.click(); await compass_ui.offer(i, s.controller, s.snapshot, self.sections, 'claude')
        self.assertIn('不受影響', i.followup.send.call_args.args[0])


    def assert_discord_accepts(self, view, content, name):
        """The limits Discord enforces with a 400, which the user only sees as 'did not respond'."""
        rows = view.to_components(); self.assertTrue(1 <= len(rows) <= 5, name); self.assertTrue(1 <= len(content) <= 2000, name)
        ids = [c['custom_id'] for r in rows for c in r['components']]; self.assertEqual(len(ids), len(set(ids)), name)
        for r in rows:
            self.assertLessEqual(len(r['components']), 5, name)
            for c in r['components']:
                if c['type'] == 2: self.assertTrue(1 <= len(c['label']) <= 80, name); continue
                self.assertEqual(len(r['components']), 1, name); self.assertLessEqual(len(c.get('placeholder') or ''), 150, name)
                options = c['options']; values = [o['value'] for o in options]
                self.assertTrue(1 <= len(options) <= 25, name); self.assertEqual(len(values), len(set(values)), f'{name}: {values}')
                self.assertLessEqual(sum(bool(o.get('default')) for o in options), 1, name)
                for o in options:
                    self.assertTrue(1 <= len(o['value']) <= 100 and 1 <= len(o['label']) <= 100, name); self.assertLessEqual(len(o.get('description') or ''), 100, name)

    async def test_discord_accepts_every_form_empty_and_filled(self):
        s = await self.session(); self.assert_discord_accepts(compass_ui.ToolList(s), compass_ui.ToolList(s).heading(), 'list')
        for g in [None, *catalogue.GROUPS]: self.assert_discord_accepts(compass_ui.Browser(s, g), 'x', g)
        for key in s.all:
            for fill_in in (False, True):
                form = s.form(key)
                if fill_in:
                    for f in form.draft.tool.gates + form.draft.tool.fields:
                        if f.kind == 'num': form.draft.number(f.key, f'{f.limits[1]:.10g}')
                        elif f.kind != 'intake': form.draft._set(f.key, f.options[-1][0] if f.options else 'yes')
                for n in range(len(form.pages()) if hasattr(form, 'pages') else 1):
                    form.page = n; form.rebuild(); self.assert_discord_accepts(form, form.heading(), key)
                numbers = [f for f in form.draft.tool.fields if f.kind == 'num']
                for n in range(0, len(numbers), 5):
                    for item in compass_ui.NumberModal(form, numbers[n:n + 5]).children:
                        c = item.to_component_dict(); self.assertTrue(1 <= len(c['label']) <= 45, key); self.assertLessEqual(len(c.get('placeholder') or ''), 100, key)
                        self.assertLessEqual(len(c.get('value') or ''), 12, key)

    async def test_own_unknown_option_is_not_blank(self):
        s = await self.session(); form = s.form('sodium')
        f = next(f for f in form.draft.tool.fields if 'unknown' in dict(f.options)); form.page = next(n for n, p in enumerate(form.pages()) if f in [x for _, b in p for x in b])
        form.rebuild(); menu = next(c for c in form.children if any(o.value == 'unknown' for o in getattr(c, 'options', [])))
        for picked, expected in (('unknown', 'unknown'), (compass_ui.BLANK, None)):
            menu._values = [picked]
            with patch.object(type(menu), 'values', [picked]): await menu.callback(self.click())
            self.assertEqual(form.draft.values.get(f.key), expected)

    async def test_all_forms_and_menus_fit_discord(self):
        s = await self.session(); self.assertGreaterEqual(len(s.all), 161)
        menu = compass_ui.ToolList(s); self.assertLessEqual(len(menu.heading()), 2000)
        for view in [menu] + [compass_ui.Browser(s, g) for g in catalogue.GROUPS]:
            for row in view.to_components():
                for c in row['components']: self.assertLessEqual(len(c.get('options', [])), 25)
        self.assertEqual(sum(g in catalogue.GROUPS for g, _ in s.all.values()), len(s.all) - 1)  # bisap: from the differential only
        for key in set(s.all) - set(compass.TOOLS):
            form = s.form(key); seen = []
            for n in range(len(form.pages())):
                form.page = n; form.rebuild(); rows = form.to_components()
                self.assertLessEqual(len(form.heading()), 2000, key); self.assertLessEqual(len(rows), 5, key)
                for r in rows:
                    self.assertLessEqual(len(r['components']), 5, key)
                    for c in r['components']:
                        for o in c.get('options', []): self.assertTrue(o['value'] and len(o['value']) <= 100 and len(o['label']) <= 100)
                for kind, fields in form.pages()[n]:
                    seen += fields
                    if kind == 'num': compass_ui.NumberModal(form, fields)
            self.assertCountEqual([f.key for f in seen], [f.key for f in s.tool(key).fields], key)

    async def test_generic_form_flow(self):
        s = await self.session(); form = s.form('abcd2'); i = self.click()
        await next(b for b in form.children if (getattr(b, 'label', '') or '').startswith('❔')).callback(i)
        self.assertIn('✅', ' '.join(getattr(b, 'label', '') or '' for b in form.children))
        await self.button(form, '計算').callback(self.click()); self.assertIn('ABCD', s.results['abcd2']); self.assertIn('自行選用', s.results['abcd2'])
        s.controller.case.set_measurements({'bun': '10'}); i = self.click()
        await self.button(form, '計算').callback(i); self.assertEqual(i.response.send_message.call_args.args[0], compass_ui.STALE)


class Catalogue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tools = catalogue.load()

    def names(self, *items):
        return set(catalogue.recommend({'main_differential': list(items), 'must_not_miss': []}, self.tools))

    def test_every_example_gives_the_same_result_as_the_site(self):
        script = """import {registerHooks} from 'node:module';import fs from 'node:fs';const D=process.argv[1],G=globalThis.G=[];
registerHooks({load:(u,c,n)=>u===D+'calculator-ui.mjs'?{format:'module',shortCircuit:true,source:'export const mountCalculators=g=>globalThis.G.push(g)'}:n(u,c)});
globalThis.document={querySelector:()=>null,querySelectorAll:()=>[],getElementById:()=>null};
for(const f of fs.readdirSync(new URL(D)))if(f.endsWith('-ui.mjs')&&f!=='calculator-ui.mjs')await import(D+f);
console.log(JSON.stringify(G.flatMap(g=>g.configs.map(c=>{const e={};for(const f of c.fields){const v=c.example[f.key];if(f.checkbox){if(v===true||v==='yes')e[f.key]='yes'}else e[f.key]=v===undefined?'':String(v)}
return [c.id,c.example,g.calculate(c.id,e).steps]}))))"""
        out = subprocess.run(['node', '--input-type=module', '-e', script, (compass.COMPASS / 'dist').as_uri() + '/'], text=True, capture_output=True, check=True).stdout
        rows = json.loads(out); self.assertGreaterEqual(len(rows), 161)
        for key, example, steps in rows:
            if key in catalogue.CUSTOM: continue  # hand-made forms: checked by hand in Calculate
            with self.subTest(key):
                d = compass.Draft(self.tools[key][1], case('fever'), [])
                for f in d.tool.fields:
                    v = example.get(f.key)
                    if v in (None, '', False) and v != 0: continue
                    if f.kind == 'num': d.number(f.key, str(v))
                    elif f.kind == 'choice': d.choose(f.key, str(v))
                    else: d._set(f.key, 'yes' if v is True else v)
                if d.values.get('age', 18) < 18: continue
                report = d.calculate()
                for step in steps: self.assertIn(f"▸ {step['title']}：{step['value']}", report)

    def test_only_identical_items_are_prefilled(self):
        self.assertEqual(sorted({k[0] for k in catalogue.SAME if re.search('治療前|糞便|尿 |肋膜液|腹水|最高|最低|初始|到院|入院|核心|正常|前次', k[0])}), [])
        c = case('fever', age=70, temperature=39, sodium=120, creatinine=2, albumin=3, wbc=12, hr=100, ph=7.2, hco3=10); c.set_sex('女性')
        def got(key): return compass.Draft(self.tools[key][1], c, []).values
        self.assertEqual(got('stoolgap'), {}); self.assertNotIn('temp', got('myxedema')); self.assertEqual(got('sodium').get('na') or 120, 120)
        self.assertNotIn(3, got('lille').values()); self.assertIn('female', got('renal').values()); self.assertIn(2, got('renal').values())
        self.assertFalse({7.2, 10} & set(got('abg').values()))  # arterial or venous not recorded

    def test_rules(self):
        known = {k for r in catalogue.MORE for k in r[2]}; self.assertLessEqual(known, set(self.tools))
        for name, expected in {'Hyponatremia': {'sodium'}, 'Acute cholangitis': {'cholangitis'}, 'Sepsis due to urinary tract infection': {'news', 'sepsis', 'sofa'},
                               'Atrial fibrillation with rapid ventricular response': {'af', 'bled', 'af-decision'}, 'Diabetic ketoacidosis': {'crisis', 'resolution'},
                               'Acute kidney injury': {'aki', 'akipath', 'fraction'}, 'Alcoholic hepatitis': {'maddrey', 'meld'}, 'Gout': {'gout'},
                               'Hypoxemic respiratory failure': {'oxygen', 'aagradient'}, 'Decompensated cirrhosis precipitated by sepsis': {'child', 'meld', 'ascites', 'runyon'}, 'Liver cirrhosis': {'child', 'meld'}}.items():
            with self.subTest(name): self.assertEqual(self.names(dx(name)), expected)
        for name in ('Primary sclerosing cholangitis', 'Septic arthritis', 'Leukemia', 'Costochondritis', 'Lupus anticoagulant', 'Asepsis', 'Hypopituitarism'):
            with self.subTest(name): self.assertEqual(self.names(dx(name)), set())

    def test_confirmed(self):
        self.assertEqual(self.names(dx('Pulmonary embolism')), {'wells_pe', 'perc'})
        self.assertEqual(self.names(dx('Pulmonary embolism', 'confirmed')), {'pesi', 'spesi'})
        self.assertEqual(self.names(dx('Deep vein thrombosis', 'confirmed'), dx('DVT')), set())

    def test_search(self):
        self.assertIn('sodium', catalogue.search('低血鈉', self.tools)); self.assertEqual(catalogue.search('grace', self.tools)[0], 'grace')
        self.assertEqual(catalogue.search('zzz', self.tools), []); self.assertEqual(catalogue.search(' ', self.tools), [])


def everything():
    """A synthetic patient with every finding present and every disease, treatment and value recorded."""
    c = case(*complaints.COMPLAINTS, **{k: {'age': 70, 'ph': 7.2, 'inr': 1.5, 'temperature': 38.5, 'spo2': 92}.get(k, 30) for k in intake.MEASURES})
    for key in complaints.COMPLAINTS:
        for s in complaints.sections(key): c.selections[s['key']] = list(s['options'])
    c.set_sex('女性'); c.set_social('cigarette', 'current smoker'); c.set_social('alcohol', 'heavy drinking')
    for key in intake.PMH_KEYS: c.set_selection(key, [d for d in intake.TREATMENTS if c.section_def(key) and d in c.section_def(key)[1]])
    for d in c.selected_diseases(): c.set_treatment(d, intake.TREATMENTS[d])
    return c


class History(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.tools = catalogue.load(); cls.labels = {f['label'] for t in compass.bridge({'list': True}) for f in t['fields']}

    def draft(self, key, c):
        return compass.Draft(self.tools[key][1], c, [])

    def test_table_names_still_exist(self):
        self.assertLessEqual(set(history.TABLE), self.labels); self.assertFalse(set(history.FILL) & set(history.HINT))
        self.assertLessEqual({k[0] for k in catalogue.SAME} - self.labels, set())
        options = {o for k in complaints.COMPLAINTS for s in complaints.sections(k) for o in s['options']}
        source = Path(history.__file__).read_text()
        used = {o for m in re.findall(r"(?:present|finding)\(([^)]*)\)", source) for o in re.findall(r"'([^']+)'", m)}
        self.assertLessEqual(used - {'hemoptysis'}, options)
        pairs = [p for t in re.findall(r"treated\((\('.*?\))\)", source) for p in re.findall(r"\('([^']+)', '([^']+)'\)", t)]
        self.assertGreater(len(pairs), 5)
        for d, t in pairs: self.assertIn(t, intake.TREATMENTS[d])

    def test_every_row_works_and_hints_never_answer(self):
        c = everything()
        for label, source in history.FILL.items():
            with self.subTest(label): self.assertIsNotNone(source(c)[0])
        for label, source in history.HINT.items():
            with self.subTest(label): value, note = source(c); self.assertIsNone(value); self.assertTrue(note)

    def test_nothing_recorded_means_nothing_filled(self):
        c = case(*(k for k in complaints.COMPLAINTS if k != 'hemoptysis'))  # that complaint is itself an answer
        c.set_social('cigarette', 'denied'); c.set_social('alcohol', 'denied')  # the intake's defaults
        for label, source in history.TABLE.items():
            with self.subTest(label): self.assertEqual(source(c), (None, ''))

    def test_same_history_reaches_every_tool(self):
        c = case('fever'); c.set_selection('pmh_chronic', ['糖尿病', '心衰竭', '中風'])
        for key, field in (('af', 'dm'), ('af', 'hf'), ('af', 'stroke'), ('bled', 'stroke'), ('crisis', 'diabetes'), ('abcd2', None), ('rcri', None), ('pesi', None)):
            values = self.draft(key, c).values
            self.assertIn('yes', values.values(), key)
            if field: self.assertEqual(values[field], 'yes')
        self.assertNotIn('no', self.draft('af', c).values.values())
        c.set_sex('男性'); self.assertEqual(self.draft('af', c).values['female'], 'no')

    def test_mental_change_and_follow_up_values_are_not_filled(self):
        c = everything()
        for key in ('sepsis', 'abc', 'pesi', 'cholangitis', 'news', 'crisis', 'child'):
            d = self.draft(key, c)
            for f in d.tool.fields:
                if re.search('意識|腦病變', f.label): self.assertNotIn(f.key, d.values, key); self.assertTrue(d.hints[f.key], key)
        self.assertFalse([f for f in self.tools['resolution'][1].fields if f.key in self.draft('resolution', c).values])
        self.assertEqual(self.draft('crisis', c).values['bohb'], 30); self.assertNotIn('ph', self.draft('crisis', c).values)

    def test_contradiction_is_unknown(self):
        c = case('hyponatremia', 'hyperglycemia'); label = '有低血壓、體液流失或低有效循環容量？'
        c.cycle_tristate('hyponatremia_exam', '脫水徵象'); self.assertEqual(history.TABLE[label](c)[0], 'yes')
        c.cycle_tristate('hyperglycemia_exam', '脫水徵象'); c.cycle_tristate('hyperglycemia_exam', '脫水徵象')
        self.assertIsNone(history.TABLE[label](c)[0]); self.assertIn('矛盾', history.TABLE[label](c)[1])

    async def test_full_patient_fits_every_form(self):
        v = IntakeView(1); v.case = everything(); v.reviewed_summary = v.case.summary()
        s = compass_ui.Session(v, v.reviewed_summary, {'main_differential': [dx('Sepsis')], 'must_not_miss': []}, 'claude')
        for key in s.all:
            form = s.form(key); d = form.draft
            for f in d.tool.fields:
                if f.key in d.values and f.kind in ('yn', 'choice'):
                    self.assertIn(d.values[f.key], dict(f.options) or ('yes', 'no'), f'{key}.{f.key}')
            for n in range(len(form.pages()) if hasattr(form, 'pages') else 1):
                form.page = n; form.rebuild(); Screens.assert_discord_accepts(self, form, form.heading(), key)


class Mail(unittest.TestCase):
    def test_result_mail_is_separate_and_sent_once(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(email_flow, 'LEDGER', Path(tmp) / 'l.sqlite3'), \
                patch.object(email_flow, 'MEDMAIL_CONFIG', Path(tmp) / 'm.json'):
            (Path(tmp) / 'm.json').write_text('{"sender": "a@example.com"}')
            cfg = Path(tmp) / 'c.json'; cfg.write_text(json.dumps({'recipient': 'b@example.com', 'auto_send': True, 'subject': 'new pa', 'dry_run': False, 'mode': 'automatic'}))
            bodies = []
            adapter = SimpleNamespace(send=lambda **k: bodies.append(k['markdown_path'].read_text()))
            sections = {'main_differential': [dx('Acute pancreatitis')], 'must_not_miss': []}
            def send(state, **k): return email_flow.draft_and_send('摘要', sections, 'claude', state, cfg, adapter, **k)
            state = {}
            self.assertEqual(send(state), 'submitted'); self.assertEqual(send(state, compass='BISAP 3 分'), 'submitted')
            self.assertNotIn('Clinical Compass', bodies[0]); self.assertIn('BISAP 3 分', bodies[1])
            with self.assertRaises(email_flow.EmailError): send({}, compass='BISAP 3 分')
            self.assertEqual(len(bodies), 2)


if __name__ == '__main__':
    unittest.main()
