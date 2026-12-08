import unittest
from types import SimpleNamespace
from overview_prototype import make_overview, send_overview, PANELS, BasicsPanel

class OverviewTest(unittest.IsolatedAsyncioTestCase):
    async def test_shared_case_tristate_and_ownership(self):
        controller, panels = make_overview(12)
        panel = next(p for p in panels if p.key == 'associated')
        button = next(b for b in panel.children if b.option == '發燒')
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
        controller.stop()
        for p in panels: p.stop()

    async def test_all_panels_fit_discord_legacy_view(self):
        controller, panels = make_overview(12)
        self.assertEqual(len(panels), len(PANELS))
        self.assertTrue(all(len(p.children) <= 25 for p in panels))
        self.assertIn('Q｜時間與病程', controller.case.summary())
        controller.stop()
        for p in panels: p.stop()

    async def test_send_all_panels_with_one_shared_case(self):
        sent = []
        class Channel:
            async def send(self, message, view): sent.append((message, view))
        await send_overview(Channel(), 12)
        self.assertEqual(len(sent), len(PANELS) + 2)
        controller = sent[0][1]
        self.assertTrue(all(view.controller is controller for _, view in sent[1:]))
        for _, view in sent: view.stop()

    async def test_basics_shows_saved_values_and_unknowns(self):
        controller, panels = make_overview(12)
        basics = BasicsPanel(controller)
        self.assertIn('年齡：未填', basics.heading())
        controller.case.set_sex('女性')
        controller.case.set_measurements({'age':'55', 'spo2':'97'}, '10:00')
        self.assertIn('女性', basics.heading())
        self.assertIn('55 歲（10:00）', basics.heading())
        self.assertIn('97 %（10:00）', basics.heading())
        self.assertIn('性別（病史記錄）：女性', controller.case.summary())
        basics.stop()
        controller.stop()
        for p in panels: p.stop()

if __name__ == '__main__': unittest.main()
