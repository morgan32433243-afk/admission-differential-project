"""Staged gateway hook, not installed. Synthetic cases and explicit channel only."""
import asyncio
import os

def dispatch(event, gateway, **_):
    source = event.source
    if getattr(getattr(source, 'platform', None), 'value', '') != 'discord':
        return None
    text = (getattr(event, 'text', '') or '').strip()
    if text not in ('#腹痛測試', '#腹痛總覽測試'):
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
        if text == '#腹痛總覽測試':
            from overview_prototype import send_overview
            await send_overview(channel, int(owner))
        else:
            from discord_prototype import IntakeView
            view = IntakeView(int(owner))
            await channel.send(view.heading(), view=view)
    asyncio.get_running_loop().create_task(send_view())
    return {'action':'skip', 'reason':'admission demo interaction'}

def register(ctx):
    ctx.register_hook('pre_gateway_dispatch', dispatch)
