"""Create an independent project decision skill from verified local Markdown entries."""
import argparse
from pathlib import Path
import re
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("project", "board", "heading", "overview"):
        parser.add_argument(arg)
    args = parser.parse_args()
    root = Path(args.project).resolve(strict=True)
    if not root.is_dir():
        parser.error("Project root must be a directory")

    def entry(value):
        path = Path(value)
        if path.anchor or ".." in path.parts or "`" in value or "\n" in value:
            parser.error("Use a relative path inside the project")
        file = root / path
        if not file.is_file() or file.suffix.lower() != ".md" or root not in file.resolve().parents:
            parser.error(f"Missing or invalid Markdown entry: {value}")
        return path.as_posix()

    board, overview = entry(args.board), entry(args.overview)
    heading = args.heading.strip()
    titles = re.findall(r"^#{1,6}[ \t]+(.+?)\s*$", (root / board).read_text("utf-8-sig"), re.M)
    if not heading or titles.count(heading) != 1:
        parser.error("Expected one matching heading in the board")
    source = Path(__file__).resolve().parents[1] / "assets" / "research-decision-record"
    body = (source / "SKILL.md.template").read_text("utf-8-sig")
    for key, value in (("看板路径", board), ("当前任务标题", heading), ("方案入口", overview)):
        body = body.replace("{{" + key + "}}", value)
    if "{{" in body or "}}" in body:
        parser.error("Unresolved template fields")
    target = root / ".agents" / "skills" / source.name
    if root not in target.resolve().parents or target.exists() or target.is_symlink():
        parser.error("Refusing to overwrite or write outside the project")
    for file in ("agents/openai.yaml", "references/记录规范.md"):
        if not (source / file).is_file():
            parser.error(f"Template file missing: {file}")
    target.mkdir(parents=True, exist_ok=False)
    for directory in ("agents", "references"):
        shutil.copytree(source / directory, target / directory)
    (target / "SKILL.md").write_text(body, encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
