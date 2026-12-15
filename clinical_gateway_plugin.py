"""Staged gateway hook, not installed. Synthetic cases and explicit channel only."""
import asyncio
import os
from datetime import datetime
import logging
import discord

logger = logging.getLogger(__name__)

# 「新病人」：從選主訴開始（不預選腹痛）。
NEW_PATIENT = ('新病人', '新病人測試')

def dispatch(event, gateway, **_):
    source = event.source
    if getattr(getattr(source, 'platform', None), 'value', '') != 'discord':
        return None
    text = (getattr(event, 'text', '') or '').strip()
    text = text.removeprefix('#').strip()
    if text not in ('腹痛測試', '腹痛總覽測試', '腹痛測試總覽') + NEW_PATIENT:
        return None
    if not gateway._is_user_authorized(source):
        return None
    allow_channel = os.environ.get('ADMISSION_DEMO_CHANNEL_ID', '1513184164352884779')
    owner = str(source.user_id or '')
    allow_user = os.environ.get('ADMISSION_DEMO_USER_ID', '')
    chat_id = str(source.chat_id or '')
    parent_id = str(getattr(source, 'parent_chat_id', '') or '')
    if not allow_channel.isdigit() or not owner.isdigit() or allow_channel not in (chat_id, parent_id) or (allow_user and owner != allow_user):
        return {'action':'skip', 'reason':'admission demo not enabled for this user/channel'}
    adapter = gateway.adapters.get(source.platform)
    client = getattr(adapter, '_client', None)
    channel = client.get_channel(int(chat_id)) if client and chat_id.isdigit() else None
    if not channel:
        return {'action':'skip', 'reason':'admission demo channel unavailable'}
    async def send_view():
        target = channel
        # A Discord thread created from the triggering message has the same ID
        # as that message. Reuse it; otherwise create a fresh sibling thread.
        message_id = str(getattr(event, 'message_id', '') or getattr(source, 'message_id', '') or '')
        already_created = bool(parent_id and message_id and chat_id == message_id)
        if not already_created:
            parent = channel if chat_id == allow_channel else client.get_channel(int(allow_channel))
            try:
                target = await parent.create_thread(
                    name=('新病人評估（虛構案例）' if text in NEW_PATIENT else '腹痛評估（虛構案例）') + datetime.now().strftime(' %m-%d %H:%M:%S'),
                    type=discord.ChannelType.public_thread,
                    auto_archive_duration=1440,
                    reason='獨立問診測試（虛構案例）',
                )
            except (discord.HTTPException, discord.Forbidden, AttributeError):
                logger.exception('Could not create admission assessment thread')
                await channel.send('無法建立評估討論串，請確認機器人的建立討論串權限後重試。')
                return
        if text in NEW_PATIENT:
            from overview_prototype import send_overview
            await send_overview(target, int(owner), complaints=[])
        elif text in ('腹痛總覽測試', '腹痛測試總覽'):
            from overview_prototype import send_overview
            await send_overview(target, int(owner))
        else:
            from discord_prototype import IntakeView
            view = IntakeView(int(owner))
            await target.send(view.heading(), view=view)
    asyncio.get_running_loop().create_task(send_view())
    return {'action':'skip', 'reason':'admission demo interaction'}

def register(ctx):
    ctx.register_hook('pre_gateway_dispatch', dispatch)
