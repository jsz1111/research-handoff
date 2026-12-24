"""Read-only checks for the default research layout. Python 3.9+; no network."""
import argparse
import csv
import hashlib
import re
from pathlib import Path
from urllib.parse import unquote


def audit(root):
    errors = []
    seen = {}
    scanned = set()

    def safe(file):
        return root in file.resolve().parents and file.is_file() and not file.is_symlink()

    def read(file):
        return file.read_text(encoding="utf-8-sig") if safe(file) else ""

    def warn(message):
        print("待核", message)

    for name in ("README.md", "AGENTS.md", "docs/讨论进度.md", "docs/实验手册.md",
                 "agents/roles/README.md", "runs/README.md", "runs/记录模板.md",
                 "results/README.md", "scripts/README.md"):
        file = root / name
        if not safe(file) or not file.stat().st_size:
            warn(name + " 未找到有效入口，检查等效文件与适用阶段")
    for folder in ("docs/研究方案", "docs/设计方案", "docs/实验设计", "docs/开发设计",
                   "agents/roles", ".agents/skills"):
        pattern = "*/SKILL.md" if folder == ".agents/skills" else "*.md"
        count = sum(1 for f in (root / folder).glob(pattern)
                    if f.name != "README.md" and safe(f) and f.stat().st_size)
        print("发现" if count else "待核", folder, count)
    board = read(root / "docs/讨论进度.md")
    for item in ("正在做", "已完成", "接下来做", "阻碍"):
        if board and item not in board:
            warn("看板核对 " + item)
    configs = [f for f in (root / ".codex/config.toml", root / ".codex/hooks.json")
               if safe(f) and "hooks" in read(f)]
    warn("Hooks " + ("存在配置线索，另查加载、信任和触发" if configs else "未见项目配置线索"))
    for pattern in ("*.md", "docs/*.md", "docs/*/*.md", "agents/roles/README.md",
                    "*/README.md", "runs/记录模板.md", ".agents/skills/*/SKILL.md"):
        for file in sorted(root.glob(pattern)):
            if file in scanned or not safe(file) or "历史对话" in file.parts:
                continue
            scanned.add(file)
            path = file.relative_to(root)
            if file.stat().st_size > 256000:
                warn(f"跳过大文档 {path}")
                continue
            text = read(file)
            if not text.strip():
                warn(f"空文档 {path}")
                continue
            digest = hashlib.sha256(text.encode()).digest()
            if digest in seen:
                warn(f"内容重复 {path} / {seen[digest]}")
            seen[digest] = path
            if len(text) > 12000:
                warn(f"检查长文分层 {path}")
            text = re.sub(r"(?ms)^(?:\x60{3}|~~~).*?^(?:\x60{3}|~~~).*?$", "", text)
            for url in re.findall(r"\]\(([^)\n]+)\)", text):
                loc = unquote(url.strip("<>").split("#")[0])
                if not loc or re.match(r"^(?:[a-zA-Z]+:|[/\\])", loc):
                    continue
                target = (file.parent / loc).resolve()
                if target != root and root not in target.parents:
                    warn(f"外部依赖 {path}")
                elif not target.exists():
                    errors.append(f"断链 {path} → {loc}")
    ledger = read(root / "runs/README.md")
    ids = set()
    for match in re.finditer(r"\]\((?:\./)?([^/()]+)/记录\.md\)", ledger):
        key = match[1]
        if key in ids:
            errors.append(f"运行编号重复 {key}")
        ids.add(key)
    for f in (root / "runs").glob("*/记录.md"):
        if safe(f) and f.parent.name not in ids:
            warn(f"台账未关联 {f.parent.name}")
    for name, columns in (("summary", "run_id group data_version split protocol seed metric value unit artifact"),
                          ("sources", "figure_or_table_id output_path run_id metric aggregation script command")):
        file = root / "results" / (name + ".csv")
        if not safe(file):
            warn(f"缺少或另有等效结果表 {file.name}")
            continue
        with file.open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.DictReader(stream)
            missing = set(columns.split()) - set(rows.fieldnames or [])
            if missing:
                warn(f"{file.name} 默认格式缺列 {sorted(missing)}")
            n = 0
            for n, row in enumerate(rows, 1):
                if "run_id" not in row:
                    continue
                key = (row["run_id"] or "").strip()
                if not key or key not in ids:
                    errors.append(f"{file.name} 第{n+1}行未关联运行 {key}")
                if any(not (row.get(k) or "").strip() for k in columns.split() if k not in missing):
                    warn(f"{file.name} 第{n+1}行有空字段")
            print(file.name, f"{n} 条" if n else "仅表头或空表，无实测记录")
    for error in errors:
        print("错误", error)
    print(f"已定位 {len(scanned)} 份入口及专题，结构错误 {len(errors)} 项。语义、审批与实际运行另核。")
    return int(bool(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    if not args.project.is_dir():
        parser.error("Expected an existing project directory")
    raise SystemExit(audit(args.project.resolve()))
