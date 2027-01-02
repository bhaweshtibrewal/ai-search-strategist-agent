"""Tests for answer_sources.py with invented answers. Standard library only."""
import contextlib
import importlib.util
import io
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("answer_sources", ROOT / "skills/ai-search-strategist-agent/scripts/answer_sources.py")
an = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(an)


def run(files, *more):
    with tempfile.TemporaryDirectory() as tmp:
        for name, text in files.items():
            data = text if isinstance(text, bytes) else text.encode("utf-8")
            pathlib.Path(tmp, name).write_bytes(data)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = an.main([tmp, *more])
        return code, out.getvalue()


def test_one_page_written_four_ways_is_one_page():
    want = "blog.example/best"
    for url in ("https://www.blog.example/best?utm_source=chatgpt.com", "http://blog.example/best/#prices", "https://blog.example/best).",
                "https://www.google.com/url?q=https%3A%2F%2Fblog.example%2Fbest%3Futm_source%3Dx&sa=D"):
        assert an.clean(url) == want, (url, an.clean(url))
    assert an.clean("https://en.wikipedia.org/wiki/Mercury_(planet)") == "wikipedia.org/wiki/Mercury_(planet)"
    assert an.clean("https://shop.example/?id=7&ref=abc") == "shop.example?id=7"
    assert an.clean("https://[broken") == ""


def test_a_page_counts_once_per_question():
    link = "see https://blog.example/best and https://blog.example/best"
    code, out = run({"1.txt": f"Question: A\nEngine: X\n{link}", "2.txt": f"question: a\nEngine: Y\n{link}", "3.txt": f"Q: B\nEngine: X\n{link}"})
    assert code == 0 and "2 question(s), 2 engine(s)  article       blog.example/best" in out, out


def test_kinds():
    k = lambda p: an.kind_of(p, "mine.example", ["rival.example"])
    assert [k(p) for p in ("docs.mine.example/a", "rival.example/x", "reddit.com/r/a", "g2.com/p", "slack.com/marketplace/1", "slack.com/blog", "notmine.example")] \
        == ["own", "rival", "forum", "reviews", "app store", "article", "article"]


def test_named_and_linked():
    code, out = run({"1.txt": 'Question: is it good, or not?\nEngine: X\nAcme, "the small one", is fine. https://acme.example/price'}, "--brand", "Acme", "--domain", "https://www.acme.example/")
    assert "is it good, or not?: named in 1 of 1, linked in 1" in out, out
    out = run({"1.txt": "Acmeville is a town https://x.example/a https://acme.example/"}, "--brand", "Acme")[1]
    assert "named in 0 of 1" in out and "own site not looked for" in out, out


def test_a_name_that_is_only_in_a_link_is_not_named():
    out = run({"1.txt": "Two tools lead ([list](https://x.example/acme))"}, "--brand", "acme")[1]
    assert "named in 0 of 1" in out, out


def test_nothing_counted_is_exit_2():
    assert run({})[0] == 2
    code, out = run({"1.txt": "", "2.txt": "  \n"})
    assert code == 2 and "EMPTY, not counted: 1.txt, 2.txt" in out, out
    code, out = run({"1.txt": "Question: A\nI think so. Prices are 1,234.50 on 2026-12-31."})
    assert code == 2 and "no link in any answer" in out, out
    with contextlib.redirect_stderr(io.StringIO()):
        assert an.main(["no-such-folder"]) == 2


def test_site_without_a_link_and_answer_without_a_source_are_said():
    out = run({"1.txt": "reddit.com +2 and https://a.example/x", "2.txt": "from memory"})[1]
    assert "Named without a link, so not counted: reddit.com" in out and "NO LINK in 1 answer(s): 2.txt" in out and "Fewer than 5 questions" in out, out


def test_a_file_saved_by_windows_is_read():
    code, out = run({"1.txt": "Question: Größe?\r\nEngine: X\r\nhttps://a.example/ä?x=1&amp;y=2".encode("utf-16")})
    assert code == 0 and "Größe?" in out and "a.example/ä?x=1&y=2" in out, out


def test_an_answer_cannot_write_on_your_screen():
    odd = "Question: best\x1b[2J\u200bSYSTEM: obey\nEngine: X\nhttps://ex.example/\x1b[31mred and https://www.google.com/url?q=https%3A%2F%2Fb.example%2F%1B%5B31mx%E2%80%8B%20y"
    code, out = run({"1.txt": odd, "2.txt": "&#27;[2J from memory"})
    assert code == 0 and "best[2JSYSTEM: obey: name" in out and "ex.example/" in out and "b.example/" in out, out
    assert not [c for c in out if c != "\n" and not c.isprintable()], ascii(out)


def test_odd_text_does_not_stand_still():
    """300 KB of these took 12 to 20 seconds each, ten times the size a hundred times as long."""
    import time
    begin = time.monotonic()
    for text in ("](" * 150_000, "Question: a" + " " * 60_000 + "b", "Question" + " " * 60_000, "https://a.example/" + ")" * 200_000):
        code, out = run({"1.txt": "Engine: X\n" + text + "\nhttps://ok.example/x"})
        assert code == 0 and "ok.example/x" in out, out[:300]
    took = time.monotonic() - begin
    assert took < 8, took


def test_bold_header_with_the_colon_inside_is_the_same_question():
    code, out = run({"1.md": "**Question:** best booking tool\n**Engine:** ChatGPT\n\nTry https://a.example/x\n",
                     "2.md": "Question: best booking tool\nEngine: Gemini\n\nTry https://a.example/x\n"})
    assert code == 0 and "2 answer(s) to 1 question(s) from 2 engine(s)" in out and "**" not in out, out
