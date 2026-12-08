"""Multi-message Discord overview for synthetic abdominal-pain cases."""
import discord
from intake import SECTIONS
from discord_prototype import IntakeView, MeasureModal

TRISTATE = {'associated', 'history', 'exam'}
PANELS = [section for section in SECTIONS if not section[0].endswith('_no')]

class BasicsPanel(discord.ui.View):
    def __init__(self, controller):
        super().__init__(timeout=1800)
        self.controller = controller
        self.message = None
        select = discord.ui.Select(placeholder='選擇性別（病史記錄）', options=[
            discord.SelectOption(label=value, value=value) for value in ('未知', '男性', '女性', '其他')
        ], row=0)
        async def choose_sex(interaction):
            self.controller.case.set_sex(select.values[0])
            await interaction.response.edit_message(content=self.heading(), view=self)
        select.callback = choose_sex
        self.add_item(select)

    async def interaction_check(self, interaction):
        if interaction.user.id != self.controller.owner:
            await interaction.response.send_message('此評估只開放建立者操作。', ephemeral=True)
            return False
        return True

    def heading(self):
        case = self.controller.case
        def show(key):
            record = case.measurements.get(key)
            return f"{record['value']:g} {record['unit']}（{record['time']}）" if record else '未填'
        return ('【基本資料及生命徵象｜虛構案例】\n'
                f"性別：{case.demographics.get('sex', '未知')}｜年齡：{show('age')}\n"
                f"收縮壓：{show('sbp')}｜舒張壓：{show('dbp')}\n"
                f"心率：{show('hr')}｜呼吸頻率：{show('rr')}\n"
                f"體溫：{show('temperature')}｜SpO₂：{show('spo2')}\n"
                '選擇性別或點按鈕輸入數值；空白為未知。')

    async def refresh_message(self, interaction):
        if self.message:
            await self.message.edit(content=self.heading(), view=self)

    @discord.ui.button(label='輸入血壓、心率、呼吸', style=discord.ButtonStyle.primary, row=1)
    async def vitals1(self, interaction, button):
        await interaction.response.send_modal(MeasureModal(self.controller, 'vitals1', self.refresh_message))

    @discord.ui.button(label='輸入年齡、體溫、血氧', style=discord.ButtonStyle.primary, row=1)
    async def vitals2(self, interaction, button):
        await interaction.response.send_modal(MeasureModal(self.controller, 'vitals2', self.refresh_message))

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

    def heading(self):
        if self.key in TRISTATE:
            return f'【{self.title}】點選切換：未知 → 有 → 無 → 未知'
        return f'【{self.title}】點選選取或取消；未選為未知'

def make_overview(owner):
    controller = IntakeView(owner)
    # Keep the existing laboratory, summary, model and calculator controls.
    for item in list(controller.children):
        if isinstance(item, discord.ui.Select) and item.row == 0:
            controller.remove_item(item)
        elif isinstance(item, discord.ui.Button) and item.label in ('上一頁', '下一頁'):
            controller.remove_item(item)
    return controller, [Panel(controller, section) for section in PANELS]

async def send_overview(channel, owner):
    controller, panels = make_overview(owner)
    await channel.send('腹痛總覽｜僅供虛構案例。以下區塊可上下捲動，未填為未知。', view=controller)
    basics = BasicsPanel(controller)
    basics.message = await channel.send(basics.heading(), view=basics)
    controller.after_measure_save = basics.refresh_message
    for panel in panels:
        await channel.send(panel.heading(), view=panel)
