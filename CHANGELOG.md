# Changelog

## 0.1.0 (2026-11-26)

- 首个可发布版本。
- 零依赖提交包卫生检查。
- 模块化检查器、TOML 预设、SARIF/Markdown/JSON 输出。
- `--fix` 安全自动修复（删除缓存/脚手架、去除 BOM）。
- Codex / Claude / Cursor / Gemini 多 agent 集成规范。
- 新增 `guard.py` 零安装入口：克隆后直接 `python guard.py <目录>`，无需 pip 安装。
- 修正 Python 3.8–3.10 的 TOML 依赖声明（`[project.optional-dependencies]` 增加
  `dev` 与 `py38` 分组），补齐 `tomli` 回退错误提示。
- 新增 CLI `--csv-min/--csv-max/--forbid`：自定义结果数值合法区间与禁用内容。
- Windows 控制台强制 UTF-8 输出，修复中文帮助/消息乱码。

