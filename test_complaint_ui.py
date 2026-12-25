"""主訴模組接入 Discord 原型的測試（虛構案例）。"""
import asyncio
import os
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import complaints as cm
from intake import Intake
from overview_prototype import ComplaintPanel, ComplaintPicker, ComplaintNotesModal, make_overview, case_overview, lab_heading


class Response:
    def __init__(self):
        self.edits, self.sent, self.modals = [], [], []
    async def edit_message(self, **kw): self.edits.append(kw)
    async def send_message(self, *a, **kw): self.sent.append((a, kw))
    async def send_modal(self, modal): self.modals.append(modal)


def interaction(user=12):
    return SimpleNamespace(user=SimpleNamespace(id=user), response=Response())


def button(view, label):
    return next(c for c in view.children if getattr(c, 'label', None) == label)


class ComplaintUiTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.controller, self.panels = make_overview(12, complaints=[])
        self.controller.on_complaints_change = []
        self.picker = ComplaintPicker(self.controller)
        self.present = ComplaintPanel(self.controller)
        self.controller.on_complaints_change.append(self.present.redraw)

    def tearDown(self):
        for view in [self.controller, self.picker, self.present, *self.panels]:
            view.stop()

    async def pick(self, category, keys):
        menu = self.picker.children[0]
        menu._values = [category]
        await menu.callback(interaction())
        menu = self.picker.children[1]
        menu._values = keys
        await menu.callback(interaction())

    async def test_new_patient_starts_without_complaint(self):
        case = self.controller.case
        self.assertEqual(case.complaints, [])
        self.assertTrue(self.picker.children[1].disabled)
        self.assertEqual(self.present.children, [])
        self.assertIn('請先在上方「主訴」選擇', self.present.heading())
        self.assertIn('主訴：未選', case.summary())
        self.assertIn('主訴未選', case.summary())

    async def test_multi_complaint_across_categories_and_deselect_keeps_answers(self):
        case = self.controller.case
        await self.pick('心肺', ['dyspnea', 'chest_pain'])
        await self.pick('感染與全身', ['fever'])
        self.assertEqual(case.complaints, ['dyspnea', 'chest_pain', 'fever'])
        self.assertIn('心肺｜已選 2', [o.label for o in self.picker.children[0].options])
        # 「＋」相關主訴按鈕：dyspnea → chest_pain/fever 已選，不重複出現
        plus = [c.label for c in self.picker.children if getattr(c, 'label', '').startswith('＋')]
        self.assertNotIn('＋發燒', plus)
        self.assertIn('＋暈厥', plus)
        case.cycle_tristate('dyspnea_associated', '咳嗽')
        await self.pick('心肺', ['chest_pain'])
        self.assertEqual(case.complaints, ['chest_pain', 'fever'])
        self.assertEqual(case.selections['dyspnea_associated'], ['咳嗽'])  # 答案保留
        self.assertIn('已取消但保留答案（不列入摘要）：呼吸喘', self.picker.heading())
        self.assertNotIn('〔呼吸喘〕', case.summary())
        await button(self.picker, '＋呼吸喘').callback(interaction())
        self.assertEqual(case.complaints[-1], 'dyspnea')
        self.assertIn('伴隨症狀：咳嗽', case.summary())

    async def test_paged_category_keeps_other_page_selections(self):
        from copy import deepcopy
        from unittest.mock import patch
        import complaints as cm
        expanded = dict(cm.COMPLAINTS)
        extra = []
        for i in range(26):
            key = f'test_page_{i}'
            item = deepcopy(cm.COMPLAINTS['dyspnea'])
            item['label'] = f'測試{i}'
            item['related_complaints'] = []
            expanded[key] = item
            extra.append(key)
        with patch.object(cm, 'COMPLAINTS', expanded), patch.object(cm, 'COMPLAINT_ORDER', list(expanded)):
            await self.pick('心肺', ['dyspnea'])
            self.assertEqual(len(self.picker.children[1].options), 25)
            await button(self.picker, '下一頁 ▶').callback(interaction())
            second_page = self.picker.children[1]
            self.assertLessEqual(len(second_page.options), 25)
            second_page._values = [extra[-1]]
            await second_page.callback(interaction())
            self.assertEqual(self.controller.case.complaints, ['dyspnea', extra[-1]])
            await button(self.picker, '◀ 上一頁').callback(interaction())
            first_page = self.picker.children[1]
            first_page._values = []
            await first_page.callback(interaction())
            self.assertEqual(self.controller.case.complaints, [extra[-1]])

    async def test_legacy_combined_entry_hidden_unless_in_use(self):
        case = self.controller.case
        self.picker.category = '心肺'
        self.picker.rebuild()
        self.assertNotIn('cough_hemoptysis', self.picker.category_keys())
        self.assertIn('cough', self.picker.category_keys())
        case.set_complaints(['cough_hemoptysis'])
        case.set_selection('cough_hemoptysis_course', ['急性'])
        self.assertIn('cough_hemoptysis', self.picker.category_keys())
        case.set_complaints([])
        self.assertIn('cough_hemoptysis', self.picker.category_keys())

    async def test_more_than_25_selected_complaints_can_switch_by_navigation(self):
        case = self.controller.case
        selected = cm.COMPLAINT_ORDER[:26]
        case.set_complaints(selected)
        self.present.current = selected[24]
        self.present.index = len(cm.sections(selected[24])) - 1
        self.present.rebuild()
        self.assertEqual(len(self.present.children[0].options), 25)
        await button(self.present, '下一段 ▶').callback(interaction())
        self.assertEqual(self.present.current, selected[25])
        self.assertEqual(len(self.present.children[0].options), 1)
        await button(self.present, '◀ 上一段').callback(interaction())
        self.assertEqual(self.present.current, selected[24])

    async def test_panel_pages_and_nav_across_complaints(self):
        case = self.controller.case
        await self.pick('感染與全身', ['fever'])
        await self.pick('腸胃肝膽', ['abdominal_pain'])
        self.assertEqual(self.present.current, 'fever')
        self.assertTrue(button(self.present, '◀ 上一段').disabled)
        for _ in range(4):
            await button(self.present, '下一段 ▶').callback(interaction())
        self.assertEqual((self.present.current, self.present.index), ('abdominal_pain', 0))
        self.assertIn('主訴 2/2', self.present.heading())
        await button(self.present, '◀ 上一段').callback(interaction())
        self.assertEqual((self.present.current, self.present.index), ('fever', 3))
        switch = self.present.children[0]
        switch._values = ['abdominal_pain']
        await switch.callback(interaction())
        pages = self.present.children[1]
        pages._values = ['10']
        await pages.callback(interaction())
        self.assertTrue(button(self.present, '下一段 ▶').disabled)
        self.assertIn('理學檢查', self.present.heading())
        await button(self.present, '未知｜腹部壓痛').callback(interaction())
        self.assertIn('有｜腹部壓痛', [getattr(c, 'label', None) for c in self.present.children])
        self.assertIn('理學檢查：腹部壓痛', case_overview(case))

    async def test_every_module_section_fits_discord_limits(self):
        # 兩個以上主訴時多一列「切換主訴」，是最擠的情況。
        self.controller.case.set_complaints(['abdominal_pain', 'chest_pain'])
        for key in cm.COMPLAINT_ORDER:
            self.controller.case.set_complaints([key, 'dyspnea' if key != 'dyspnea' else 'fever'])
            self.present.current = key
            for index in range(len(cm.sections(key))):
                self.present.index = index
                self.present.rebuild()  # discord.py 超過 5 列會丟 ValueError
                self.assertLessEqual(len(self.present.children), 25)
                self.assertLessEqual(len(self.present.heading()), 2000)
                for item in self.present.children:
                    self.assertLessEqual(len(getattr(item, 'label', '') or ''), 80)

    async def test_tristate_unknown_negative_and_other(self):
        case = self.controller.case
        case.set_complaints(['abdominal_pain', 'fever'])
        case.cycle_tristate('fever_associated', '畏寒')
        case.cycle_tristate('fever_associated', '畏寒')
        self.assertEqual(case.tristate('fever_associated', '畏寒'), '無')
        self.assertEqual(case.tristate('fever_associated', '咳嗽或呼吸喘'), '未知')
        text = case.summary()
        self.assertIn('明確否認｜伴隨症狀：畏寒', text)
        self.assertNotIn('咳嗽或呼吸喘', text)  # 未問不列成否認
        self.assertNotIn('相關病史與用藥', text)
        # 「其他」只能 未知 ↔ 有
        case.cycle_tristate('associated', '其他')
        case.cycle_tristate('associated', '其他')
        self.assertEqual(case.tristate('associated', '其他'), '未知')
        with self.assertRaises(ValueError):
            case.set_selection('associated_no', ['其他'])
        with self.assertRaises(ValueError):
            case.cycle_tristate('fever_associated', '不存在')
        with self.assertRaises(ValueError):
            case.set_complaints(['not_a_complaint'])

    async def test_single_and_multi_toggle(self):
        case = self.controller.case
        case.set_complaints(['abdominal_pain'])
        case.toggle_option('radiation', '背部')
        case.toggle_option('radiation', '無放射')
        self.assertEqual(case.selections['radiation'], ['無放射'])
        case.toggle_option('radiation', '右肩')
        self.assertEqual(case.selections['radiation'], ['右肩'])
        with self.assertRaises(ValueError):
            case.toggle_option('associated', '發燒')  # 三態不可用 toggle

    async def test_abdominal_legacy_data_maps_to_tristate(self):
        """舊格式：associated／associated_no 等分開存；新介面直接讀成 有／無。"""
        case = self.controller.case
        case.set_complaints(['abdominal_pain'])
        case.set_selection('associated', ['發燒'])
        case.set_selection('associated_no', ['嘔吐'])
        case.set_selection('history_no', ['肝膽疾病', '腹部手術'])
        case.set_selection('exam_no', ['反彈痛'])
        self.assertEqual(case.tristate('associated', '發燒'), '有')
        self.assertEqual(case.tristate('associated', '嘔吐'), '無')
        self.assertEqual(case.tristate('associated', '腹瀉'), '未知')
        self.present.current, self.present.index = 'abdominal_pain', 10
        self.present.rebuild()
        self.assertIn('無｜反彈痛', [getattr(c, 'label', None) for c in self.present.children])
        text = case.summary()
        self.assertIn('明確否認：伴隨症狀：嘔吐', text)
        self.assertIn('明確沒有：檢查結果：反彈痛', text)
        self.assertLess(text.index('〔腹痛〕'), text.index('明確否認：相關病史：肝膽疾病、腹部手術'))
        self.assertIn('明確否認：相關病史', text)
        # 與共用疾病史重疊 → 需確認，不自動改資料
        case.set_selection('pmh_chronic', ['肝硬化'])
        case.set_values({'surgery': 'appendectomy 2010'})
        text = case.summary()
        self.assertIn('【需確認：可能矛盾】', text)
        self.assertIn('相關病史「肝膽疾病」標為無，但疾病史勾選了 肝硬化', text)
        self.assertIn('請確認手術部位', text)
        self.assertEqual(case.selections['history_no'], ['肝膽疾病', '腹部手術'])

    async def test_abdominal_surgery_only_when_abdominal_active(self):
        case = self.controller.case
        case.set_complaints(['abdominal_pain'])
        case.set_selection('history', ['腹部手術'])
        self.assertIn('手術史：有腹部手術（細節未填）', case.summary())
        case.set_complaints(['fever'])
        self.assertNotIn('手術史：無', case.summary())

    async def test_cross_complaint_conflicts(self):
        case = self.controller.case
        case.set_complaints(['fever', 'dyspnea', 'gi_bleeding'])
        case.cycle_tristate('fever_associated', '咳嗽或呼吸喘')
        case.cycle_tristate('fever_associated', '咳嗽或呼吸喘')
        case.cycle_tristate('dyspnea_associated', '發燒')
        case.cycle_tristate('dyspnea_associated', '發燒')
        case.cycle_tristate('gi_bleeding_history', '抗凝血劑')
        case.cycle_tristate('gi_bleeding_history', '抗凝血劑')
        case.set_selection('pmh_chronic', ['心房顫動'])
        case.set_treatment('心房顫動', ['Anticoagulant (DOAC)'])
        conflicts = case.conflicts()
        self.assertIn('已選主訴「呼吸喘」，但發燒的「咳嗽或呼吸喘」標為無', conflicts)
        self.assertIn('已選主訴「發燒」，但呼吸喘的「發燒」標為無', conflicts)
        self.assertIn('「抗凝血劑」標為無，但疾病史治療有 Anticoagulant (DOAC)', conflicts)
        # 同一選項在不同主訴一有一無
        case.set_complaints(['dizziness', 'headache'])
        case.cycle_tristate('dizziness_associated', '嘔吐')
        case.cycle_tristate('headache_associated', '嘔吐')
        case.cycle_tristate('headache_associated', '嘔吐')
        self.assertIn('「嘔吐」在不同主訴中同時標為有與無', case.conflicts())

    async def test_notes_modal_fields_and_validation(self):
        case = self.controller.case
        case.set_complaints(['abdominal_pain', 'fever'])
        self.present.rebuild()
        response = Response()
        await button(self.present, '補充說明…').callback(SimpleNamespace(user=SimpleNamespace(id=12), response=response))
        modal = response.modals[0]
        self.assertIsInstance(modal, ComplaintNotesModal)
        self.assertEqual(list(modal.fields), ['pain', 'duration', 'abdominal_pain_review', 'other'])
        modal.fields['pain']._value = '11'
        modal.fields['duration']._value = ''
        modal.fields['other']._value = ''
        bad = interaction()
        await modal.on_submit(bad)
        self.assertNotIn('pain', case.values)
        self.assertTrue(bad.response.sent)
        self.present.current = 'fever'
        modal = ComplaintNotesModal(self.present)
        self.assertEqual(list(modal.fields), ['fever_temperature', 'fever_review', 'other'])
        modal.fields['fever_temperature']._value = '39.2°C 昨晚'
        modal.fields['other']._value = '否認旅遊'
        await modal.on_submit(interaction())
        text = case.summary()
        self.assertIn('最高溫及發燒時間：39.2°C 昨晚', text)
        self.assertEqual(text.count('其他補充及明確陰性：否認旅遊'), 1)
        self.assertIn('最高溫及發燒時間：39.2°C 昨晚', self.present.heading())

    async def test_uncovered_tests_hint_and_summary(self):
        case = self.controller.case
        case.set_complaints(['chest_pain', 'gi_bleeding', 'hyponatremia'])
        text = case.summary()
        self.assertIn('【本工具未設欄位的檢查】', text)
        self.assertIn('心電圖、血型及交叉試驗、血清滲透壓、尿滲透壓、尿鈉：無結構化欄位，結果未知', text)
        self.present.current = 'chest_pain'
        self.assertIn('未設欄位：心電圖', self.present.heading())
        case.set_complaints(['fever'])
        self.assertNotIn('本工具未設欄位', case.summary())
        self.present.current = 'fever'
        self.assertIn('培養→「微生物培養」區', self.present.heading())
        self.assertIn('發炎', lab_heading(case))
        for tests in cm.UNCOVERED_TESTS.values():
            for name in tests:
                self.assertNotIn(name, {v[0] for v in __import__('intake').MEASURES.values()})

    async def test_model_receives_summary_plus_draft_checklist(self):
        case = self.controller.case
        case.set_complaints(['fever', 'dyspnea'])
        self.controller.reviewed_summary = case.summary()
        calls = []
        def fake(summary, engine):
            calls.append(summary)
            return {'main_differential': [{'english_diagnosis': 'Pneumonia', 'certainty': 'possible', 'support': 'x', 'missing': 'y'}], 'must_not_miss': []}
        response = SimpleNamespace(defer=AsyncMock(), send_message=AsyncMock())
        followup = SimpleNamespace(send=AsyncMock())
        with patch('discord_prototype.generate', fake):
            await self.controller.run_model(SimpleNamespace(user=SimpleNamespace(id=12), response=response, followup=followup), 'claude')
        self.assertTrue(calls[0].startswith(case.summary()))
        self.assertIn('NOT patient findings', calls[0])
        self.assertIn('Pulmonary embolism', calls[0])
        self.assertIn('主訴：發燒、呼吸喘', calls[0])


class GatewayNewPatientTest(unittest.IsolatedAsyncioTestCase):
    async def test_new_patient_routes_with_empty_complaints(self):
        from enum import Enum
        import clinical_gateway_plugin as plugin
        class Platform(Enum): DISCORD = 'discord'
        source = SimpleNamespace(platform=Platform.DISCORD, chat_id='124', parent_chat_id='123', user_id='456', message_id='124')
        client = SimpleNamespace(get_channel=lambda key: SimpleNamespace() if key == 124 else None)
        gateway = SimpleNamespace(_is_user_authorized=lambda src: True, adapters={Platform.DISCORD: SimpleNamespace(_client=client)})
        with patch.dict(os.environ, {'ADMISSION_DEMO_CHANNEL_ID': '123', 'ADMISSION_DEMO_USER_ID': '456'}), \
             patch('overview_prototype.send_overview', new_callable=AsyncMock) as send:
            for text in ('#新病人', '新病人測試', '#腹痛總覽測試'):
                self.assertEqual(plugin.dispatch(SimpleNamespace(source=source, text=text), gateway)['action'], 'skip')
            await asyncio.sleep(0.05)
        self.assertEqual([c.kwargs.get('complaints', 'default') for c in send.await_args_list], [[], [], 'default'])


if __name__ == '__main__':
    unittest.main()
