# Changelog

All notable changes to AI Search Strategist Agent are listed here. Versions follow semantic versioning.

## v0.5.4

- `page_lint.py` no longer takes a comment line in a Markdown code block for a heading. Before, a shell comment such as `# install` gave a false warning about two H1 headings.
- `answer_sources.py` reads a bold header written as `**Question:** text`. Before, the question kept the stars, so one question was counted as two.

## v0.5.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.2

- The page has a new title: "AI Search Strategist: give AI answers a reason to quote you". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

Fixes to `answer_sources.py`, found by an independent review.

- Fixed: codes for the terminal and invisible characters in a saved answer went to your screen unchanged. They are dropped now, also from
  addresses and file names.
- Fixed: some odd text, such as a very long row of brackets or spaces, kept the script busy for 10 to 20 seconds. It takes under a second.

## v0.5.0

- New: `answer_sources.py` reads saved AI answers, counts the pages they link and names the next five moves. Tests included.
- New: `references/first-hour.md` with ten questions to fill in, how to save the answers and the four names in robots.txt to check.
- New: `references/source-routes.md` says what you may do on each kind of page, with the site's own rule, read on 31 December 2026. Sites that refused
  to be read are named as not confirmed.
- Changed: own pages come last, after the pages the answers already rest on.
- Changed: the research behind this advice is linked and put in proportion.
- Removed: `references/third-party-placement-check.md`. Its content is in `references/source-routes.md`.
- `SKILL.md` is shorter and gives a first result before it asks anything.

## v0.4.1

Fixes to `page_lint.py`.

- Fixed: a file name that does not exist crashed the run and an empty page passed. Both are a FAIL now, and exit 2 when no page could be read.
- Fixed: a filler opening with a curly apostrophe, in bold or in quote marks was not seen.
- Fixed: `--overlap 60` never found a twin. `60`, `60%` and `0.6` now mean the same.
- Fixed: a broken JSON-LD block was skipped without a word when another block was fine.
- Fixed: in a file with a byte order mark the first heading was not seen.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `ai-search-strategist-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
