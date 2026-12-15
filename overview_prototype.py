"""Multi-message Discord overview for synthetic abdominal-pain cases."""
import discord
from intake import SECTIONS
from discord_prototype import IntakeView, MeasureModal, GROUPS
from intake import MEASURES, QUALITATIVE, RAPID_TESTS, CULTURES, CULTURE_STATES, DEFAULT_NONE, SOCIAL, SOCIAL_OTHER, TOCC, HISTORY_FIELDS, TREATMENTS, PMH_KEYS
import asyncio
import complaints as cm

TRISTATE = {'associated', 'history', 'exam'}
PANELS = [section for section in SECTIONS if not section[0].endswith('_no')]

def h(content):
    """把開頭的【標題】轉成 Discord 大標題（## ），說明文字移到下一行。"""
    if not content.startswith('【'):
        return content
    end = content.index('】')
    rest = content[end + 1:].lstrip()
    return '## ' + content[1:end] + ('\n' + rest if rest else '')

def case_overview(case):
    """Compact, bounded display; the full review remains available separately."""
    full = case.summary().splitlines()
    lines = ['【目前個案｜虛構案例】']
    lines.extend(f'**{line[1:-1]}**' if line.startswith('【') and line.endswith('】') else line
                 for line in full if '未知／未' not in line and not line.endswith('：未勾選')
                 and not line.startswith('只列已填項目'))
    lines.append('未列項目為未知；完整內容請點「查看摘要」。修改資料後須重新查看摘要。')
    result = h('\n'.join(lines))
    return result if len(result) <= 1900 else result[:1800] + '\n…摘要過長，請點「查看摘要」確認完整資料。'

AGE_DECADES = [(lo, lo + 9, f'{lo}–{lo + 9} 歲') for lo in range(0, 100, 10)] + [(100, 120, '100 歲以上')]

class BasicsPanel(discord.ui.View):
    """年齡：兩層下拉（區間 → 歲數），保留手動輸入；接著選性別。"""
    def __init__(self, controller):
        super().__init__(timeout=1800)
        self.controller = controller
        self.message = None
        self.decade = None
        self.age_selects = []
        self.sex_select = discord.ui.Select(placeholder='選擇性別（病史記錄）', row=3, options=[
            discord.SelectOption(label=value, value=value) for value in ('男性', '女性')])
        async def choose_sex(interaction):
            self.controller.case.set_sex(self.sex_select.values[0])
            self.rebuild()
            await interaction.response.edit_message(content=self.heading(), view=self)
            await self.controller.after_case_change(interaction)
        self.sex_select.callback = choose_sex
        self.add_item(self.sex_select)
        self.rebuild()

    def current_age(self):
        record = self.controller.case.measurements.get('age')
        return int(record['value']) if record and float(record['value']).is_integer() else None

    def rebuild(self):
        for item in self.age_selects:
            self.remove_item(item)
        self.age_selects = []
        age = self.current_age()
        if self.decade is None and age is not None:
            self.decade = next((i for i, (lo, hi, _) in enumerate(AGE_DECADES) if lo <= age <= hi), None)
        decade = discord.ui.Select(placeholder='① 選年齡區間', row=0, options=[
            discord.SelectOption(label=label, value=str(i), default=i == self.decade)
            for i, (_, _, label) in enumerate(AGE_DECADES)])
        async def choose_decade(interaction):
            self.decade = int(decade.values[0])
            self.rebuild()
            await interaction.response.edit_message(content=self.heading(), view=self)
        decade.callback = choose_decade
        if self.decade is None:
            exact = discord.ui.Select(placeholder='② 先選區間，再選歲數', row=1, disabled=True,
                                      options=[discord.SelectOption(label='請先選區間', value='none')])
        else:
            lo, hi, _ = AGE_DECADES[self.decade]
            exact = discord.ui.Select(placeholder='② 選歲數', row=1, options=[
                discord.SelectOption(label=f'{n} 歲', value=str(n), default=n == age) for n in range(lo, hi + 1)])
            async def choose_age(interaction):
                self.controller.case.set_measurements({'age': exact.values[0]})
                self.rebuild()
                await interaction.response.edit_message(content=self.heading(), view=self)
                await self.controller.after_case_change(interaction)
            exact.callback = choose_age
        for item in (decade, exact):
            self.age_selects.append(item)
            self.add_item(item)
        sex = self.controller.case.demographics.get('sex')
        for option in self.sex_select.options:
            option.default = option.value == sex

    async def interaction_check(self, interaction):
        if interaction.user.id != self.controller.owner:
            await interaction.response.send_message('此評估只開放建立者操作。', ephemeral=True)
            return False
        return True

    def heading(self):
        case = self.controller.case
        def show(key):
            record = case.measurements.get(key)
            return f"{record['value']:g} {record['unit']}" if record else '未填'
        chosen = '、'.join(cm.COMPLAINTS[k]['label'] for k in case.complaints) or '未選（在下方「主訴」選）'
        return h('【基本資料與主訴｜虛構案例】\n'
                f"主訴：{chosen}\n"
                f"年齡：{show('age')}｜性別：{case.demographics.get('sex', '未選')}\n"
                '先選年齡區間再選歲數（或手動輸入），再選性別；空白為未知。')

    async def refresh_message(self, interaction):
        self.decade = None
        self.rebuild()
        if self.message:
            await self.message.edit(content=self.heading(), view=self)
        await self.controller.after_case_change(interaction)

    @discord.ui.button(label='手動輸入年齡', style=discord.ButtonStyle.secondary, row=2)
    async def age(self, interaction, button):
        await interaction.response.send_modal(MeasureModal(self.controller, 'age', self.refresh_message))

class OptionButton(discord.ui.Button):
    def __init__(self, panel, option):
        self.panel = panel
        self.option = option
        super().__init__(label=option[:80], style=discord.ButtonStyle.secondary)
        self.refresh()

    def refresh(self):
        key, option = self.panel.key, self.option
        selected = self.panel.controller.case.selections
        if option in selected.get(key, []):
            if key in PMH_KEYS:
                self.label = ('✓ ' + self.panel.controller.case.disease_with_treatment(option))[:80]
            else:
                self.label = '有｜' + option if key in TRISTATE else '✓ ' + option
            self.style = discord.ButtonStyle.success
        elif key in TRISTATE and option in selected.get(key + '_no', []):
            self.label = '無｜' + option
            self.style = discord.ButtonStyle.danger
        else:
            self.label = '未知｜' + option if key in TRISTATE else option
            self.style = discord.ButtonStyle.secondary

    async def callback(self, interaction):
        case, key, option = self.panel.controller.case, self.panel.key, self.option
        yes = list(case.selections.get(key, []))
        if key in PMH_KEYS:
            # 點病名＝勾選，同一則訊息原地切換成該病治療按鈕（不另發訊息，畫面不跳動）。
            if option not in yes:
                case.set_selection(key, yes + [option])
            self.panel.editing = option
            await self.panel.show(interaction)
            await self.panel.controller.after_case_change(interaction)
            return
        if key in TRISTATE:
            no = list(case.selections.get(key + '_no', []))
            if option in yes:
                yes.remove(option)
                no.append(option)
            elif option in no:
                no.remove(option)
            else:
                yes.append(option)
            # Update both atomically; both sets are built by this handler.
            case.selections[key], case.selections[key + '_no'] = yes, no
        else:
            if option in yes:
                yes.remove(option)
            else:
                if key == 'radiation' and option == '無放射':
                    yes = []
                elif key == 'radiation' and '無放射' in yes:
                    yes.remove('無放射')
                yes.append(option)
            case.set_selection(key, yes)
        for button in self.panel.children:
            button.refresh()
        await interaction.response.edit_message(view=self.panel)
        await self.panel.controller.after_case_change(interaction)

class Panel(discord.ui.View):
    def __init__(self, controller, section):
        super().__init__(timeout=1800)
        self.controller = controller
        self.key, self.title, options = section
        for option in options:
            self.add_item(OptionButton(self, option))

    async def interaction_check(self, interaction):
        if interaction.user.id != self.controller.owner:
            await interaction.response.send_message('此評估只開放建立者操作。', ephemeral=True)
            return False
        return True

    async def redraw(self):
        for button in self.children:
            button.refresh()
        if getattr(self, 'message', None):
            await self.message.edit(view=self)

    def heading(self):
        if self.key in TRISTATE:
            return h(f'【{self.title}】點選切換：未知 → 有 → 無 → 未知')
        return h(f'【{self.title}】點選選取或取消；未選為未知')

def make_overview(owner, complaints=None):
    controller = IntakeView(owner)
    if complaints is not None:
        controller.case.set_complaints(complaints)
    controller.overview_message = None
    controller.overview_lock = asyncio.Lock()
    async def refresh_overview(interaction):
        if controller.overview_message:
            async with controller.overview_lock:
                await controller.overview_message.edit(content=case_overview(controller.case))
    controller.after_case_change = refresh_overview
    # Keep the existing laboratory, summary, model and calculator controls.
    for item in list(controller.children):
        if isinstance(item, discord.ui.Select) and item.row == 0:
            controller.remove_item(item)
        elif isinstance(item, discord.ui.Button) and item.label in ('上一頁', '下一頁'):
            controller.remove_item(item)
    # 主訴相關區段（含腹痛 LQQOPERA、伴隨症狀、相關病史、理學檢查）改由 ComplaintPanel 原地分頁呈現。
    return controller, [PmhPanel(controller, section) for section in PANELS if section[0] in PMH_KEYS]

class NotesModal(discord.ui.Modal):
    def __init__(self, controller, title, fields):
        super().__init__(title=title + '｜虛構案例', timeout=600)
        self.controller = controller
        self.fields = {}
        for key, label in fields:
            item = discord.ui.TextInput(label=label, required=False, style=discord.TextStyle.paragraph,
                                        max_length=500, default=controller.case.values.get(key) or None)
            self.fields[key] = item
            self.add_item(item)

    async def on_submit(self, interaction):
        try:
            self.controller.case.set_values({k: str(v) for k, v in self.fields.items()})
        except ValueError as exc:
            await interaction.response.send_message(str(exc) + '；未儲存，請重新輸入。', ephemeral=True)
            return
        await interaction.response.defer()
        await self.controller.after_case_change(interaction)

class NotesPanel(discord.ui.View):
    def __init__(self, controller, title, fields):
        super().__init__(timeout=1800)
        self.controller, self.title, self.fields = controller, title, fields
        button = discord.ui.Button(label='輸入／修改' + title, style=discord.ButtonStyle.primary)
        async def open_modal(interaction):
            await interaction.response.send_modal(NotesModal(controller, title, fields))
        button.callback = open_modal
        self.add_item(button)

    async def interaction_check(self, interaction):
        if interaction.user.id != self.controller.owner:
            await interaction.response.send_message('此評估只開放建立者操作。', ephemeral=True)
            return False
        return True

class DefaultNoneModal(discord.ui.Modal):
    def __init__(self, panel, key):
        super().__init__(title=DEFAULT_NONE[key] + '｜虛構案例', timeout=600)
        self.panel, self.key = panel, key
        self.detail = discord.ui.TextInput(label=DEFAULT_NONE[key] + '內容（必填）', style=discord.TextStyle.paragraph,
                                           required=True, max_length=500)
        self.add_item(self.detail)

    async def on_submit(self, interaction):
        text = str(self.detail).strip()
        if not text:
            await interaction.response.send_message('內容空白，維持「無」。', ephemeral=True)
            return
        self.panel.controller.case.set_values({self.key: text})
        self.panel.refresh()
        await interaction.response.edit_message(content=self.panel.heading(), view=self.panel)
        await self.panel.controller.after_case_change(interaction)

class DefaultNonePanel(discord.ui.View):
    """手術、用藥、過敏預設為無；點選輸入內容改為有，再點回到無。"""
    def __init__(self, controller):
        super().__init__(timeout=1800)
        self.controller = controller
        self.buttons = {}
        for key in DEFAULT_NONE:
            button = discord.ui.Button(style=discord.ButtonStyle.secondary)
            async def toggle(interaction, key=key):
                case = self.controller.case
                if case.values.get(key):
                    case.set_values({key: ''})
                    self.refresh()
                    await interaction.response.edit_message(content=self.heading(), view=self)
                    await self.controller.after_case_change(interaction)
                else:
                    await interaction.response.send_modal(DefaultNoneModal(self, key))
            button.callback = toggle
            self.buttons[key] = button
            self.add_item(button)
        self.refresh()

    def refresh(self):
        for key, button in self.buttons.items():
            has = bool(self.controller.case.values.get(key))
            button.label = ('有｜' if has else '無｜') + DEFAULT_NONE[key]
            button.style = discord.ButtonStyle.success if has else discord.ButtonStyle.secondary

    def heading(self):
        case = self.controller.case
        lines = ['【手術／用藥／過敏】預設為無；點選輸入內容改為有，再點一次改回無。']
        lines += [f"{label}：{case.values.get(key) or '無'}" for key, label in DEFAULT_NONE.items()]
        return h('\n'.join(lines))

    async def interaction_check(self, interaction):
        if interaction.user.id != self.controller.owner:
            await interaction.response.send_message('此評估只開放建立者操作。', ephemeral=True)
            return False
        return True

def _owner_only(view):
    async def check(interaction):
        if interaction.user.id != view.controller.owner:
            await interaction.response.send_message('此評估只開放建立者操作。', ephemeral=True)
            return False
        return True
    return check

class TreatmentDetailModal(discord.ui.Modal):
    def __init__(self, panel):
        super().__init__(title=panel.editing[:30] + '｜治療自填', timeout=600)
        self.panel, self.disease = panel, panel.editing
        record = panel.controller.case.treatments.get(self.disease, {})
        self.detail = discord.ui.TextInput(label='治療／分期／年份（清空即刪除）', required=False, max_length=200,
                                           default=record.get('detail') or None)
        self.add_item(self.detail)

    async def on_submit(self, interaction):
        case = self.panel.controller.case
        options = case.treatments.get(self.disease, {}).get('options', [])
        try:
            case.set_treatment(self.disease, options, str(self.detail))
        except ValueError as exc:
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        await self.panel.show(interaction)
        await self.panel.controller.after_case_change(interaction)

class PmhPanel(Panel):
    """慢性病／癌症：平時顯示病名；點病名後同一則訊息切換成該病治療按鈕，按「完成」回到病名。"""
    def __init__(self, controller, section):
        super().__init__(controller, section)
        self.options = section[2]
        self.editing = None

    def rebuild(self):
        self.clear_items()
        if self.editing is None:
            for option in self.options:
                self.add_item(OptionButton(self, option))
            return
        case, disease = self.controller.case, self.editing
        chosen = case.treatments.get(disease, {}).get('options', [])
        for option in TREATMENTS[disease]:
            on = option in chosen
            button = discord.ui.Button(label=(('✓ ' if on else '') + option)[:80],
                                       style=discord.ButtonStyle.success if on else discord.ButtonStyle.secondary)
            async def toggle(interaction, option=option):
                record = case.treatments.get(disease, {'options': [], 'detail': ''})
                options = list(record['options'])
                options.remove(option) if option in options else options.append(option)
                case.set_treatment(disease, options, record['detail'])
                await self.show(interaction)
                await self.controller.after_case_change(interaction)
            button.callback = toggle
            self.add_item(button)
        custom = discord.ui.Button(label='自填…', style=discord.ButtonStyle.primary)
        async def open_custom(interaction):
            await interaction.response.send_modal(TreatmentDetailModal(self))
        custom.callback = open_custom
        remove = discord.ui.Button(label='移除此疾病', style=discord.ButtonStyle.danger)
        async def remove_disease(interaction):
            case.set_selection(self.key, [d for d in case.selections.get(self.key, []) if d != disease])
            self.editing = None
            await self.show(interaction)
            await self.controller.after_case_change(interaction)
        remove.callback = remove_disease
        done = discord.ui.Button(label='✓ 完成', style=discord.ButtonStyle.success)
        async def finish(interaction):
            self.editing = None
            await self.show(interaction)
        done.callback = finish
        for item in (custom, remove, done):
            self.add_item(item)

    async def show(self, interaction):
        self.rebuild()
        await interaction.response.edit_message(content=self.heading(), view=self)

    async def redraw(self):
        self.rebuild()
        if getattr(self, 'message', None):
            await self.message.edit(content=self.heading(), view=self)

    def heading(self):
        if self.editing is None:
            return h(f'【{self.title}】點病名＝有，原地切換到治療選項（可不選）；再點已勾的病可修改或移除')
        text = self.controller.case.treatment_text(self.editing) or '未填'
        return h(f'【{self.title}｜{self.editing} 的治療】可複選，再點取消；分期、年份用「自填…」。'
                 f'\n目前：{text}\n選完按「✓ 完成」回到病名。')

class SocialModal(discord.ui.Modal):
    def __init__(self, panel, key, choice, prompt, required, default=None):
        super().__init__(title=HISTORY_FIELDS[key][0] + '｜虛構案例', timeout=600)
        self.panel, self.key, self.choice = panel, key, choice
        self.detail = discord.ui.TextInput(label=prompt[:45], required=required, max_length=200, default=default)
        self.add_item(self.detail)

    async def on_submit(self, interaction):
        try:
            text = str(self.detail).strip()
            if not text and self.key in self.panel.button_keys:
                self.panel.controller.case.set_social(self.key, 'denied')
            else:
                self.panel.controller.case.set_social(self.key, self.choice, text)
        except ValueError as exc:
            await interaction.response.send_message(str(exc) + '；未儲存。', ephemeral=True)
            return
        self.panel.rebuild()
        await interaction.response.edit_message(content=self.panel.heading(), view=self.panel)
        await self.panel.controller.after_case_change(interaction)

class SocialPanel(discord.ui.View):
    """預設 denied 的下拉選單組：個人病史 ABC + Substance use，或 TOCC（Occupation 為點開輸入的按鈕）。"""
    def __init__(self, controller, fields=SOCIAL, title='個人病史｜ABC + Substance use', button_keys=()):
        super().__init__(timeout=1800)
        self.controller, self.fields, self.title, self.button_keys = controller, fields, title, set(button_keys)
        self.rebuild()

    def rebuild(self):
        self.clear_items()
        case = self.controller.case
        for row, (key, (title, options)) in enumerate(self.fields.items()):
            if key in self.button_keys:
                record = case.social.get(key)
                button = discord.ui.Button(label=case.social_line(key)[:80], row=row,
                                           style=discord.ButtonStyle.success if record else discord.ButtonStyle.secondary)
                async def open_text(interaction, key=key, title=title):
                    record = self.controller.case.social.get(key)
                    await interaction.response.send_modal(SocialModal(
                        self, key, 'other', f'{title}（空白＝denied）', False, default=record['detail'] if record else None))
                button.callback = open_text
                self.add_item(button)
                continue
            current = case.social.get(key, {}).get('choice', 'denied')
            choices = options + [SOCIAL_OTHER]
            menu = discord.ui.Select(placeholder=title, row=row, options=[
                discord.SelectOption(label=f"{title}: {c}", value=c, default=c == current)
                for c, _, _ in choices])
            async def chosen(interaction, key=key, menu=menu, choices=choices):
                choice = menu.values[0]
                _, prompt, required = next(c for c in choices if c[0] == choice)
                if prompt:
                    await interaction.response.send_modal(SocialModal(self, key, choice, prompt, required))
                    return
                self.controller.case.set_social(key, choice)
                self.rebuild()
                await interaction.response.edit_message(content=self.heading(), view=self)
                await self.controller.after_case_change(interaction)
            menu.callback = chosen
            self.add_item(menu)

    def heading(self):
        case = self.controller.case
        hint = '預設 denied；有的話從下拉選單改選' + ('，Occupation 點按鈕輸入職業' if 'occupation' in self.button_keys else '') + '。'
        return h('\n'.join([f'【{self.title}】{hint}'] + [case.social_line(key) for key in self.fields]))

    async def interaction_check(self, interaction):
        if interaction.user.id != self.controller.owner:
            await interaction.response.send_message('此評估只開放建立者操作。', ephemeral=True)
            return False
        return True

class LabPanel(discord.ui.View):
    """抽血與尿液依使用者指定順序排成一則訊息；尿液後接 Nitrite／Ketone／驗孕切換（未驗 → 陽性 → 陰性）。"""
    CYCLE = {None: '陽性', '陽性': '陰性', '陰性': None}

    def __init__(self, controller):
        super().__init__(timeout=1800)
        self.controller = controller
        self.toggles = {}
        for group in LAB_ORDER:
            title = GROUPS[group][0]
            button = discord.ui.Button(label=title, style=discord.ButtonStyle.primary)
            async def open_modal(interaction, group=group):
                await interaction.response.send_modal(MeasureModal(controller, group))
            button.callback = open_modal
            self.add_item(button)
            if group == 'urine':
                for key in QUALITATIVE:
                    toggle = discord.ui.Button()
                    async def cycle(interaction, key=key):
                        case = self.controller.case
                        case.set_qualitative(key, self.CYCLE[case.qualitative.get(key)])
                        self.refresh()
                        await interaction.response.edit_message(view=self)
                        await self.controller.after_case_change(interaction)
                    toggle.callback = cycle
                    self.toggles[key] = toggle
                    self.add_item(toggle)
        self.refresh()

    def refresh(self):
        for key, button in self.toggles.items():
            result = self.controller.case.qualitative.get(key)
            button.label = f"{QUALITATIVE[key]}｜{result or '未驗'}"
            button.style = {'陽性': discord.ButtonStyle.danger, '陰性': discord.ButtonStyle.success}.get(result, discord.ButtonStyle.secondary)

    async def interaction_check(self, interaction):
        if interaction.user.id != self.controller.owner:
            await interaction.response.send_message('此評估只開放建立者操作。', ephemeral=True)
            return False
        return True

LAB_ORDER = ['blood_cbc1', 'blood_cbc2', 'blood_cbc3', 'blood_cbc4', 'blood_inflam', 'blood_renal', 'blood_liver', 'blood_lyte1', 'blood_lyte2',
             'blood_gas', 'blood_bil1', 'blood_bil2', 'blood_cardiac', 'blood_coag', 'urine', 'blood_other']

class RapidTestPanel(discord.ui.View):
    """快篩：點選切換 未驗 → 陽性 → 陰性 → 未驗。"""
    def __init__(self, controller):
        super().__init__(timeout=1800)
        self.controller = controller
        self.toggles = {}
        for key in RAPID_TESTS:
            button = discord.ui.Button()
            async def cycle(interaction, key=key):
                case = self.controller.case
                case.set_qualitative(key, LabPanel.CYCLE[case.qualitative.get(key)])
                self.refresh()
                await interaction.response.edit_message(view=self)
                await self.controller.after_case_change(interaction)
            button.callback = cycle
            self.toggles[key] = button
            self.add_item(button)
        self.refresh()

    def refresh(self):
        for key, button in self.toggles.items():
            result = self.controller.case.qualitative.get(key)
            button.label = f"{RAPID_TESTS[key]}｜{result or '未驗'}"
            button.style = {'陽性': discord.ButtonStyle.danger, '陰性': discord.ButtonStyle.success}.get(result, discord.ButtonStyle.secondary)

    async def interaction_check(self, interaction):
        if interaction.user.id != self.controller.owner:
            await interaction.response.send_message('此評估只開放建立者操作。', ephemeral=True)
            return False
        return True

class CultureModal(discord.ui.Modal):
    def __init__(self, panel, key, state, prompt):
        super().__init__(title=CULTURES[key][0] + '｜虛構案例', timeout=600)
        self.panel, self.key, self.state = panel, key, state
        self.detail = discord.ui.TextInput(label=prompt[:45], required=True, max_length=200)
        self.add_item(self.detail)

    async def on_submit(self, interaction):
        try:
            self.panel.controller.case.set_culture(self.key, self.state, str(self.detail))
        except ValueError as exc:
            await interaction.response.send_message(str(exc) + '；未儲存。', ephemeral=True)
            return
        self.panel.rebuild()
        await interaction.response.edit_message(content=self.panel.heading(), view=self.panel)
        await self.panel.controller.after_case_change(interaction)

class CulturePanel(discord.ui.View):
    """血液／尿液／痰液／其他培養，各一個下拉：未送（預設）、已送待報告、陰性、陽性（輸入菌種）。"""
    def __init__(self, controller):
        super().__init__(timeout=1800)
        self.controller = controller
        self.rebuild()

    def rebuild(self):
        self.clear_items()
        case = self.controller.case
        for row, (key, (title, positive_prompt, pending_prompt)) in enumerate(CULTURES.items()):
            current = case.cultures.get(key, {}).get('state', 'not_sent')
            menu = discord.ui.Select(placeholder=title, row=row, options=[
                discord.SelectOption(label=f'{title}: {label}', value=state, default=state == current)
                for state, label in CULTURE_STATES.items()])
            async def chosen(interaction, key=key, menu=menu, positive_prompt=positive_prompt, pending_prompt=pending_prompt):
                state = menu.values[0]
                prompt = positive_prompt if state == 'positive' else pending_prompt if state in ('pending', 'negative') else None
                if prompt:
                    await interaction.response.send_modal(CultureModal(self, key, state, prompt))
                    return
                self.controller.case.set_culture(key, state)
                self.rebuild()
                await interaction.response.edit_message(content=self.heading(), view=self)
                await self.controller.after_case_change(interaction)
            menu.callback = chosen
            self.add_item(menu)

    def heading(self):
        case = self.controller.case
        return h('\n'.join(['【微生物培養】預設未送；選「陽性」輸入菌種。'] + [case.culture_line(k) for k in CULTURES]))

    async def interaction_check(self, interaction):
        if interaction.user.id != self.controller.owner:
            await interaction.response.send_message('此評估只開放建立者操作。', ephemeral=True)
            return False
        return True

class MeasurePanel(discord.ui.View):
    def __init__(self, controller, groups):
        super().__init__(timeout=1800)
        self.controller = controller
        for key, label in groups:
            button = discord.ui.Button(label=label, style=discord.ButtonStyle.primary)
            async def open_modal(interaction, group=key):
                await interaction.response.send_modal(MeasureModal(controller, group))
            button.callback = open_modal
            self.add_item(button)

    async def interaction_check(self, interaction):
        if interaction.user.id != self.controller.owner:
            await interaction.response.send_message('此評估只開放建立者操作。', ephemeral=True)
            return False
        return True

class _OwnerView(discord.ui.View):
    async def interaction_check(self, interaction):
        if interaction.user.id != self.controller.owner:
            await interaction.response.send_message('此評估只開放建立者操作。', ephemeral=True)
            return False
        return True

class ComplaintPicker(_OwnerView):
    """主訴：先選分類（7 類），再在該分類多選主訴；可跨分類累加。取消主訴不刪除已填答案。"""
    def __init__(self, controller):
        super().__init__(timeout=1800)
        self.controller = controller
        self.message = None
        self.category = None
        self.rebuild()

    def rebuild(self):
        self.clear_items()
        case = self.controller.case
        if self.category is None and case.complaints:
            self.category = cm.COMPLAINTS[case.complaints[-1]]['category']
        counts = {c: sum(cm.COMPLAINTS[k]['category'] == c for k in case.complaints) for c in cm.CATEGORIES}
        category = discord.ui.Select(placeholder='① 選分類', row=0, options=[
            discord.SelectOption(label=c + (f'｜已選 {counts[c]}' if counts[c] else ''), value=c, default=c == self.category)
            for c in cm.CATEGORIES])
        async def choose_category(interaction):
            self.category = category.values[0]
            self.rebuild()
            await interaction.response.edit_message(content=self.heading(), view=self)
        category.callback = choose_category
        self.add_item(category)
        if self.category is None:
            self.add_item(discord.ui.Select(placeholder='② 先選分類，再勾主訴', row=1, disabled=True,
                                            options=[discord.SelectOption(label='請先選分類', value='none')]))
        else:
            keys = [k for k in cm.COMPLAINT_ORDER if cm.COMPLAINTS[k]['category'] == self.category]
            menu = discord.ui.Select(placeholder=f'② 勾選{self.category}主訴（可複選）', row=1, min_values=0, max_values=len(keys),
                                     options=[discord.SelectOption(label=cm.COMPLAINTS[k]['label'], value=k, default=k in case.complaints)
                                              for k in keys])
            async def choose(interaction, keys=keys):
                chosen = set(menu.values)
                kept = [k for k in case.complaints if k not in keys or k in chosen]
                await self.apply(interaction, kept + [k for k in keys if k in chosen and k not in kept])
            menu.callback = choose
            self.add_item(menu)
        related = [r for k in case.complaints for r in cm.COMPLAINTS[k]['related_complaints'] if r not in case.complaints]
        for key in list(dict.fromkeys(related))[:5]:
            button = discord.ui.Button(label='＋' + cm.COMPLAINTS[key]['label'], style=discord.ButtonStyle.secondary, row=2)
            async def add(interaction, key=key):
                self.category = cm.COMPLAINTS[key]['category']
                await self.apply(interaction, case.complaints + [key])
            button.callback = add
            self.add_item(button)

    async def apply(self, interaction, keys):
        self.controller.case.set_complaints(keys)
        self.rebuild()
        await interaction.response.edit_message(content=self.heading(), view=self)
        for callback in self.controller.on_complaints_change:
            await callback()
        await self.controller.after_case_change(interaction)

    def heading(self):
        case = self.controller.case
        chosen = '、'.join(cm.COMPLAINTS[k]['label'] for k in case.complaints) or '未選'
        lines = [f'【主訴】已選：{chosen}',
                 '先選分類再勾主訴，可跨分類複選；取消主訴不刪除已填答案，重新勾回即恢復。']
        hidden = [cm.COMPLAINTS[k]['label'] for k in cm.COMPLAINT_ORDER if k not in case.complaints and case.answered(k)]
        if hidden:
            lines.append('已取消但保留答案（不列入摘要）：' + '、'.join(hidden))
        if case.complaints:
            lines.append('灰色「＋」按鈕＝常一起評估的主訴，點一下加入。')
        lines.append('模組內容為草稿，尚未經臨床驗證。')
        return h('\n'.join(lines))

class ComplaintNotesModal(discord.ui.Modal):
    def __init__(self, panel):
        label = cm.COMPLAINTS[panel.current]['label']
        super().__init__(title=f'{label}｜補充說明（虛構案例）'[:45], timeout=600)
        self.panel = panel
        self.fields = {}
        for key, text in cm.notes_fields(panel.current):
            item = discord.ui.TextInput(label=text[:45], required=False, style=discord.TextStyle.paragraph,
                                        max_length=500, default=panel.controller.case.values.get(key) or None)
            self.fields[key] = item
            self.add_item(item)

    async def on_submit(self, interaction):
        try:
            self.panel.controller.case.set_values({k: str(v) for k, v in self.fields.items()})
        except ValueError as exc:
            await interaction.response.send_message(str(exc) + '；未儲存，請重新輸入。', ephemeral=True)
            return
        await self.panel.show(interaction)
        await self.panel.controller.after_case_change(interaction)

class ComplaintPanel(_OwnerView):
    """Present illness：所選主訴的區段在同一則訊息原地分頁（不另發訊息，iPhone 不跳動）。"""
    def __init__(self, controller):
        super().__init__(timeout=1800)
        self.controller = controller
        self.message = None
        self.current = None
        self.index = 0
        self.rebuild()

    def sync(self):
        complaints = self.controller.case.complaints
        if self.current not in complaints:
            self.current, self.index = (complaints[0] if complaints else None), 0

    def section(self):
        return cm.sections(self.current)[self.index]

    def answers(self, s):
        case = self.controller.case
        yes, no = case.selections.get(s['key'], []), case.selections.get(s['key'] + '_no', [])
        if s['type'] == 'tristate':
            parts = (['有：' + '、'.join(yes)] if yes else []) + (['無：' + '、'.join(no)] if no else [])
            return '｜'.join(parts)
        return '、'.join(yes)

    def move(self, step):
        complaints = self.controller.case.complaints
        position = complaints.index(self.current)
        self.index += step
        if self.index < 0 and position > 0:
            self.current = complaints[position - 1]
            self.index = len(cm.sections(self.current)) - 1
        elif self.index >= len(cm.sections(self.current)) and position < len(complaints) - 1:
            self.current, self.index = complaints[position + 1], 0
        self.index = max(0, min(self.index, len(cm.sections(self.current)) - 1))

    def rebuild(self):
        self.clear_items()
        self.sync()
        if self.current is None:
            return
        case = self.controller.case
        complaints = case.complaints
        secs = cm.sections(self.current)
        self.index = min(self.index, len(secs) - 1)
        if len(complaints) > 1:
            menu = discord.ui.Select(placeholder='切換主訴', options=[
                discord.SelectOption(label=cm.COMPLAINTS[k]['label'], value=k, default=k == self.current,
                                     description=f'已填 {case.answered(k)} 項') for k in complaints])
            async def switch(interaction, menu=menu):
                self.current, self.index = menu.values[0], 0
                await self.show(interaction)
            menu.callback = switch
            self.add_item(menu)
        pages = discord.ui.Select(placeholder='選擇區段', options=[
            discord.SelectOption(label=f'{i + 1}. {s["title"]}'[:100], value=str(i), default=i == self.index,
                                 description=(self.answers(s) or '未填')[:100]) for i, s in enumerate(secs)])
        async def page(interaction):
            self.index = int(pages.values[0])
            await self.show(interaction)
        pages.callback = page
        self.add_item(pages)
        s = secs[self.index]
        for option in s['options']:
            if s['type'] == 'tristate':
                state = case.tristate(s['key'], option)
                style = {'有': discord.ButtonStyle.success, '無': discord.ButtonStyle.danger}.get(state, discord.ButtonStyle.secondary)
                label = f'{state}｜{option}'
            else:
                on = option in case.selections.get(s['key'], [])
                style = discord.ButtonStyle.success if on else discord.ButtonStyle.secondary
                label = ('✓ ' if on else '') + option
            button = discord.ui.Button(label=label[:80], style=style)
            async def press(interaction, option=option, s=s):
                try:
                    if s['type'] == 'tristate':
                        case.cycle_tristate(s['key'], option)
                    else:
                        case.toggle_option(s['key'], option)
                except ValueError as exc:
                    await interaction.response.send_message(str(exc), ephemeral=True)
                    return
                await self.show(interaction)
                await self.controller.after_case_change(interaction)
            button.callback = press
            self.add_item(button)
        position = complaints.index(self.current)
        first, last = position == 0 and self.index == 0, position == len(complaints) - 1 and self.index == len(secs) - 1
        for label, step, disabled in (('◀ 上一段', -1, first), ('下一段 ▶', 1, last)):
            nav = discord.ui.Button(label=label, style=discord.ButtonStyle.primary, disabled=disabled)
            async def go(interaction, step=step):
                self.move(step)
                await self.show(interaction)
            nav.callback = go
            self.add_item(nav)
        notes = discord.ui.Button(label='補充說明…', style=discord.ButtonStyle.primary)
        async def open_notes(interaction):
            await interaction.response.send_modal(ComplaintNotesModal(self))
        notes.callback = open_notes
        self.add_item(notes)

    def heading(self):
        self.sync()
        if self.current is None:
            return h('【Present illness】請先在上方「主訴」選擇（可複選）；選好後這裡會出現問題。')
        case, m = self.controller.case, cm.COMPLAINTS[self.current]
        secs, s = cm.sections(self.current), self.section()
        complaints = case.complaints
        where = f'主訴 {complaints.index(self.current) + 1}/{len(complaints)}・' if len(complaints) > 1 else ''
        lines = [f"【Present illness｜{m['label']}】{where}第 {self.index + 1}/{len(secs)} 段",
                 f"**{s['title']}**　" + ('點選切換 未知 → 有 → 無 → 未知（其他／不確定只有 未知 ↔ 有）'
                                         if s['type'] == 'tristate' else '可複選，再點取消；未選＝未知'),
                 '目前：' + (self.answers(s) or '未填（未知）')]
        notes = [f'{label}：{case.values[k]}' for k, label in cm.notes_fields(self.current) if case.values.get(k)]
        lines += notes[:3]
        lines.append('⚠ 危險徵象（草稿）：' + '、'.join(m['red_flags']))
        if self.current in cm.UNCOVERED_TESTS:
            lines.append('未設欄位：' + '、'.join(cm.UNCOVERED_TESTS[self.current]) + '（結果寫在「影像與其他檢查」）')
        if self.current in cm.ELSEWHERE_TESTS:
            lines.append('其他區記錄：' + '；'.join(cm.ELSEWHERE_TESTS[self.current]))
        return h('\n'.join(lines))[:1900]

    async def show(self, interaction):
        self.rebuild()
        await interaction.response.edit_message(content=self.heading(), view=self)

    async def redraw(self):
        self.rebuild()
        if self.message:
            await self.message.edit(content=self.heading(), view=self)

def lab_heading(case):
    lines = ['【抽血與尿液】點組別輸入數值，空白為未驗；Nitrite、Ketone、驗孕點選切換 未驗 → 陽性 → 陰性。']
    suggested = [g for g in LAB_ORDER if any(g in cm.COMPLAINTS[k]['suggested_labs'] for k in case.complaints)]
    if suggested:
        lines.append('依主訴常用（草稿，依個案選擇）：' + '、'.join(GROUPS[g][0] for g in suggested))
    return h('\n'.join(lines))

async def send_overview(channel, owner, complaints=None):
    """complaints=None 沿用腹痛預設（腹痛總覽測試）；[] 為「新病人」從選主訴開始。"""
    controller, panels = make_overview(owner, complaints)
    controller.on_complaints_change = []
    controller.overview_message = await channel.send(case_overview(controller.case))
    basics = BasicsPanel(controller)
    basics.message = await channel.send(basics.heading(), view=basics)
    controller.after_measure_save = basics.refresh_message
    async def notes(title, fields, hint='空白為未知，可輸入明確陰性。'):
        await channel.send(h('【' + title + '】' + hint), view=NotesPanel(controller, title, fields))
    picker = ComplaintPicker(controller)
    picker.message = await channel.send(picker.heading(), view=picker)
    present = ComplaintPanel(controller)
    present.message = await channel.send(present.heading(), view=present)
    async def refresh_basics():
        if basics.message:
            await basics.message.edit(content=basics.heading(), view=basics)
    controller.on_complaints_change += [present.redraw, refresh_basics]
    for panel in panels:
        panel.message = await channel.send(panel.heading(), view=panel)
    await notes('其他疾病／癌症細節', [('disease_history', '清單外的疾病及其治療')])
    default_none = DefaultNonePanel(controller)
    await channel.send(default_none.heading(), view=default_none)
    social = SocialPanel(controller)
    await channel.send(social.heading(), view=social)
    await notes('其他個人病史補充', [('personal_history', '其他個人病史及生活習慣')])
    tocc = SocialPanel(controller, TOCC, 'TOCC', button_keys=('occupation',))
    await channel.send(tocc.heading(), view=tocc)
    await channel.send(h('【生命徵象】輸入血壓、心率、呼吸、體溫及血氧。'), view=MeasurePanel(controller, [('vitals1', '血壓、心率、呼吸'), ('vitals_temperature', '體溫、血氧')]))
    await notes('理學檢查補充', [('exam_notes', '理學檢查發現')], '各主訴的理學檢查在 Present illness；這裡補充其他發現。')
    lab_message = await channel.send(lab_heading(controller.case), view=LabPanel(controller))
    async def refresh_labs():
        if lab_message:
            await lab_message.edit(content=lab_heading(controller.case))
    controller.on_complaints_change.append(refresh_labs)
    await channel.send(h('【快篩】點選切換 未驗 → 陽性 → 陰性。'), view=RapidTestPanel(controller))
    culture = CulturePanel(controller)
    await channel.send(culture.heading(), view=culture)
    await notes('影像與其他檢查', [('imaging', '影像、心電圖等：種類、時間及結果')], '空白為未知；心電圖等本工具未設欄位的檢查也寫在這裡。')
    await channel.send(h('【抽血、完整摘要與鑑別】選擇數值表單；確認摘要後選擇模型。'), view=controller)
