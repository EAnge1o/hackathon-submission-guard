import json

from hackathon_guard import check
from hackathon_guard.output import render


def test_render_formats():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        open(d + "/final_submission.csv", "w").write("a,b,c\n1,2,3\n")
        open(d + "/README.md", "w").write("python\n")
        open(d + "/requirements.txt", "w").write("numpy\n")
        rep = check(d)
        for fmt in ("text", "json", "markdown", "sarif"):
            assert render(rep, fmt)
        data = json.loads(render(rep, "json"))
        assert data["ok"] is True

