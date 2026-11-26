# Contributing

欢迎贡献。请先开 issue 描述想法，再提交 PR。

## 开发环境

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

## 代码规范

- 零第三方运行时依赖（仅标准库）。
- 新增检查项放在 `src/hackathon_guard/checks/` 下，并注册到 `registry.py`。
- 新增预设放在 `src/hackathon_guard/presets/` 下（TOML）。
- 每个检查项配套单元测试。

