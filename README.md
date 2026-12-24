# Research Handoff

**让下一次科研对话接得上上一次决定。** 一个中文 Codex Skill，用于科研建项、项目接手、决策记录与实验追溯。

A Codex skill for research continuity. Audit a repository, preserve the scope of decisions and trace reported results back to individual runs. Chinese instructions, Python standard library, MIT licensed.

假设研究者说“采样方法可以，比例先试试”。项目记录应保留采样步骤、选择依据和验证任务，并把比例标为暂定。下一次会话可以从项目文件恢复这项决定。

## 快速开始

克隆本仓库后，把整个 [thesis-experiment](thesis-experiment/) 目录放入目标项目的 `.agents/skills/`，或放入自己的 Codex 技能目录。如果已有同名技能，先比较本地定制。重新打开会话后，尝试以下请求。

> 使用 $thesis-experiment 接手这个研究项目。先只读检查，告诉我哪些决定有依据、哪些材料缺失、下一步如何验收。

> 使用 $thesis-experiment 初始化这个科研项目。建立最少的文档入口和项目记录技能，保留已有文件。

[技能入口](thesis-experiment/SKILL.md)根据任务选择[首次建项与接手](thesis-experiment/references/项目建项与接手.md)、[体检清单](thesis-experiment/references/科研项目体检.md)或[实验与协作](thesis-experiment/references/实验与协作.md)。日常讨论只读必要的材料。

[科研目录与文档分工](thesis-experiment/references/科研目录与文档.md)提供可定制的项目目录示例、各文件职责和决定记录要求。

## 独立运行工具

从本仓库根目录执行，需要 Python 3.9 及以上，无第三方依赖。把路径换成实际研究项目。

```sh
python -X utf8 thesis-experiment/scripts/check_project.py "/path/to/project"
```

只读检查常见 Markdown 入口、相对链接、重复内容、运行记录和结果表。退出码 1 表示发现需排查的结构错误。默认布局使用中文文件名，其他布局请核对等效入口。脚本不判定科研结论、用户同意范围或 Hooks 是否生效。

### 为项目生成独立记录技能

例如项目首页 README.md 已有唯一的二级标题“当前任务”，且首页也提供方案导航，可以运行以下命令。

```sh
python -X utf8 thesis-experiment/scripts/init_project_skill.py "/path/to/project" README.md 当前任务 README.md
```

脚本验证两个相对路径及看板标题，生成 `.agents/skills/research-decision-record/`，拒绝覆盖已有目标。按需调整生成的技能和示例。建议在项目 AGENTS.md 写明形成决定后更新专题、回读并报告路径。已有项目不会随全局模板更新而自动改变。

## 记录与安全

- [记录模板](thesis-experiment/assets/记录模板.md)覆盖项目看板、决定、实验计划、运行台账与结果表。按需摘取，保留自己的目录结构。
- [项目 Hooks 脚本与配置](thesis-experiment/references/Hooks与版本维护.md)提供会话提醒和回执检查。根据项目路径和宿主版本定制，安装 Skill 后需单独配置并核实是否加载。
- 脚本在本地执行。将研究材料交给模型前请检查授权、个人信息和保密要求。不要把令牌、原始私有数据或会话导出放入公开仓库。

运行 `python -X utf8 -m unittest discover -s tests -v` 可在临时目录验证工具。许可见 [MIT](LICENSE)。
