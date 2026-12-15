import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import email_flow as ef
from discord_prototype import IntakeView

SECTIONS = {'main_differential': [{'english_diagnosis':'Pneumonia', 'certainty':'possible', 'support':'發燒', 'missing':'影像'}], 'must_not_miss': []}
SNAPSHOT = '【基本資料與主訴】\n主訴：發燒（虛構案例）\n【需確認：可能矛盾】\n- 模擬矛盾\n【本工具未設欄位的檢查】\n心電圖'

class EmailFlowTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cfg = Path(self.tmp.name) / 'config.json'
        self.cfg.write_text(json.dumps({'recipient':'test@example.org','subject':'new pa','auto_send':True,'dry_run':True}))

    def test_body_has_snapshot_model_and_required_warnings(self):
        body = ef.build_message(SNAPSHOT, SECTIONS, 'claude')
        for term in (SNAPSHOT, 'Pneumonia', '支持：發燒', '待補：影像', '不可遺漏診斷', '虛構案例', '人工審閱', '尚未經臨床驗證', '不代表陰性'):
            self.assertIn(term, body)

    def test_identifier_rejection_covers_summary_and_model(self):
        for bad in ('姓名：王小明', '病歷號：12345678', 'A123456789', '出生日期：1990-01-01', '床號：12A'):
            with self.subTest(bad=bad), self.assertRaises(ef.EmailError):
                ef.draft_and_send(SNAPSHOT+'\n'+bad, SECTIONS, 'claude', {}, self.cfg)
        bad_result = {'main_differential':[dict(SECTIONS['main_differential'][0], support='姓名：王小明')], 'must_not_miss':[]}
        with self.assertRaises(ef.EmailError):
            ef.draft_and_send(SNAPSHOT, bad_result, 'claude', {}, self.cfg)

    def test_dry_run_never_calls_adapter(self):
        class Adapter:
            def send(self, **kwargs): raise AssertionError('actual delivery forbidden')
        state = {}
        self.assertEqual(ef.draft_and_send(SNAPSHOT, SECTIONS, 'codex', state, self.cfg, Adapter()), 'dry_run')
        self.assertEqual(state, {})

    def test_live_setting_requires_preview_mode_and_matching_recipient(self):
        config = json.loads(self.cfg.read_text()); config['dry_run'] = False
        self.cfg.write_text(json.dumps(config))
        with self.assertRaises(ef.EmailError): ef.load_config(self.cfg)
        config['mode'] = 'preview_once'; config['preview_recipient'] = 'other@example.org'
        self.cfg.write_text(json.dumps(config))
        with self.assertRaises(ef.EmailError): ef.load_config(self.cfg)
        config['preview_recipient'] = config['recipient']; self.cfg.write_text(json.dumps(config))
        self.assertEqual(ef.load_config(self.cfg)['mode'], 'preview_once')
        config['mode'] = 'automatic'; self.cfg.write_text(json.dumps(config))
        self.assertEqual(ef.load_config(self.cfg)['mode'], 'automatic')

    def test_preview_slot_only_once_even_after_restart(self):
        ledger = Path(self.tmp.name) / 'preview.sqlite3'
        with patch.object(ef, 'LEDGER', ledger):
            ef.reserve_delivery('first', preview_once=True)
            with self.assertRaises(ef.EmailError):
                ef.reserve_delivery('different', preview_once=True)

    def test_success_duplicate_and_uncertain_fail_closed(self):
        config = {'recipient':'test@example.org','subject':'new pa','auto_send':True,'dry_run':False}
        sender_cfg = Path(self.tmp.name) / 'sender.json'; sender_cfg.write_text('{"sender":"sender@example.org"}')
        class Adapter:
            def __init__(self, fail=False): self.calls = 0; self.fail = fail
            def send(self, **kwargs):
                self.calls += 1
                assert kwargs['markdown_path'].read_text().startswith('虛構案例')
                if self.fail: raise RuntimeError('ambiguous hand-off')
        ledger = Path(self.tmp.name) / 'ledger.sqlite3'
        with patch.object(ef, 'load_config', return_value=config), patch.object(ef, 'MEDMAIL_CONFIG', sender_cfg), patch.object(ef, 'LEDGER', ledger):
            state = {}; adapter = Adapter()
            self.assertEqual(ef.draft_and_send(SNAPSHOT, SECTIONS, 'claude', state, self.cfg, adapter), 'submitted')
            with self.assertRaises(ef.EmailError): ef.draft_and_send(SNAPSHOT, SECTIONS, 'codex', state, self.cfg, adapter)
            with self.assertRaises(ef.EmailError): ef.draft_and_send(SNAPSHOT, SECTIONS, 'codex', {}, self.cfg, adapter)
            self.assertEqual(adapter.calls, 1)
            state = {}; adapter = Adapter(fail=True); snapshot = SNAPSHOT + ' B'
            with self.assertRaises(ef.AmbiguousDelivery): ef.draft_and_send(snapshot, SECTIONS, 'claude', state, self.cfg, adapter)
            with self.assertRaises(ef.EmailError): ef.draft_and_send(snapshot, SECTIONS, 'claude', {}, self.cfg, adapter)
            self.assertEqual(adapter.calls, 1)

    def test_preflight_failure_can_retry(self):
        state = {}
        with self.assertRaises(ef.EmailError): ef.draft_and_send(SNAPSHOT, SECTIONS, 'claude', state, Path(self.tmp.name)/'missing')
        self.assertEqual(ef.draft_and_send(SNAPSHOT, SECTIONS, 'claude', state, self.cfg), 'dry_run')

class DiscordEmailTest(unittest.IsolatedAsyncioTestCase):
    async def test_changed_summary_blocks_send(self):
        view = IntakeView(1)
        self.addCleanup(view.stop)
        messages = []
        class Followup:
            async def send(self, text, **kwargs): messages.append(text)
        interaction = SimpleNamespace(followup=Followup())
        view.reviewed_summary = view.case.summary()
        old = view.reviewed_summary
        view.case.set_values({'other':'新的資料'})
        with patch('discord_prototype.draft_and_send') as send:
            await view.send_result_email(interaction, old, SECTIONS, 'claude')
        send.assert_not_called()
        self.assertIn('資料已變更', messages[0])
