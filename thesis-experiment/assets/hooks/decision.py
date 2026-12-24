"""提醒主会话接续项目，复核明确的 Markdown 写入回执。仅保存本轮文档指纹。"""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
BOARD = ROOT / 'docs/讨论进度.md'
REMINDER = '用户同意方案后，即使暂时不做，也要回看刚才的提议和用户修改，把说好的具体步骤、条件和暂定参数写进专题，读一遍再告诉用户记在哪里。修订或取消也按项目技能记录。纯提问不用记成决定。'


def snapshot():
    result = {}
    for file in (ROOT / 'docs').rglob('*.md'):
        if '历史对话' in file.parts or file.is_symlink() or not file.is_file():
            continue
        result[file.relative_to(ROOT).as_posix()] = hashlib.sha256(file.read_bytes()).hexdigest()
    return result


def handle(event):
    name = event.get('hook_event_name')
    if event.get('agent_id'):
        return {}
    if name == 'PreCompact':
        return {'systemMessage': '即将压缩上下文。恢复时请核对讨论进度与尚未写入的决定。'}
    if name == 'SessionStart':
        board = BOARD.read_text(encoding='utf-8-sig') if BOARD.is_file() else ''
        current = board.partition('## 正在做')[2].split('\n## ', 1)[0].strip()
        text = '先读 README.md 和 docs/讨论进度.md。' + REMINDER + '\n' + current[:380]
    elif name in ('UserPromptSubmit', 'Stop'):
        session, turn = event.get('session_id'), event.get('turn_id')
        # 只在同一会话、同一轮内比较。没有基线时不阻断，也不猜测写入情况。
        key = hashlib.sha256(json.dumps([session, turn]).encode()).hexdigest()
        cache = ROOT / '.codex/decision-cache'
        file = cache / (key + '.json')
        if name == 'Stop':
            if not session or not turn or not file.is_file():
                return {}
            before = json.loads(file.read_bytes())
            file.unlink(missing_ok=True)
            if event.get('stop_hook_active'):
                return {}
            targets = re.findall(r'已记录至\s*[\x60【\[]?(docs/[^\s\x60\]】]+?\.md)', event.get('last_assistant_message') or '')
            if targets:
                after = snapshot()
                if any(t not in after or before.get(t) == after[t] for t in targets):
                    return {'decision': 'block', 'reason': '回执路径不存在或本轮内容未变。核对专题和确认范围，已有内容请称“已核对”，无需制造修改。'}
            return {}
        text = REMINDER
        if session and turn:
            cache.mkdir(exist_ok=True)
            file.write_text(json.dumps(snapshot()), encoding='utf8')
    else:
        return {}
    return {'hookSpecificOutput': {'hookEventName': name, 'additionalContext': text}}


if __name__ == '__main__':
    try:
        print(json.dumps(handle(json.load(sys.stdin))))
    except (OSError, ValueError, TypeError) as error:
        print(json.dumps({'systemMessage': f'项目提醒未完成，请手动检查讨论记录。{type(error).__name__}'}))
