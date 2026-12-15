"""Standalone Discord intake prototype. Synthetic cases only; no model calls."""
import os
import asyncio
import json
import subprocess
import discord
from discord import app_commands
from intake import Intake, SECTIONS, MEASURES
from model_runner import generate
from complaints import model_context
from email_flow import draft_and_send, EmailError

TOKEN = os.environ.get("ADMISSION_DISCORD_BOT_TOKEN")
USER_ID = os.environ.get("ADMISSION_DISCORD_USER_ID")
GUILD_ID = os.environ.get("ADMISSION_DISCORD_GUILD_ID")

class Client(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.none())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        guild = discord.Object(id=int(GUILD_ID))
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)

client = Client()
model_lock = asyncio.Lock()

class EmailRetryView(discord.ui.View):
    def __init__(self, controller, snapshot, sections, engine):
        super().__init__(timeout=1800)
        self.controller, self.snapshot, self.sections, self.engine = controller, snapshot, sections, engine

    async def interaction_check(self, interaction):
        return await self.controller.interaction_check(interaction)

    @discord.ui.button(label='重試寄信', style=discord.ButtonStyle.secondary)
    async def retry(self, interaction, button):
        await interaction.response.defer(ephemeral=True, thinking=True)
        await self.controller.send_result_email(interaction, self.snapshot, self.sections, self.engine)

class BisapModal(discord.ui.Modal, title="BISAP｜限虛構病例"):
    applicable = discord.ui.TextInput(label="已確診胰臟炎且資料於入院24小時內？填 yes", max_length=3)
    age = discord.ui.TextInput(label="年齡（歲）", required=False, max_length=4)
    bun = discord.ui.TextInput(label="BUN（mg/dL）", required=False, max_length=8)
    gcs = discord.ui.TextInput(label="GCS（3–15）", required=False, max_length=3)
    signs = discord.ui.TextInput(label="SIRS ≥2 與肋膜積液：yes/no/unknown,yes/no/unknown", required=False, max_length=32)
    def __init__(self, parent):
        super().__init__(timeout=600)
        self.parent_view = parent
    async def on_submit(self, interaction):
        if str(self.applicable).strip().lower() != 'yes':
            await interaction.response.send_message('未確認適用條件，未計算。', ephemeral=True)
            return
        try:
            vals = {k: str(getattr(self, k)).strip() for k in ('age', 'bun', 'gcs')}
            signs = str(self.signs).strip().lower().split(',') if str(self.signs).strip() else ['unknown', 'unknown']
            if len(signs) != 2 or any(s not in ('yes', 'no', 'unknown') for s in signs):
                raise ValueError('請以 yes/no/unknown,yes/no/unknown 輸入兩項。')
            vals.update(sirs=signs[0], effusion=signs[1])
            request = {'tool':'bisap', 'confirmed_pancreatitis':True, 'within24':True, 'values':vals}
            proc = await asyncio.to_thread(subprocess.run, ['node', os.path.join(os.path.dirname(__file__), 'compass_bridge.mjs')], input=json.dumps(request), text=True, capture_output=True, timeout=10)
            if proc.returncode:
                raise ValueError('計算失敗，請檢查輸入。')
            result = json.loads(proc.stdout)
            score = result['score']
            status = f"{score['min']} 分" if score['complete'] else f"{score['min']}–{score['max']} 分（缺值可能範圍）"
            self.parent_view.score_text = f"BISAP: {status}；{result['purpose']}；缺項：{', '.join(score['missing']) or '無'}。"
            self.parent_view.score_snapshot = self.parent_view.case.summary()
            warnings = '\n'.join(result['warnings'])
            await interaction.response.send_message(f"BISAP：{status}\n用途：{result['purpose']}\n缺項：{', '.join(score['missing']) or '無'}\n{warnings}\n來源：Clinical Compass；教育原型，尚未臨床驗證。"[:1900], ephemeral=True)
        except (ValueError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
            await interaction.response.send_message(str(exc), ephemeral=True)

class Details(discord.ui.Modal, title="腹痛：數值及補充（虛構案例）"):
    pain = discord.ui.TextInput(label="疼痛分數 0–10", required=False, max_length=5)
    duration = discord.ui.TextInput(label="發作時間與病程", required=False, max_length=200)
    vitals = discord.ui.TextInput(label="生命徵象及單位", required=False, max_length=200)
    labs = discord.ui.TextInput(label="檢驗／影像及時間", required=False, max_length=300)
    other = discord.ui.TextInput(label="其他補充與明確陰性", required=False, style=discord.TextStyle.paragraph, max_length=300)
    def __init__(self, parent):
        super().__init__(timeout=600)
        self.parent_view = parent
        for name in ("pain", "duration", "vitals", "labs", "other"):
            getattr(self, name).default = parent.case.values.get(name, "")

    async def on_submit(self, interaction):
        try:
            self.parent_view.case.set_values({k: str(getattr(self, k)) for k in ("pain", "duration", "vitals", "labs", "other")})
        except ValueError as exc:
            await interaction.response.send_message(str(exc) + "，請重新開啟表單。", ephemeral=True)
            return
        await interaction.response.defer()
        if getattr(self.parent_view, 'after_case_change', None):
            await self.parent_view.after_case_change(interaction)

GROUPS = {
    'age':('年齡', ['age']),
    'vitals_temperature':('體溫與血氧', ['temperature', 'spo2']),
    'vitals1':('生命徵象 1', ['sbp','dbp','hr','rr']),
    'vitals2':('基本資料及生命徵象 2', ['age','temperature','spo2']),
    # Discord 表單一次最多 5 格；超過拆成 ①②（使用者 2026-12-15 指定分組順序）
    'blood_cbc1':('血球 ①', ['wbc','rbc','hb','hct','platelets']),
    'blood_cbc2':('血球 ②', ['mcv','mch','mchc']),
    'blood_cbc3':('血球 ③ 分類', ['neutrophil','band','lymphocyte']),
    'blood_cbc4':('血球 ④ 分類', ['monocyte','eosinophil','basophil']),
    'blood_inflam':('發炎', ['crp','procalcitonin']),
    'blood_renal':('腎功能', ['bun','creatinine']),
    'blood_liver':('肝功能', ['ast','alt','albumin','glucose']),
    'blood_lyte1':('電解質 ①', ['sodium','potassium','chloride']),
    'blood_lyte2':('電解質 ②', ['calcium','magnesium','phosphate']),
    'blood_gas':('血液氣體', ['ph','pco2','hco3','lactate']),
    'blood_bil1':('膽道胰臟 ①', ['bilirubin','direct_bilirubin','alp','ggt']),
    'blood_bil2':('膽道胰臟 ②', ['lipase','amylase']),
    'blood_cardiac':('心臟', ['troponin','ck','ntprobnp']),
    'blood_coag':('凝血', ['pt','inr','aptt','ddimer']),
    'urine':('尿液鏡檢', ['urine_wbc','urine_rbc']),
    'blood_other':('其他', ['ammonia','bhb','tsh','uric_acid','ldh']),
}

class MeasureModal(discord.ui.Modal):
    def __init__(self, parent, group, after_save=None):
        title, self.keys = GROUPS[group]
        super().__init__(title=title + '｜虛構病例', timeout=600)
        self.parent_view = parent
        self.after_save = after_save or getattr(parent, 'after_measure_save', None)
        self.inputs = {}
        existing = parent.case.measurements
        for key in self.keys:
            label, unit = MEASURES[key]
            item = discord.ui.TextInput(label=label if unit in ('—', 'ratio') else f'{label}（{unit}）', required=False, max_length=16,
                default=str(existing[key]['value']) if existing.get(key) else None)
            self.inputs[key] = item
            self.add_item(item)

    async def on_submit(self, interaction):
        try:
            self.parent_view.case.set_measurements({k:str(v) for k,v in self.inputs.items()})
            await interaction.response.defer()
            if self.after_save:
                await self.after_save(interaction)
        except ValueError as exc:
            await interaction.response.send_message(str(exc) + '；未儲存本頁，請重新輸入。', ephemeral=True)

class IntakeView(discord.ui.View):
    def __init__(self, owner):
        super().__init__(timeout=1800)
        self.owner = owner
        self.case = Intake()
        self.index = 0
        self.reviewed_summary = None
        self.email_state = {}
        self.email_lock = asyncio.Lock()
        self.score_text = None
        self.score_snapshot = None
        self.refresh_select()
        groups = discord.ui.Select(placeholder='選擇生命徵象或抽血表單', options=[discord.SelectOption(label=v[0],value=k) for k,v in GROUPS.items()], row=3)
        async def group_callback(interaction):
            await interaction.response.send_modal(MeasureModal(self, groups.values[0]))
        groups.callback = group_callback
        self.add_item(groups)

    async def interaction_check(self, interaction):
        if interaction.user.id != self.owner:
            await interaction.response.send_message("此評估只開放建立者操作。", ephemeral=True)
            return False
        return True

    def refresh_select(self):
        for item in list(self.children):
            if isinstance(item, discord.ui.Select) and item.row == 0:
                self.remove_item(item)
        key, title, options = SECTIONS[self.index]
        selected = self.case.selections.get(key, [])
        menu = discord.ui.Select(placeholder=f"{self.index + 1}/{len(SECTIONS)} {title}（可複選）", min_values=0, max_values=len(options), options=[discord.SelectOption(label=o, value=o, default=o in selected) for o in options], row=0)
        async def selected_callback(interaction):
            try:
                self.case.set_selection(key, menu.values)
            except ValueError as exc:
                await interaction.response.send_message(str(exc), ephemeral=True)
                return
            await interaction.response.edit_message(content=self.heading(), view=self)
        menu.callback = selected_callback
        self.add_item(menu)

    def heading(self):
        key, title, _ = SECTIONS[self.index]
        chosen = '、'.join(self.case.selections.get(key, [])) or '尚未選擇'
        return f"虛構案例｜{self.index + 1}/{len(SECTIONS)} {title}\n已選：{chosen}\n未選項目為未知，不代表否認。"

    @discord.ui.button(label="上一頁", row=1)
    async def previous(self, interaction, button):
        self.index = max(0, self.index - 1)
        self.refresh_select()
        await interaction.response.edit_message(content=self.heading(), view=self)

    @discord.ui.button(label="下一頁", row=1)
    async def next_page(self, interaction, button):
        self.index = min(len(SECTIONS) - 1, self.index + 1)
        self.refresh_select()
        await interaction.response.edit_message(content=self.heading(), view=self)

    @discord.ui.button(label="數值與補充", style=discord.ButtonStyle.primary, row=1)
    async def details(self, interaction, button):
        await interaction.response.send_modal(Details(self))

    @discord.ui.button(label="查看摘要", style=discord.ButtonStyle.success, row=1)
    async def summary(self, interaction, button):
        self.reviewed_summary = self.case.summary()
        chunks = [self.reviewed_summary[i:i+1800] for i in range(0, len(self.reviewed_summary), 1800)]
        await interaction.response.send_message(f'（1/{len(chunks)}）\n{chunks[0]}', ephemeral=True)
        for index, chunk in enumerate(chunks[1:], 2):
            await interaction.followup.send(f'（{index}/{len(chunks)}）\n{chunk}', ephemeral=True)

    async def run_model(self, interaction, engine):
        if self.reviewed_summary != self.case.summary():
            await interaction.response.send_message('請先查看目前摘要，再確認送出。', ephemeral=True)
            return
        if model_lock.locked():
            await interaction.response.send_message('已有鑑別任務執行中，請稍後再試；目前資料仍保留。', ephemeral=True)
            return
        snapshot = self.reviewed_summary
        await interaction.response.defer(thinking=True, ephemeral=True)
        try:
            async with model_lock:
                sections = await asyncio.to_thread(generate, snapshot + model_context(self.case.complaints), engine)
            lines = [f'虛構案例｜{engine} 初步鑑別（需人工審閱；不可遺漏清單不代表完整排除）']
            if snapshot != self.case.summary():
                lines.append('注意：產生期間收案資料已變更；此結果依舊摘要產生，請重新確認並產生。')
            for key, title in [('main_differential', '主要鑑別'), ('must_not_miss', '不可遺漏診斷')]:
                lines.append('【' + title + '】')
                if not sections[key]:
                    lines.append('模型未列出；不代表已排除。')
                for c in sections[key]:
                    lines.append(f"{c['english_diagnosis']} ({c['certainty']})\n支持：{c['support']}\n待補：{c['missing']}")
            if self.score_text and self.score_snapshot == snapshot and snapshot == self.case.summary():
                lines.append('Clinical Compass｜' + self.score_text)
            elif self.score_text:
                lines.append('Clinical Compass：收案資料已變更，請重新確認並計算 BISAP。')
            text = '\n\n'.join(lines)
            chunks = [text[i:i+1800] for i in range(0, len(text), 1800)]
            for index, chunk in enumerate(chunks):
                await interaction.followup.send(f'（{index + 1}/{len(chunks)}）\n{chunk}', ephemeral=True)
            await self.send_result_email(interaction, snapshot, sections, engine)
        except (RuntimeError, subprocess.TimeoutExpired):
            await interaction.followup.send('模型執行失敗或逾時，資料仍保留，可稍後重試。', ephemeral=True)

    async def send_result_email(self, interaction, snapshot, sections, engine):
        async with self.email_lock:
            if snapshot != self.case.summary() or snapshot != self.reviewed_summary:
                await interaction.followup.send('資料已變更；請重新確認摘要並產生鑑別，未寄送信件。', ephemeral=True)
                return
            try:
                result = await asyncio.to_thread(draft_and_send, snapshot, sections, engine, self.email_state)
            except EmailError as exc:
                await interaction.followup.send(str(exc), ephemeral=True,
                    view=EmailRetryView(self, snapshot, sections, engine))
                return
            except Exception:
                await interaction.followup.send('寄信流程發生錯誤，問診資料仍保留；請檢查設定與 Mail.app。',
                    ephemeral=True, view=EmailRetryView(self, snapshot, sections, engine))
                return
            if result == 'dry_run':
                await interaction.followup.send('已完成寄信內容 dry-run；尚未寄出。', ephemeral=True)
            else:
                await interaction.followup.send('信件已提交 Mail.app，請確認寄送狀態。', ephemeral=True)

    @discord.ui.button(label="確認摘要並用 Claude", row=2)
    async def claude(self, interaction, button):
        await self.run_model(interaction, 'claude')

    @discord.ui.button(label="確認摘要並用 Codex", row=2)
    async def codex(self, interaction, button):
        await self.run_model(interaction, 'codex')

    # BISAP 按鈕依使用者要求移除（2026-12-15）；BisapModal 與 compass_bridge.mjs 保留，待日後依診斷推薦工具時再接。

@client.tree.command(name="abdominal_intake", description="腹痛問診原型（僅限虛構案例）")
async def abdominal_intake(interaction: discord.Interaction):
    if interaction.user.id != int(USER_ID) or not interaction.guild or interaction.guild.id != int(GUILD_ID):
        await interaction.response.send_message("此測試功能未開放。", ephemeral=True)
        return
    view = IntakeView(interaction.user.id)
    await interaction.response.send_message(view.heading(), view=view, ephemeral=True)

if __name__ == '__main__':
    if not TOKEN or not USER_ID or not GUILD_ID or not USER_ID.isdigit() or not GUILD_ID.isdigit():
        raise SystemExit("請設定獨立測試 bot token、允許使用者 ID 與測試伺服器 ID。")
    client.run(TOKEN)
