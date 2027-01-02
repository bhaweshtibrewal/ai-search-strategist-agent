import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "ai-search-strategist-agent" / "scripts"))
import page_lint as pl  # noqa: E402

GOOD = """# What is Example?

By: Sam Example. Updated 2026-01-10.

## What does Example do?

Example turns a folder of Markdown into a fast docs site in about 2 minutes. It serves 3 formats and costs nothing
for one project. Teams of 2 to 20 people use it.

## What does Example not do?

It does not host video and it is not for public forums. See [pricing](/pricing) and [the study](https://example.org/s).
"""


def test_good_page_is_clean():
    assert pl.lint_page(GOOD, ["/pricing"], product=True) == []


def test_filler_opening_fails():
    bad = GOOD.replace("Example turns a folder", "When it comes to docs, Example turns a folder")
    assert any(lvl == "FAIL" and "filler" in m for lvl, m in pl.lint_page(bad, [], False))


def test_question_without_answer_fails():
    bad = "# Title\n\n## How does it work?\n\n## Next heading\n\ntext\n"
    assert any("no answer paragraph" in m for _, m in pl.lint_page(bad, [], False))


def test_html_input_is_understood():
    html = "<h1>What is Example?</h1><h2>Who is it for?</h2><p>" + "Small teams of 5 people who write docs. " * 4 + "</p>"
    msgs = [m for _, m in pl.lint_page(html, [], False)]
    assert not any("no answer paragraph" in m for m in msgs)


def test_missing_funnel_and_scope_warn():
    msgs = [m for _, m in pl.lint_page(GOOD.replace("/pricing", "/blog").replace("does not", "will"), ["/pricing"], True)]
    assert any("product or pricing" in m for m in msgs)


def test_near_twins_detected():
    a = pl.shingles(GOOD)
    b = pl.shingles(GOOD.replace("Example", "Sample"))
    assert pl.overlap(a, a) == 1.0 and pl.overlap(a, pl.shingles("# x\n\ncompletely different words here today")) == 0.0
    assert 0 <= pl.overlap(a, b) < 1


def test_main_exit_codes():
    with tempfile.TemporaryDirectory() as tmp:
        g = pathlib.Path(tmp) / "g.md"
        g.write_text(GOOD, encoding="utf-8")
        assert pl.main([str(g)]) == 0
        bad = pathlib.Path(tmp) / "b.md"
        bad.write_text("# T\n\n## Why?\n\nIn today's world, things happen a lot more than ever before for people.\n", encoding="utf-8")
        assert pl.main([str(bad)]) == 1


def test_schema_type_check():
    ld = '<script type="application/ld+json">{"@context": "https://schema.org", "@graph": [{"@type": "Article"}]}</script>'
    assert pl.check_schema(GOOD + ld, "guide") == []
    assert any("does not fit" in m for _, m in pl.check_schema(GOOD + ld, "pricing"))
    assert any("no JSON-LD" in m for _, m in pl.check_schema(GOOD, "guide"))


def test_json_output(capsys=None):
    import contextlib
    import io
    import json
    with tempfile.TemporaryDirectory() as tmp:
        g = pathlib.Path(tmp) / "g.md"
        g.write_text(GOOD, encoding="utf-8")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = pl.main([str(g), "--json", "--page-type", "guide"])
        data = json.loads(buf.getvalue())
        assert code == 0 and data["fails"] == 0
        assert data["pages"][0]["findings"][0]["level"] == "WARN"


def _in_empty_dir(body):
    import os
    import tempfile
    old = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            assert not os.path.exists(".crew")
            body(tmp)
        finally:
            os.chdir(old)


def test_scripts_run_with_no_crew_folder():
    import os
    import subprocess
    import sys as _sys
    scripts = sorted((pathlib.Path(__file__).resolve().parents[1] / "skills").glob("*/scripts/*.py"))
    assert scripts
    def body(tmp):
        for s in scripts:
            r = subprocess.run([_sys.executable, "-I", str(s), "--help"], capture_output=True, text=True, cwd=tmp,
                               timeout=60)
            assert r.returncode == 0, (s.name, r.stderr)
        assert not os.path.exists(".crew")
    _in_empty_dir(body)


def test_comment_in_a_code_block_is_not_a_heading():
    code = GOOD.replace("## What does Example not do?", "```bash\n# install it\n## what does this line do?\nexample build\n```\n\n## What does Example not do?")
    found = pl.lint_page(code, ["/pricing"], product=True)
    assert not any("H1" in m or "what does this line do" in m for _, m in found), found
