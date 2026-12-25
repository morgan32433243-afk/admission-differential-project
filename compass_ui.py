"""Discord screens for the Clinical Compass step that follows a differential."""
import asyncio
import logging

import discord

import compass

logger = logging.getLogger(__name__)
MARK = {None: '❔', 'yes': '✅', 'no': '🚫'}
STYLE = {None: discord.ButtonStyle.secondary, 'yes': discord.ButtonStyle.success, 'no': discord.ButtonStyle.primary}
STALE = '收案資料已變更，舊的計算不適用；請重新查看摘要並產生鑑別。'


def chunks(text, size=1900):
    return [text[i:i + size] for i in range(0, len(text), size)]


class _Owned(discord.ui.View):
    def __init__(self, session):
        super().__init__(timeout=1800)
        self.session = session

    async def interaction_check(self, interaction):
        return await self.session.controller.interaction_check(interaction)

    async def fresh(self, interaction):
        if self.session.stale():
            await interaction.response.send_message(STALE, ephemeral=True)
            return False
        return True


class Session:
    """Everything tied to one differential; void as soon as the confirmed summary changes."""

    def __init__(self, controller, snapshot, sections, engine):
        self.controller, self.snapshot, self.sections, self.engine = controller, snapshot, sections, engine
        self.tools = compass.recommend(sections)
        self.drafts, self.results = {}, {}

    def stale(self):
        return self.snapshot != self.controller.case.summary()

    def draft(self, key):
        if key not in self.drafts:
            self.drafts[key] = compass.Draft(key, self.controller.case, self.tools[key])
        return self.drafts[key]

    def report(self):
        return '\n\n'.join(self.results[key] for key in self.tools if key in self.results)


class ToolList(_Owned):
    def __init__(self, session):
        super().__init__(session)
        menu = discord.ui.Select(placeholder='選擇要計算的工具', options=[
            discord.SelectOption(label=compass.TOOLS[key].name, value=key, description=compass.TOOLS[key].purpose[:100])
            for key in session.tools])

        async def picked(interaction):
            if await self.fresh(interaction):
                form = ToolForm(session, menu.values[0])
                await interaction.response.send_message(form.heading(), view=form, ephemeral=True)
        menu.callback = picked
        self.add_item(menu)

    def heading(self):
        lines = ['**Clinical Compass｜可能適用的工具**', '依診斷名稱比對固定對照表，是否適用由醫師確認。']
        for key, names in self.session.tools.items():
            lines.append(f"- {compass.TOOLS[key].name}：{'；'.join(names)}"[:300])
        return ('\n'.join(lines + [f'完整網站：<{compass.SITE}>']))[:1950]

    @discord.ui.button(label='寄送計算結果', style=discord.ButtonStyle.secondary, row=1)
    async def mail(self, interaction, button):
        if not await self.fresh(interaction):
            return
        report = self.session.report()
        if not report:
            await interaction.response.send_message('還沒有計算結果。', ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        s = self.session
        await s.controller.send_result_email(interaction, s.snapshot, s.sections, s.engine, compass=report)


class NumberModal(discord.ui.Modal):
    def __init__(self, form, fields):
        super().__init__(title='補數值｜虛構病例', timeout=600)
        self.form, self.inputs = form, {}
        for f in fields:
            value = form.draft.values.get(f.key)
            self.inputs[f.key] = discord.ui.TextInput(label=f.label[:45], required=False, max_length=12,
                                                      default=None if value is None else f'{value:g}')
            self.add_item(self.inputs[f.key])

    async def on_submit(self, interaction):
        if not await self.form.fresh(interaction):
            return
        errors = []
        for key, item in self.inputs.items():
            try:
                self.form.draft.number(key, str(item))
            except compass.CompassError as exc:
                errors.append(str(exc))
        await self.form.changed(interaction)
        if errors:
            await interaction.followup.send('；'.join(errors) + '。其他欄位已儲存。', ephemeral=True)


class ToolForm(_Owned):
    def __init__(self, session, key):
        super().__init__(session)
        self.key, self.draft = key, session.draft(key)
        self.rebuild()

    def rebuild(self):
        self.clear_items()
        fields = self.draft.tool.gates + self.draft.tool.fields
        for f in fields:
            if f.kind == 'yn':
                self.add_item(self.toggle(f))
        row = (sum(f.kind == 'yn' for f in fields) + 4) // 5
        for f in fields:
            if f.kind == 'choice':
                self.add_item(self.choice(f, row))
                row += 1
        numbers = [f for f in fields if f.kind == 'num']
        if numbers:
            entry = discord.ui.Button(label='補數值', row=row)

            async def open_numbers(interaction):
                if await self.fresh(interaction):
                    await interaction.response.send_modal(NumberModal(self, numbers))
            entry.callback = open_numbers
            self.add_item(entry)
        run = discord.ui.Button(label='計算', style=discord.ButtonStyle.danger, row=row)
        run.callback = self.calculate
        self.add_item(run)

    def toggle(self, f):
        state = self.draft.values.get(f.key)
        button = discord.ui.Button(label=f'{MARK[state]} {f.short}', style=STYLE[state])

        async def pressed(interaction):
            if await self.fresh(interaction):
                self.draft.cycle(f.key)
                await self.changed(interaction)
        button.callback = pressed
        return button

    def choice(self, f, row):
        current = self.draft.values.get(f.key)
        menu = discord.ui.Select(placeholder=f'{f.short}：未知', row=row, options=[
            discord.SelectOption(label='未知', value='unknown')] + [
            discord.SelectOption(label=f'{f.short}：{text}'[:100], value=value, default=value == current) for value, text in f.options])

        async def picked(interaction):
            if await self.fresh(interaction):
                self.draft.choose(f.key, None if menu.values[0] == 'unknown' else menu.values[0])
                await self.changed(interaction)
        menu.callback = picked
        return menu

    async def changed(self, interaction):
        """An edited answer voids that tool's earlier result."""
        self.session.results.pop(self.key, None)
        self.rebuild()
        await interaction.response.edit_message(content=self.heading(), view=self)

    def heading(self):
        d = self.draft
        lines = [f'**{d.tool.name}**｜{d.tool.purpose}', '點按鈕切換：❔ 未知 → ✅ 是 → 🚫 否', '', '**適用條件（全部為「是」才計算）**']
        lines += [f'{MARK[d.values.get(f.key)]} {f.label}' for f in d.tool.gates]
        lines += ['', '**項目**']
        for f in d.tool.fields:
            if f.key in d.values:
                lines.append(f"{f.label}：**{d.text(f)}**（{d.sources[f.key]}）")
            else:
                hint = d.hints.get(f.key)
                lines.append(f"{f.label}：未知{'｜' + hint if hint else ''}")
        lines.append('年齡、生命徵象、抽血要修改請回問診。')
        return '\n'.join(lines)[:1990]

    async def calculate(self, interaction):
        if not await self.fresh(interaction):
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        before = dict(self.draft.values)
        try:
            report = await asyncio.to_thread(self.draft.calculate)
        except compass.CompassError as exc:
            await interaction.followup.send(str(exc), ephemeral=True)
            return
        if self.session.stale() or before != self.draft.values:
            await interaction.followup.send('計算期間資料已變更，未採用結果；請重新計算。', ephemeral=True)
            return
        self.session.results[self.key] = report
        for part in chunks(report):
            await interaction.followup.send(part, ephemeral=True)


async def offer(interaction, controller, snapshot, sections, engine):
    """Shown after the differential. A failure here must not affect the differential or mail."""
    try:
        session = Session(controller, snapshot, sections, engine)
        if session.tools and not session.stale():
            view = ToolList(session)
            await interaction.followup.send(view.heading(), view=view, ephemeral=True)
    except Exception:
        logger.exception('Clinical Compass step failed')
        await interaction.followup.send('Clinical Compass 工具清單無法顯示；鑑別結果不受影響。', ephemeral=True)
