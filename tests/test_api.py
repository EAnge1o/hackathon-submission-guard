import os
import tempfile

from hackathon_guard import check


def _write(root, name, content, mode="w"):
    path = os.path.join(root, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode, encoding="utf-8") as f:
        f.write(content)
    return path


def test_clean_package_passes():
    with tempfile.TemporaryDirectory() as d:
        rows = ["sku_id,date,discount"]
        for i in range(10):
            rows.append("SKU%03d,2026-11-24,0.5" % i)
        _write(d, "final_submission.csv", "\n".join(rows) + "\n")
        _write(d, "README.md", "# README\n\npython run_formal.py\nnumpy\n")
        _write(d, "requirements.txt", "numpy==2.3.5\n")
        rep = check(d)
        assert rep.ok


def test_missing_required():
    with tempfile.TemporaryDirectory() as d:
        _write(d, "README.md", "hi\n")
        rep = check(d)
        assert not rep.ok
        assert any(f.rule == "required-file" for f in rep.errors)


def test_dev_tool_blacklist():
    with tempfile.TemporaryDirectory() as d:
        _write(d, "final_submission.csv", "a,b,c\n1,2,3\n")
        _write(d, "README.md", "python\n")
        _write(d, "requirements.txt", "numpy\n")
        _write(d, "build_report_pdf.py", "print(1)\n")
        rep = check(d)
        assert not rep.ok
        assert any(f.rule == "dev-tool" for f in rep.errors)


def test_workspace_path_in_py():
    with tempfile.TemporaryDirectory() as d:
        _write(d, "final_submission.csv", "a,b,c\n1,2,3\n")
        _write(d, "README.md", "python\n")
        _write(d, "requirements.txt", "numpy\n")
        _write(d, "src/x.py", "ROOT = '/home/user/extracted/data'\n")
        rep = check(d)
        assert any(f.rule == "workspace-path" for f in rep.errors)


def test_placeholder():
    with tempfile.TemporaryDirectory() as d:
        _write(d, "final_submission.csv", "a,b,c\n1,2,3\n")
        _write(d, "README.md", "python\n【待填】\n")
        _write(d, "requirements.txt", "numpy\n")
        rep = check(d)
        assert any(f.rule == "placeholder" for f in rep.errors)


def test_csv_rows_and_sha():
    with tempfile.TemporaryDirectory() as d:
        _write(d, "final_submission.csv", "sku,date,discount\nA,1,0.5\nB,2,0.6\n")
        _write(d, "README.md", "python\n")
        _write(d, "requirements.txt", "numpy\n")
        rep = check(d, expect_rows=2)
        assert rep.ok
        rep2 = check(d, expect_rows=7000)
        assert any(f.rule == "csv-rows" for f in rep2.errors)


def test_csv_range_override():
    with tempfile.TemporaryDirectory() as d:
        _write(d, "final_submission.csv", "a,b,prob\nA,1,0.5\nB,2,1.7\n")
        _write(d, "README.md", "python\n")
        _write(d, "requirements.txt", "numpy\n")
        # 默认 0~100：1.7 合法
        assert check(d).ok
        # 限制 0~1：1.7 越界
        rep = check(d, csv_value_min=0.0, csv_value_max=1.0)
        assert any(f.rule == "csv-range" for f in rep.errors)


def test_forbidden_string():
    with tempfile.TemporaryDirectory() as d:
        _write(d, "final_submission.csv", "a,b,c\n1,2,3\n")
        _write(d, "README.md", "python\n")
        _write(d, "requirements.txt", "numpy\n")
        _write(d, "notes.md", "contact us at internal.example.com\n")
        rep = check(d, forbidden_strings=["internal.example.com"])
        assert any(f.rule == "forbidden-string" for f in rep.errors)

