"""Synthetic-case email draft and guarded Mail.app hand-off; dry-run by default."""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import sqlite3
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORKFLOW = Path.home() / 'medical-answer-email-workflow'
LOCAL_CONFIG = ROOT / 'email_local.json'
MEDMAIL_CONFIG = WORKFLOW / 'local_config.json'
LEDGER = ROOT / 'data' / 'email_ledger.sqlite3'

class EmailError(Exception):
    pass

class AmbiguousDelivery(EmailError):
    pass

# Basic blocking only: cannot prove a case is synthetic or detect every identifier.
IDENTIFIERS = (
    ('身分證字號', re.compile(r'(?i)(?<![A-Z0-9])[A-Z][1289]\d{8}(?!\d)')),
    ('姓名', re.compile(r'(?i)(?:姓名|病人姓名|patient\s*name|name)\s*[:：=]\s*[^\s，,；;]+')),
    ('病歷號', re.compile(r'(?i)(?:病歷號碼|病歷號|病歷|chart\s*(?:no\.?|number)|MRN)\s*[:：#=]?\s*[A-Z0-9-]{3,}')),
    ('出生日期', re.compile(r'(?i)(?:出生日期|出生年月日|生日|date\s+of\s+birth|DOB)\s*[:：=]?\s*\d')),
    ('床號', re.compile(r'(?i)(?:床號|病床號|bed\s*(?:no\.?|number))\s*[:：#=]?\s*[A-Z0-9-]+')),
)

def identifier_hits(text: str) -> list[str]:
    return [label for label, pattern in IDENTIFIERS if pattern.search(text)]

def build_message(snapshot: str, sections: dict, engine: str, compass: str = '') -> str:
    if not snapshot.strip() or engine not in ('claude', 'codex'):
        raise EmailError('摘要或模型資料無效')
    lines = ['虛構案例', '未列項目為未知，不代表陰性。', '', '【醫師確認的摘要】', snapshot,
             '', f'【{engine} 初步鑑別】']
    for key, title in (('main_differential', '主要鑑別'), ('must_not_miss', '不可遺漏診斷')):
        lines.append(f'\n【{title}】')
        items = sections.get(key, [])
        if not items:
            lines.append('模型未列出；不代表已排除。')
        for item in items:
            lines.append(f"{item['english_diagnosis']} ({item['certainty']})\n支持：{item['support']}\n待補：{item['missing']}")
    if compass:
        lines += ['', '【Clinical Compass 計算（醫師確認適用條件後執行）】', compass]
    return '\n'.join(lines)

def load_config(path: Path = LOCAL_CONFIG) -> dict:
    try:
        config = json.loads(path.read_text(encoding='utf-8'))
        recipient = config['recipient']
        if not isinstance(recipient, str) or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', recipient):
            raise ValueError('recipient')
        if config.get('auto_send') is not True or config.get('subject') != 'new pa':
            raise ValueError('config')
        if not isinstance(config.get('dry_run'), bool):
            raise ValueError('dry run setting')
        if config['dry_run'] is False:
            if config.get('mode') not in ('preview_once', 'automatic'):
                raise ValueError('delivery mode')
            if config['mode'] == 'preview_once' and recipient != config.get('preview_recipient'):
                raise ValueError('preview recipient')
        return config
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
        raise EmailError('寄信設定無效，或真實寄送尚未經核准；問診資料仍保留。') from None

def reserve_delivery(digest: str, preview_once: bool = False) -> None:
    """Persist an opaque fingerprint before hand-off, including across process restarts."""
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(LEDGER, timeout=10) as db:
        db.execute('CREATE TABLE IF NOT EXISTS deliveries (fingerprint TEXT PRIMARY KEY, status TEXT NOT NULL)')
        try:
            if preview_once:
                db.execute('INSERT INTO deliveries VALUES (?, ?)', ('one_time_preview', 'uncertain'))
            db.execute('INSERT INTO deliveries VALUES (?, ?)', (digest, 'uncertain'))
        except sqlite3.IntegrityError:
            raise EmailError('預覽已提交或寄送結果不明，為避免重複不再寄送；請先確認 Mail.app。') from None

def mark_submitted(digest: str) -> None:
    with sqlite3.connect(LEDGER, timeout=10) as db:
        db.execute('UPDATE deliveries SET status = ? WHERE fingerprint = ?', ('submitted', digest))

def draft_and_send(snapshot: str, sections: dict, engine: str, state: dict, config_path: Path = LOCAL_CONFIG, adapter=None, compass: str = '') -> str:
    """Retries are allowed before submission; uncertain hand-offs remain blocked across restarts."""
    body = build_message(snapshot, sections, engine, compass)
    hits = identifier_hits(body)
    if hits:
        raise EmailError('疑似含識別資訊（' + '、'.join(hits) + '），已拒絕寄送。')
    config = load_config(config_path)
    # A result mail is a second, separate delivery: same case, different content.
    digest = hashlib.sha256((snapshot + ('\0compass\0' + compass if compass else '')).encode('utf-8')).hexdigest()
    if state.get(digest) in ('submitted', 'uncertain'):
        raise EmailError('此摘要已提交或寄送結果不明，為避免重複不再寄送；請先確認 Mail.app。')
    if config['dry_run']:
        return 'dry_run'
    # Live delivery is enabled only through local, untracked configuration.
    if str(WORKFLOW) not in sys.path:
        sys.path.insert(0, str(WORKFLOW))
    from medmail.mail import MacOSMailAdapter
    try:
        sender = json.loads(MEDMAIL_CONFIG.read_text(encoding='utf-8'))['sender']
    except (OSError, ValueError, KeyError, TypeError):
        raise EmailError('寄件帳號設定無法讀取，請檢查設定後重試。') from None
    with tempfile.TemporaryDirectory(prefix='admission-email-') as tmp:
        markdown_path = Path(tmp) / 'report.md'
        html_path = Path(tmp) / 'report.html'
        markdown_path.write_text(body, encoding='utf-8')
        html_path.write_text('<!doctype html><meta charset="utf-8"><pre>' + html.escape(body) + '</pre>', encoding='utf-8')
        reserve_delivery(digest, preview_once=config.get('mode') == 'preview_once')
        state[digest] = 'uncertain'
        try:
            (adapter or MacOSMailAdapter()).send(recipient=config['recipient'], sender=sender, subject=config['subject'],
                                                 html_path=html_path, markdown_path=markdown_path)
        except Exception as exc:
            raise AmbiguousDelivery('Mail.app 寄送結果不明，為避免重複請先檢查寄件匣；問診資料仍保留。') from exc
        state[digest] = 'submitted'
        mark_submitted(digest)
    return 'submitted'
