# Hackathon Submission Guard

**零依赖、跨平台、agent 无关的黑客松/竞赛提交包卫生检查器。**

提交前机械检查你的提交包是否干净、可复现、没有把「给你自己用的开发工具」混进「给评委看的东西」。任何能执行 Python 的环境都能用，不需要 Codex、不需要特定 agent、不需要装任何第三方库。

[![CI](https://github.com/WuxieLUK/hackathon-submission-guard/actions/workflows/ci.yml/badge.svg)](https://github.com/WuxieLUK/hackathon-submission-guard/actions)
[![PyPI version](https://img.shields.io/pypi/v/hackathon-submission-guard.svg)](https://pypi.org/project/hackathon-submission-guard/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 为什么需要它

黑客松提交出问题，几乎都是同一件事：

> **把「给你自己用的开发工具」和「给评委看的东西」混在一个目录里。**

典型症状：

- 提交包里躺着 `build_report_pdf.py`、`verify_with_shim.py`、`run_dev.py`
- 代码里硬编码 `C:\Users\...`、`/home/...`、`extracted/...` 工作区路径
- 文档里残留 `【待填】`、`<填写>` 模板占位符
- 同一个 CSV 出现在三个目录、SHA 对不上
- README 里的复现命令根本跑不起来

这个工具在提交前一次性抓出这些问题。

## 核心思想：三区分离

| 目录 | 放什么 | 是否进提交包 |
|---|---|---|
| `lab/` | 开发脚本、实验、中间产物、PDF 生成器、验证 shim、调试日志、草稿 | 永不 |
| `reference/` | 官方模板、答疑纪要、邮件往来、数据说明、参考材料 | 永不 |
| `submission/` | 结果文件、可复现代码、README、方案报告、作品说明单、AI 协作记录、可选证据 JSON | 唯一交付 |

## 安装

### 方式一：pip 安装（推荐）

```bash
pip install hackathon-submission-guard
```

装完得到三个命令：`hackathon-lint`、`hackathon-guard`、`hsg`。

> 注意：Python 3.11+ 零依赖即可用；Python 3.8–3.10 需要额外安装 `tomli`：
> `pip install tomli`（仅解析内置 TOML 预设，其余功能仍零依赖）。

### 方式二：直接跑（零安装）

```bash
git clone https://github.com/WuxieLUK/hackathon-submission-guard.git
cd hackathon-submission-guard
python guard.py <提交目录>
```

要求 Python ≥ 3.8。Python 3.11+ 无需安装任何第三方库；Python 3.8–3.10 先 `pip install tomli`。

## 快速上手

```bash
# 基础检查
hackathon-guard /path/to/submission

# 机器可读输出（agent 之间传递用）
hackathon-guard /path/to/submission --json

# 用 Kaggle 预设
hackathon-guard /path/to/submission --preset kaggle

# 指定结果行数和 SHA 做严格校验
hackathon-guard /path/to/submission --expect-rows 7000 --expect-sha256 84ab2d7e...

# 列出所有预设 / 检查项
hackathon-guard --list-presets
hackathon-guard --list-checks

# 自定义 CSV 数值合法区间（默认 0~100）
hackathon-guard /path/to/submission --csv-min 0 --csv-max 1

# 额外禁用内容（如 API key 片段、内部域名）
hackathon-guard /path/to/submission --forbid internal.example.com --forbid sk-live-

# 安全自动修复（删缓存、去 BOM）
hackathon-guard /path/to/submission --fix
```

退出码：

- `0` = 全绿，可以打包
- `1` = 有 ERROR，必须修
- `2` = 参数错误

## 检查项

| 类别 | 检查 |
|---|---|
| 结构 | 必需文件、黑名单脚手架、同名文件版本混淆、缓存/权重文件、禁用内容 |
| 路径 | 工作区绝对/相对路径残留 |
| 占位符 | `【待填】`、`TODO`、`FIXME`、`<填写>`、模板残留 |
| 结果文件 | CSV 行数、SHA256、末列数值档位合法性（区间可配） |
| 复现性 | README 是否含 python/numpy/入口脚本、GPU-only/超时红线 |
| 体积 | 单文件上限、包总体积上限 |
| 编码 | BOM、CRLF、大小写冲突 |
| 敏感信息 | api_key / token / password / .env |
| 压缩包 | zip 内 CSV/模型 与目录内是否逐字节一致 |

## 输出格式

```bash
hackathon-guard <目录> --format text      # 默认
hackathon-guard <目录> --format json      # 机器可读
hackathon-guard <目录> --format markdown  # 报告
hackathon-guard <目录> --format sarif     # 接入 CI / IDE
```

JSON 示例：

```json
{
  "ok": true,
  "errors": [],
  "warns": [],
  "infos": [],
  "files": 35,
  "total_bytes": 1525586
}
```

## 预设（Presets）

规则与代码分离，内置 TOML 预设，改规则不改代码：

| 预设 | 适用 |
|---|---|
| `general` | 通用黑客松（默认） |
| `kaggle` | Kaggle 竞赛 |
| `csv` | 仅交付一个 CSV 的最小场景 |

自定义预设：

```bash
hackathon-guard <目录> --preset my_event
```

预设文件放在 `src/hackathon_guard/presets/my_event.toml`。字段见
`src/hackathon_guard/presets/general.toml`。

## Python API

任何 agent 都可以用 Python 直接调：

```python
from hackathon_guard import check

report = check("/path/to/submission", expect_rows=7000)
print(report.ok)          # bool
for f in report.errors:   # Finding 列表
    print(f.rule, f.message)
```

## 多 agent 集成

这个工具不是 Codex 专用。它就是一个普通 Python 脚本，任何 agent 都能用：

### Codex

在 `AGENTS.md` 里写：

```markdown
提交前必须运行：
python guard.py <提交目录> --json
```

### Claude Code

在 `CLAUDE.md` 里写：

```markdown
提交前必须运行：python guard.py <提交目录>
```

### Cursor

在 `.cursor/rules` 里写规则。

### Gemini CLI

在 `GEMINI.md` 里写规则。

具体模板见 `src/hackathon_guard/agents/`。

## 项目结构

```
submission-tool/
├── guard.py                 # 零安装入口：python guard.py <目录>
├── pyproject.toml
├── LICENSE
├── README.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── .github/workflows/ci.yml
├── src/hackathon_guard/
│   ├── __init__.py
│   ├── api.py
│   ├── cli.py
│   ├── config.py
│   ├── fixer.py
│   ├── model.py
│   ├── output.py
│   ├── registry.py
│   ├── scan.py
│   ├── checks/
│   │   ├── structure.py
│   │   ├── paths.py
│   │   ├── placeholders.py
│   │   ├── results.py
│   │   ├── repro.py
│   │   ├── encoding.py
│   │   ├── size.py
│   │   └── zip_consistency.py
│   ├── presets/
│   │   ├── general.toml
│   │   ├── kaggle.toml
│   │   └── csv.toml
│   └── agents/
│       ├── codex.md
│       ├── claude.md
│       ├── cursor.md
│       └── gemini.md
└── tests/
    ├── test_api.py
    ├── test_cli.py
    └── test_output.py
```

## 与其他工具的区别

| 工具 | 定位 |
|---|---|
| `kgmon` | Kaggle 专用，依赖重 |
| `skillforge` / `skilllint` | 检查 SKILL.md 语法，不是检查提交包 |
| **本工具** | **通用黑客松提交包卫生**，赛道无关、平台无关、agent 无关、零依赖 |

## 开发

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

## 贡献

见 [CONTRIBUTING.md](CONTRIBUTING.md)。欢迎提交 issue 和 PR。

## License

[MIT](LICENSE)

