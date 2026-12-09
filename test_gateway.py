import asyncio
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import clinical_gateway_plugin as plugin

class GatewayTest(unittest.IsolatedAsyncioTestCase):
    async def test_scoped_event_and_unrelated_message(self):
        sent = []
        class Channel:
            async def send(self, content, view):
                sent.append((content, view))
            async def create_thread(self, **kwargs):
                self.created = getattr(self, 'created', 0) + 1
                return self
        channel = Channel()
        client = SimpleNamespace(get_channel=lambda channel_id: channel if channel_id == 123 else None)
        platform = SimpleNamespace(value='discord')
        # Use a hashable platform object as in the real gateway.
        from enum import Enum
        class Platform(Enum):
            DISCORD = 'discord'
        source = SimpleNamespace(platform=Platform.DISCORD, chat_id='123', user_id='456')
        gateway = SimpleNamespace(_is_user_authorized=lambda src: True, adapters={Platform.DISCORD:SimpleNamespace(_client=client)})
        event = SimpleNamespace(source=source, text='普通醫學問題')
        with patch.dict(os.environ, {'ADMISSION_DEMO_CHANNEL_ID':'123','ADMISSION_DEMO_USER_ID':'456'}):
            self.assertIsNone(plugin.dispatch(event, gateway))
            event.text = '#腹痛測試'
            self.assertEqual(plugin.dispatch(event, gateway)['action'], 'skip')
            await asyncio.sleep(0.05)
        self.assertEqual(len(sent), 1)
        self.assertEqual(channel.created, 1)
        self.assertIn('虛構案例', sent[0][0])
        self.assertEqual(sent[0][1].owner, 456)
        sent[0][1].stop()

    async def test_gateway_created_thread_is_reused(self):
        from enum import Enum
        class Platform(Enum): DISCORD = 'discord'
        sent = []
        class Thread:
            async def send(self, content, view): sent.append((content, view))
        thread = Thread()
        source = SimpleNamespace(platform=Platform.DISCORD, chat_id='124', parent_chat_id='123', user_id='456', message_id='124')
        client = SimpleNamespace(get_channel=lambda key: thread if key == 124 else None)
        gateway = SimpleNamespace(_is_user_authorized=lambda src: True, adapters={Platform.DISCORD:SimpleNamespace(_client=client)})
        with patch.dict(os.environ, {'ADMISSION_DEMO_CHANNEL_ID':'123','ADMISSION_DEMO_USER_ID':'456'}):
            result = plugin.dispatch(SimpleNamespace(source=source, text='#腹痛測試'), gateway)
            await asyncio.sleep(0.05)
        self.assertEqual(result['action'], 'skip')
        self.assertEqual(len(sent), 1)
        sent[0][1].stop()

    async def test_disallowed_channel_has_no_side_effect(self):
        from enum import Enum
        class Platform(Enum): DISCORD = 'discord'
        source = SimpleNamespace(platform=Platform.DISCORD, chat_id='999', user_id='456')
        gateway = SimpleNamespace(_is_user_authorized=lambda src: True, adapters={})
        with patch.dict(os.environ, {'ADMISSION_DEMO_CHANNEL_ID':'123','ADMISSION_DEMO_USER_ID':'456'}):
            result = plugin.dispatch(SimpleNamespace(source=source, text='#腹痛測試'), gateway)
        self.assertEqual(result['action'], 'skip')

    async def test_overview_aliases_route_identically(self):
        from enum import Enum
        from unittest.mock import AsyncMock
        class Platform(Enum): DISCORD = 'discord'
        source = SimpleNamespace(platform=Platform.DISCORD, chat_id='124', parent_chat_id='123', user_id='456', message_id='124')
        channel = SimpleNamespace()
        client = SimpleNamespace(get_channel=lambda key: channel if key == 124 else None)
        gateway = SimpleNamespace(_is_user_authorized=lambda src: True, adapters={Platform.DISCORD:SimpleNamespace(_client=client)})
        with patch.dict(os.environ, {'ADMISSION_DEMO_CHANNEL_ID':'123','ADMISSION_DEMO_USER_ID':'456'}), patch('overview_prototype.send_overview', new_callable=AsyncMock) as send:
            for text in ('#腹痛總覽測試', '#腹痛測試總覽', '腹痛總覽測試', '腹痛測試總覽'):
                result = plugin.dispatch(SimpleNamespace(source=source, text=text), gateway)
                self.assertEqual(result['action'], 'skip')
            await asyncio.sleep(0.05)
            self.assertEqual(send.await_count, 4)

if __name__ == '__main__': unittest.main()
