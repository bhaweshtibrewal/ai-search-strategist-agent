"""Hard inputs that once crashed the lint or passed."""
import contextlib
import io
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "ai-search-strategist-agent" / "scripts"))
import page_lint as pl  # noqa: E402

BODY = " turns a folder of plain files into a fast site in about two minutes for small teams and it costs nothing."
PAGE = "# Title\n\n## What is it?\n\n{} \n"


def run(files, *args):
    with tempfile.TemporaryDirectory() as d:
        for name, body in files.items():
            pathlib.Path(d, name).write_bytes(body if isinstance(body, bytes) else body.encode("utf-8"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                code = pl.main([a.replace("@", d + "/") for a in args])
            except SystemExit as e:
                code = e.code
        return code, out.getvalue()


def test_page_that_is_missing_or_empty():
    for files in ({}, {"a.md": ""}, {"a.md": "\n---\n"}, {"a.md": "<p> </p><script>x</script>"}):
        code, text = run(files, "@a.md")
        assert code == 2 and "nothing was checked" in text, (files, text)
    code, text = run({"b.md": PAGE.format("It" + BODY)}, "@a.md", "@b.md", "--json")
    data = json.loads(text)
    assert code == 1 and data["fails"] == 1 and data["pages"][0]["findings"][0]["level"] == "FAIL", text


def test_filler_in_other_spellings():
    for start in ("In today’s world this", "**In today's world** this", "“When it comes to docs, this"):
        code, text = run({"a.md": PAGE.format(start + BODY)}, "@a.md")
        assert code == 1 and "filler" in text, (start, text)
    html = f"<h1>T</h1><h2>What is it?</h2><p>In today&rsquo;s world this{BODY}</p>"
    assert "filler" in run({"a.html": html}, "@a.html")[1]


def test_overlap_as_a_percentage():
    files = {"a.md": PAGE.format("It" + BODY), "b.md": PAGE.format("It" + BODY)}
    for value in ("60", "60%", "0.6"):
        assert "TWIN" in run(files, "@a.md", "@b.md", "--overlap", value)[1], value
    assert run(files, "@a.md", "@b.md", "--overlap", "600")[0] == 2


def test_broken_json_ld_beside_a_good_block():
    good = '<script type="application/ld+json">{"@type": "Article"}</script>'
    assert any("do not parse" in m for _, m in pl.check_schema(good + good.replace("{", "{,"), "guide"))


def test_file_with_a_mark_keeps_its_first_heading():
    for enc in ("utf-8-sig", "utf-16"):
        assert "H1 headings" not in run({"a.md": PAGE.format("It" + BODY).encode(enc)}, "@a.md")[1], enc
