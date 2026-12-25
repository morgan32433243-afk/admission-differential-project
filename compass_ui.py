"""Discord screens for the Clinical Compass step that follows a differential."""
import asyncio
import logging

import discord

import compass
import compass_catalogue as catalogue

logger = logging.getLogger(__name__)
MARK = {None: '❔', 'yes': '✅', 'no': '🚫'}
STYLE = {None: discord.ButtonStyle.secondary, 'yes': discord.ButtonStyle.success, 'no': discord.ButtonStyle.primary}
BLANK = '__blank__'  # not a Compass value; some Compass menus have their own 'unknown'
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
        try:
            self.all = catalogue.load()
        except compass.CompassError:
            logger.exception('Clinical Compass catalogue unavailable')
            self.all = {}
        self.all = {**self.all, **{key: (None, t) for key, t in compass.TOOLS.items() if key not in self.all}}
        self.tools = catalogue.recommend(sections, self.all)
        self.drafts, self.results = {}, {}

    def stale(self):
        return self.snapshot != self.controller.case.summary()

    def draft(self, key):
        if key not in self.drafts:
            self.drafts[key] = compass.Draft(self.tool(key), self.controller.case, self.tools.get(key, []))
        return self.drafts[key]

    def tool(self, key):
        return self.all[key][1]

    def form(self, key):
        return (ToolForm if key in compass.TOOLS else PagedForm)(self, key)

    def report(self):
        return '\n\n'.join(self.results.values())


def tool_menu(view, keys, placeholder, row=None):
    """A menu of at most 25 tools (Discord's limit) that opens the chosen form."""
    session = view.session
    menu = discord.ui.Select(placeholder=placeholder, row=row, options=[
        discord.SelectOption(label=session.tool(key).name[:100], value=key, description=session.tool(key).purpose[:100]) for key in keys[:25]])

    async def picked(interaction):
        if await view.fresh(interaction):
            form = session.form(menu.values[0])
            await interaction.response.send_message(form.heading(), view=form, ephemeral=True)
    menu.callback = picked
    view.add_item(menu)


class ToolList(_Owned):
    def __init__(self, session):
        super().__init__(session)
        if session.tools:
            tool_menu(self, list(session.tools), '選擇要計算的工具', 0)

    def heading(self):
        lines = ['**Clinical Compass｜可能適用的工具**', '依診斷名稱比對固定對照表，是否適用由醫師確認。']
        if not self.session.tools:
            lines[1] = '這份鑑別沒有對應的建議工具，可自行瀏覽或搜尋。'
        end = f'其他工具可瀏覽或搜尋（共 {sum(g is not None for g, _ in self.session.all.values())} 個）。完整網站：<{compass.SITE}>'
        for n, (key, names) in enumerate(self.session.tools.items()):
            line = f"- {self.session.tool(key).name}：{'；'.join(names)}"[:160]
            if n >= 25 or len('\n'.join(lines + [line, end])) > 1900:
                lines.append(f'- 另有 {len(self.session.tools) - n} 個，見下方選單')
                break
            lines.append(line)
        return '\n'.join(lines + [end])

    @discord.ui.button(label='瀏覽全部工具', style=discord.ButtonStyle.primary, row=1)
    async def browse(self, interaction, button):
        if await self.fresh(interaction):
            await interaction.response.send_message('**選擇科別**', view=Browser(self.session), ephemeral=True)

    @discord.ui.button(label='搜尋工具', style=discord.ButtonStyle.primary, row=1)
    async def find(self, interaction, button):
        if await self.fresh(interaction):
            await interaction.response.send_modal(SearchModal(self.session))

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


class Browser(_Owned):
    """Specialty first, then its tools; a specialty over 25 tools gets a second menu."""

    def __init__(self, session, group=None):
        super().__init__(session)
        groups = {g: [key for key, (group_, _) in session.all.items() if group_ == g] for g in catalogue.GROUPS}
        menu = discord.ui.Select(placeholder='選擇科別', row=0, options=[
            discord.SelectOption(label=f'{name}（{len(groups[g])}）', value=g, default=g == group) for g, name in catalogue.GROUPS.items()])

        async def picked(interaction):
            if await self.fresh(interaction):
                await interaction.response.edit_message(view=Browser(session, menu.values[0]))
        menu.callback = picked
        self.add_item(menu)
        keys = groups.get(group, [])
        for n in range(0, len(keys), 25):
            tool_menu(self, keys[n:n + 25], '選擇工具' + (f'（{n + 1}–{min(n + 25, len(keys))}）' if len(keys) > 25 else ''), 1 + n // 25)


class SearchModal(discord.ui.Modal):
    words = discord.ui.TextInput(label='工具名稱或關鍵字', placeholder='例如：低血鈉、GRACE、膽管炎', max_length=40)

    def __init__(self, session):
        super().__init__(title='搜尋 Clinical Compass 工具', timeout=600)
        self.session = session

    async def on_submit(self, interaction):
        if self.session.stale():
            return await interaction.response.send_message(STALE, ephemeral=True)
        hits = catalogue.search(str(self.words), self.session.all)
        if not hits:
            return await interaction.response.send_message('找不到符合的工具，請換個關鍵字或改用瀏覽。', ephemeral=True)
        view = _Owned(self.session)
        tool_menu(view, hits, '選擇工具')
        await interaction.response.send_message(f'找到 {len(hits)} 個' + ('，只列前 25 個，請加關鍵字縮小。' if len(hits) > 25 else '。'), view=view, ephemeral=True)


class NumberModal(discord.ui.Modal):
    def __init__(self, form, fields):
        super().__init__(title='補數值｜虛構病例', timeout=600)
        self.form, self.inputs = form, {}
        for f in fields:
            value = form.draft.values.get(f.key)
            self.inputs[f.key] = discord.ui.TextInput(label=f.label[:45], required=False, max_length=12,
                                                      placeholder=f"{f.unit} {f.limits[0]:g}–{f.limits[1]:g}".strip()[:100],
                                                      default=None if value is None else f'{value:.10g}')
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
        menu = discord.ui.Select(placeholder=f'{f.short}：未知'[:150], row=row, options=[
            discord.SelectOption(label='未填', value=BLANK)] + [
            discord.SelectOption(label=f'{f.short}：{text}'[:100], value=value, default=value == current) for value, text in f.options])

        async def picked(interaction):
            if await self.fresh(interaction):
                self.draft.choose(f.key, None if menu.values[0] == BLANK else menu.values[0])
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


class PagedForm(ToolForm):
    """Any other Compass tool: its own fields, numbered, a page at a time."""
    page = 0

    def pages(self):
        """[(number groups, yes/no fields, choices)], at most four rows and about 1200 characters each."""
        fields = self.draft.tool.fields
        numbers = [f for f in fields if f.kind == 'num']
        blocks = [('num', numbers[n:n + 5]) for n in range(0, len(numbers), 5)]
        blocks += [('yn', [f]) for f in fields if f.kind in ('yn', 'check')] + [('choice', [f]) for f in fields if f.kind == 'choice']
        pages, page, size = [], [], 0
        for block in blocks:
            length = sum(len(self.line(f)) + 1 for f in block[1])
            trial = page + [block]
            buttons = sum(kind != 'choice' for kind, _ in trial)
            if page and ((buttons + 4) // 5 + len(trial) - buttons > 4 or size + length > 1200):
                pages.append(page)
                trial, size = [block], 0
            page, size = trial, size + length
        return pages + [page]

    def number(self, f):
        """Position on screen: numbers first, then yes/no, then menus."""
        rank = {'num': 0, 'yn': 1, 'check': 1, 'choice': 2}
        return sorted(self.draft.tool.fields, key=lambda x: rank[x.kind]).index(f) + 1

    def line(self, f):
        d = self.draft
        text = f'{self.number(f)}. {f.label}' + (f'（{f.unit}）' if f.unit else '')
        if f.kind == 'check':
            return text + ('：**已勾選**' if f.key in d.values else '：未勾選')
        if f.key not in d.values:
            note = d.hints.get(f.key)
            return text + '：未知' + (f'｜{note}' if note else '')
        source = d.sources[f.key]
        value = f'{d.values[f.key]:.10g}' if f.kind == 'num' else d.text(f)
        return f"{text}：**{value}**" + (f'（{source}）' if source != '手動填寫' else '')

    def rebuild(self):
        self.clear_items()
        pages = self.pages()
        self.page = min(self.page, len(pages) - 1)
        buttons, row = 0, 0
        for kind, fields in pages[self.page]:
            if kind == 'choice':
                row = max(row, (buttons + 4) // 5)
                self.add_item(self.choice(fields[0], row))
                row += 1
                continue
            item = self.toggle(fields[0]) if kind == 'yn' else self.entry(fields)
            if kind == 'yn':
                item.label = f'{MARK[self.draft.values.get(fields[0].key)]} {self.number(fields[0])}'
            item.row = buttons // 5
            buttons += 1
            self.add_item(item)
        for label, step in (('上一頁', -1), ('下一頁', 1)):
            if len(pages) > 1:
                self.add_item(self.turn(label, step, not 0 <= self.page + step < len(pages)))
        run = discord.ui.Button(label='計算', style=discord.ButtonStyle.danger, row=4)
        run.callback = self.calculate
        self.add_item(run)

    def entry(self, fields):
        button = discord.ui.Button(label='填數值 ' + '、'.join(str(self.number(f)) for f in fields), style=discord.ButtonStyle.primary)

        async def pressed(interaction):
            if await self.fresh(interaction):
                await interaction.response.send_modal(NumberModal(self, fields))
        button.callback = pressed
        return button

    def turn(self, label, step, disabled):
        button = discord.ui.Button(label=label, row=4, disabled=disabled)

        async def pressed(interaction):
            if await self.fresh(interaction):
                self.page += step
                self.rebuild()
                await interaction.response.edit_message(content=self.heading(), view=self)
        button.callback = pressed
        return button

    def heading(self):
        tool, pages = self.draft.tool, self.pages()
        lines = [f'**{tool.name}**' + (f'｜第 {self.page + 1}/{len(pages)} 頁' if len(pages) > 1 else ''), tool.purpose[:300],
                 '按號碼切換：❔ 未知 → ✅ 是 → 🚫 否。沒填的不會當成否或正常。',
                 *(['標「問診」的數值請確認採檢時點。'] if catalogue.NOTE in self.draft.sources.values() else []), '']
        return '\n'.join(lines + [self.line(f) for _, fields in pages[self.page] for f in fields])


async def offer(interaction, controller, snapshot, sections, engine):
    """Shown after the differential. A failure here must not affect the differential or mail."""
    try:
        session = await asyncio.to_thread(Session, controller, snapshot, sections, engine)
        if not session.stale():
            view = ToolList(session)
            await interaction.followup.send(view.heading(), view=view, ephemeral=True)
    except Exception:
        logger.exception('Clinical Compass step failed')
        await interaction.followup.send('Clinical Compass 工具清單無法顯示；鑑別結果不受影響。', ephemeral=True)
