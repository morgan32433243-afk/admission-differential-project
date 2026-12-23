import unittest
import discord
from types import SimpleNamespace
from overview_prototype import make_overview, send_overview, PANELS, BasicsPanel, case_overview
from intake import Intake

class OverviewTest(unittest.IsolatedAsyncioTestCase):
    async def test_compact_summary_distinguishes_yes_no_and_unknown(self):
        case = Intake()
        case.set_selection('associated', ['發燒'])
        case.set_selection('associated_no', ['嘔吐'])
        case.set_values({'other': '補充資料'})
        case.set_measurements({'hr': '100'})
        summary = case_overview(case)
        self.assertIn('A｜伴隨症狀：發燒', summary)
        self.assertIn('明確否認：伴隨症狀：嘔吐', summary)
        self.assertIn('未列項目為未知', summary)
        self.assertIn('心率：100 次/min', summary)
        self.assertNotIn('時間：', summary)
        self.assertIn('補充資料', summary)

    async def test_shared_case_tristate_and_ownership(self):
        from overview_prototype import ComplaintPanel
        controller, panels = make_overview(12)
        panel = ComplaintPanel(controller)
        panel.index = 8  # 腹痛 A｜伴隨症狀
        panel.rebuild()
        button = next(b for b in panel.children if getattr(b, 'label', '') == '未知｜發燒')
        class Response:
            async def edit_message(self, **kwargs): pass
            async def send_message(self, *args, **kwargs): pass
        interaction = SimpleNamespace(user=SimpleNamespace(id=12), response=Response())
        self.assertTrue(await panel.interaction_check(interaction))
        await button.callback(interaction)
        self.assertIn('發燒', controller.case.selections['associated'])
        await button.callback(interaction)
        self.assertIn('發燒', controller.case.selections['associated_no'])
        await button.callback(interaction)
        self.assertNotIn('發燒', controller.case.selections['associated_no'])
        self.assertFalse(await panel.interaction_check(SimpleNamespace(user=SimpleNamespace(id=13), response=Response())))
        controller.stop(); panel.stop()
        for p in panels: p.stop()

    async def test_all_panels_fit_discord_legacy_view(self):
        controller, panels = make_overview(12)
        self.assertEqual([p.key for p in panels], ['pmh_chronic', 'pmh_cancer'])
        self.assertTrue(all(len(p.children) <= 25 for p in panels))
        self.assertIn('〔腹痛〕', controller.case.summary())
        controller.stop()
        for p in panels: p.stop()

    async def test_send_all_panels_with_one_shared_case(self):
        sent = []
        class Channel:
            async def send(self, message, view=None): sent.append((message, view))
        await send_overview(Channel(), 12)
        controller = sent[-1][1]
        self.assertTrue(all(view.controller is controller for _, view in sent[1:-1]))
        labels = [message for message, _ in sent[1:]]
        index = lambda text: next(i for i, v in enumerate(labels) if text in v)
        self.assertLess(index('## 主訴'), index('## Present illness'))
        self.assertLess(index('## Present illness'), index('疾病史｜慢性病'))
        self.assertLess(index('## TOCC'), index('## 抽血與尿液'))
        self.assertLess(index('## 抽血與尿液'), index('## 影像與其他檢查'))
        self.assertLessEqual(len(sent), 20)
        for _, view in sent:
            if view: view.stop()

    async def test_basics_shows_saved_values_and_unknowns(self):
        controller, panels = make_overview(12)
        basics = BasicsPanel(controller)
        self.assertIn('年齡：未填', basics.heading())
        controller.case.set_sex('女性')
        controller.case.set_measurements({'age':'55', 'spo2':'97'})
        self.assertIn('女性', basics.heading())
        self.assertIn('年齡：55 歲｜性別：女性', basics.heading())
        self.assertEqual([c.row for c in basics.children if isinstance(c, discord.ui.Button)], [2])
        summary = controller.case.summary()
        self.assertLess(summary.index('年齡：55 歲'), summary.index('性別（病史記錄）：女性'))
        self.assertIn('性別：女性', basics.heading())
        with self.assertRaises(ValueError):
            controller.case.set_sex('未知')
        with self.assertRaises(ValueError):
            controller.case.set_sex('其他')
        self.assertIn('SpO₂：97 %', controller.case.summary())
        self.assertIn('性別（病史記錄）：女性', controller.case.summary())
        basics.stop()
        controller.stop()
        for p in panels: p.stop()

    async def test_default_none_panel_toggles(self):
        from overview_prototype import DefaultNonePanel, DefaultNoneModal
        controller, panels = make_overview(12)
        panel = DefaultNonePanel(controller)
        self.assertIn('過敏：未知／未詢問', panel.heading())
        self.assertTrue(all(b.label.startswith('未知｜') for b in panel.buttons.values()))
        opened = []
        class Response:
            async def send_modal(self, modal): opened.append(modal)
            async def send_message(self, *args, **kwargs): pass
            async def edit_message(self, **kwargs): pass
        interaction = SimpleNamespace(user=SimpleNamespace(id=12), response=Response())
        await panel.buttons['allergy'].callback(interaction)
        self.assertIsInstance(opened[0], DefaultNoneModal)
        controller.case.set_values({'allergy': 'NSAID'})
        panel.refresh()
        self.assertEqual(panel.buttons['allergy'].label, '有｜過敏')
        await panel.buttons['allergy'].callback(interaction)
        controller.case.set_values({'allergy': '無'})
        panel.refresh()
        self.assertEqual(panel.buttons['allergy'].label, '無｜過敏')
        self.assertIn('過敏：無', controller.case.summary())
        # 疾病按鈕：點選＝有（非三態），並跳出治療按鈕
        chronic = next(p for p in panels if p.key == 'pmh_chronic')
        await next(b for b in chronic.children if b.option == '糖尿病').callback(interaction)
        self.assertEqual(controller.case.selections['pmh_chronic'], ['糖尿病'])
        self.assertIn('疾病史｜慢性病：糖尿病', case_overview(controller.case))
        panel.stop(); controller.stop()
        for p in panels: p.stop()

    async def test_social_panel_selects_and_modal(self):
        from overview_prototype import SocialPanel, SocialModal
        controller, panels = make_overview(12)
        panel = SocialPanel(controller)
        self.assertEqual(len(panel.children), 4)
        self.assertIn('Substance use: 未知／未詢問', panel.heading())
        self.assertIn('未列項目為未知', case_overview(controller.case))
        for menu in panel.children:
            self.assertIn('unknown', [o.value for o in menu.options])
            self.assertEqual([o.value for o in menu.options if o.default], ['unknown'])
        self.assertTrue(all(len(m.options) <= 25 for m in panel.children))
        opened = []
        class Response:
            async def send_modal(self, modal): opened.append(modal)
            async def edit_message(self, **kwargs): pass
        interaction = SimpleNamespace(user=SimpleNamespace(id=12), response=Response())
        alcohol = panel.children[0]
        alcohol._values = ['social drinking']
        await alcohol.callback(interaction)
        self.assertIn('Alcohol: social drinking', panel.heading())
        self.assertIn('Alcohol: social drinking', case_overview(controller.case))
        cigarette = panel.children[2]
        cigarette._values = ['quit']
        await cigarette.callback(interaction)
        self.assertIsInstance(opened[0], SocialModal)
        panel.stop(); controller.stop()
        for p in panels: p.stop()

    async def test_disease_click_switches_panel_in_place(self):
        from overview_prototype import PmhPanel, TreatmentDetailModal
        controller, panels = make_overview(12)
        panel = next(p for p in panels if p.key == 'pmh_chronic')
        self.assertIsInstance(panel, PmhPanel)
        edits, sent, opened = [], [], []
        class Response:
            async def send_message(self, *a, **kw): sent.append(kw)
            async def send_modal(self, modal): opened.append(modal)
            async def edit_message(self, **kw): edits.append(kw)
        interaction = SimpleNamespace(user=SimpleNamespace(id=12), response=Response())
        label = lambda text: next(b for b in panel.children if b.label == text)
        await label('糖尿病').callback(interaction)
        self.assertEqual(sent, [])  # 不另發訊息
        self.assertEqual(controller.case.selections['pmh_chronic'], ['糖尿病'])
        self.assertIn('糖尿病 的治療', edits[-1]['content'])
        self.assertIs(edits[-1]['view'], panel)
        await label('Insulin').callback(interaction)
        self.assertIn('目前：Insulin', edits[-1]['content'])
        self.assertIn('✓ Insulin', [b.label for b in panel.children])
        self.assertIn('糖尿病（Insulin）', case_overview(controller.case))
        await label('自填…').callback(interaction)
        self.assertIsInstance(opened[0], TreatmentDetailModal)
        await label('✓ 完成').callback(interaction)
        self.assertIsNone(panel.editing)
        self.assertIn('✓ 糖尿病（Insulin）', [b.label for b in panel.children])
        # 再點已勾的病：回到治療畫面，不會取消
        await label('✓ 糖尿病（Insulin）').callback(interaction)
        self.assertEqual(controller.case.selections['pmh_chronic'], ['糖尿病'])
        await label('移除此疾病').callback(interaction)
        self.assertEqual(controller.case.selections['pmh_chronic'], [])
        self.assertNotIn('糖尿病', controller.case.treatments)
        self.assertIn('糖尿病', [b.label for b in panel.children])
        cancer = next(p for p in panels if p.key == 'pmh_cancer')
        await next(b for b in cancer.children if b.label == '肝癌').callback(interaction)
        self.assertLessEqual(len(cancer.children), 25)
        self.assertFalse(await panel.interaction_check(SimpleNamespace(user=SimpleNamespace(id=13), response=Response())))
        controller.stop()
        for p in panels: p.stop()

    async def test_tocc_panel_occupation_button(self):
        from overview_prototype import SocialPanel, SocialModal
        from intake import TOCC
        controller, panels = make_overview(12)
        panel = SocialPanel(controller, TOCC, 'TOCC', button_keys=('occupation',))
        self.assertEqual([type(c).__name__ for c in panel.children], ['Select', 'Button', 'Select', 'Select'])
        self.assertIn('Occupation: 未知／未詢問', panel.heading())
        opened = []
        class Response:
            async def send_modal(self, modal): opened.append(modal)
            async def edit_message(self, **kw): pass
            async def send_message(self, *a, **kw): pass
        interaction = SimpleNamespace(user=SimpleNamespace(id=12), response=Response())
        await panel.children[1].callback(interaction)
        modal = opened[0]
        self.assertIsInstance(modal, SocialModal)
        modal.detail._value = 'nurse'
        await modal.on_submit(interaction)
        self.assertIn('Occupation: nurse', controller.case.summary())
        self.assertEqual(panel.children[1].label, 'Occupation: nurse')
        modal = SocialModal(panel, 'occupation', 'other', 'x', False)
        modal.detail._value = ''
        await modal.on_submit(interaction)
        self.assertIn('Occupation: 未知／未詢問', controller.case.summary())
        panel.stop(); controller.stop()
        for p in panels: p.stop()

    async def test_lab_panel_order_and_urine_cycle(self):
        from overview_prototype import LabPanel, LAB_ORDER
        from discord_prototype import GROUPS
        controller, panels = make_overview(12)
        panel = LabPanel(controller)
        labels = [c.label for c in panel.children]
        self.assertEqual(labels[:15], ['血球 ①', '血球 ②', '血球 ③ 分類', '血球 ④ 分類', '發炎', '腎功能', '肝功能', '電解質 ①', '電解質 ②',
                                       '血液氣體', '膽道胰臟 ①', '膽道胰臟 ②', '心臟', '凝血', '尿液鏡檢'])
        self.assertEqual(labels[-1], '其他')
        self.assertLessEqual(len(panel.children), 25)
        self.assertEqual(GROUPS['blood_renal'][1], ['bun', 'creatinine'])
        self.assertEqual(GROUPS['blood_liver'][1], ['ast', 'alt', 'albumin', 'glucose'])
        class Response:
            async def edit_message(self, **kw): pass
            async def send_modal(self, modal): pass
        interaction = SimpleNamespace(user=SimpleNamespace(id=12), response=Response())
        nitrite = panel.toggles['nitrite']
        self.assertEqual(nitrite.label, '尿 Nitrite｜未驗')
        await nitrite.callback(interaction)
        self.assertEqual(nitrite.label, '尿 Nitrite｜陽性')
        self.assertIn('尿 Nitrite：陽性', case_overview(controller.case))
        await nitrite.callback(interaction)
        await nitrite.callback(interaction)
        self.assertNotIn('nitrite', controller.case.qualitative)
        panel.stop(); controller.stop()
        for p in panels: p.stop()

    async def test_culture_panel(self):
        from overview_prototype import CulturePanel, CultureModal
        controller, panels = make_overview(12)
        panel = CulturePanel(controller)
        self.assertEqual(len(panel.children), 4)
        self.assertIn('Blood culture: not sent', panel.heading())
        self.assertNotIn('culture', case_overview(controller.case))
        opened = []
        class Response:
            async def edit_message(self, **kw): pass
            async def send_modal(self, modal): opened.append(modal)
            async def send_message(self, *a, **kw): pass
        interaction = SimpleNamespace(user=SimpleNamespace(id=12), response=Response())
        blood = panel.children[0]
        blood._values = ['pending']
        await blood.callback(interaction)
        self.assertIn('Blood culture: pending', controller.case.summary())
        urine = panel.children[1]
        urine._values = ['positive']
        await urine.callback(interaction)
        modal = opened[0]
        self.assertIsInstance(modal, CultureModal)
        modal.detail._value = 'E. coli'
        await modal.on_submit(interaction)
        self.assertIn('Urine culture: positive (E. coli)', case_overview(controller.case))
        panel.stop(); controller.stop()
        for p in panels: p.stop()

    async def test_rapid_test_panel(self):
        from overview_prototype import RapidTestPanel
        controller, panels = make_overview(12)
        panel = RapidTestPanel(controller)
        self.assertEqual(len(panel.children), 7)
        class Response:
            async def edit_message(self, **kw): pass
        interaction = SimpleNamespace(user=SimpleNamespace(id=12), response=Response())
        flu = panel.toggles['flu_a']
        await flu.callback(interaction)
        self.assertEqual(flu.label, 'Influenza A｜陽性')
        controller.case.set_culture('blood_culture', 'pending')
        controller.case.set_values({'labs': '外院 CBC'})
        summary = controller.case.summary()
        self.assertIn('- Influenza A：陽性', summary)
        self.assertLess(summary.index('【快篩】'), summary.index('【微生物培養】'))
        self.assertLess(summary.index('檢驗／影像及時間'), summary.index('【快篩】'))
        await flu.callback(interaction); await flu.callback(interaction)
        self.assertNotIn('【快篩】', controller.case.summary())
        panel.stop(); controller.stop()
        for p in panels: p.stop()

    async def test_age_two_level_select(self):
        controller, panels = make_overview(12)
        basics = BasicsPanel(controller)
        class Response:
            async def edit_message(self, **kw): pass
        interaction = SimpleNamespace(user=SimpleNamespace(id=12), response=Response())
        decade, exact = basics.age_selects
        self.assertEqual(len(decade.options), 11)
        self.assertTrue(exact.disabled)
        self.assertLessEqual(len(basics.children), 25)
        self.assertEqual(sorted(c.row for c in basics.children), [0, 1, 2, 3])
        decade._values = ['7']
        await decade.callback(interaction)
        decade, exact = basics.age_selects
        self.assertFalse(exact.disabled)
        self.assertEqual([o.value for o in exact.options][:2], ['70', '71'])
        self.assertEqual(len(exact.options), 10)
        exact._values = ['78']
        await exact.callback(interaction)
        self.assertEqual(controller.case.measurements['age']['value'], 78)
        self.assertIn('年齡：78 歲', basics.heading())
        decade, exact = basics.age_selects
        self.assertEqual([o.value for o in decade.options if o.default], ['7'])
        self.assertEqual([o.value for o in exact.options if o.default], ['78'])
        decade._values = ['10']
        await decade.callback(interaction)
        self.assertEqual(len(basics.age_selects[1].options), 21)
        # 手動輸入後重畫，區間跟著年齡
        controller.case.set_measurements({'age': '45'})
        basics.decade = None; basics.rebuild()
        self.assertEqual([o.value for o in basics.age_selects[0].options if o.default], ['4'])
        basics.stop(); controller.stop()
        for p in panels: p.stop()

if __name__ == '__main__': unittest.main()
