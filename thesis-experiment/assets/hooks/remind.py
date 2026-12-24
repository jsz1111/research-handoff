"""Optional Codex reminder. Reads one event, prints guidance, never persists input."""
import json
import sys


def handle(event):
    if event.get("agent_id"):
        return {}
    name = event.get("hook_event_name")
    if name == "PreCompact":
        return {"systemMessage": "恢复时核对项目看板、未记录的决定及下一步。"}
    text = {
        "SessionStart": "先读项目首页和看板，确认当前任务。按需读专题和交接。",
        "UserPromptSubmit": "若本轮确认或修订研究决定，按项目规则记录具体做法、边界并回读。纯提问无需登记。",
    }.get(name)
    if not text:
        return {}
    return {"hookSpecificOutput": {"hookEventName": name, "additionalContext": text}}


if __name__ == "__main__":
    print(json.dumps(handle(json.load(sys.stdin))))
