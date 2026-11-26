import os
import tempfile

from hackathon_guard.cli import main


def _write(root, name, content):
    path = os.path.join(root, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def test_cli_json_output(capsys):
    with tempfile.TemporaryDirectory() as d:
        _write(d, "final_submission.csv", "a,b,c\n1,2,3\n")
        _write(d, "README.md", "python\n")
        _write(d, "requirements.txt", "numpy\n")
        rc = main([d, "--json"])
        out = capsys.readouterr().out
        assert rc == 0
        assert '"ok": true' in out


def test_cli_list_presets(capsys):
    rc = main(["--list-presets"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "general" in out


def test_cli_list_checks(capsys):
    rc = main(["--list-checks"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "structure" in out

