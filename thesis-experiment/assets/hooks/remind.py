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
        "UserPromptSubmit": "用户同意方案后，即使暂时不做，也要回看刚才的提议和用户修改，把说好的具体步骤、条件和暂定参数写进专题，读一遍再告诉用户记在哪里。纯提问不用记成决定。",
    }.get(name)
    if not text:
        return {}
    return {"hookSpecificOutput": {"hookEventName": name, "additionalContext": text}}


if __name__ == "__main__":
    print(json.dumps(handle(json.load(sys.stdin))))
