"""Rebuild the checked-in homepage with Python 3 and the lowdown Markdown renderer."""

from argparse import ArgumentParser
from pathlib import Path
from subprocess import run
from textwrap import indent

site = Path(__file__).resolve().parent
parser = ArgumentParser(description=__doc__)
parser.add_argument("--faq", type=Path, default=site.parent / "toyfix" / "FAQ.md")
source = parser.parse_args().faq
title, _, questions = source.read_text(encoding="utf-8").partition("\n")
if not title.startswith("# ") or not questions.strip():
    raise SystemExit(f"Expected a Markdown title followed by FAQ content in {source}")

# The homepage already has a section heading. Nest the source questions beneath it.
fragment = run(
    ["lowdown", "-t", "html", "-M", "shiftheadinglevelby=1"],
    input=questions, capture_output=True, text=True, check=True,
).stdout.strip()

homepage = site / "index.html"
page = homepage.read_text(encoding="utf-8")
start = "        <!-- BEGIN generated ToyFix FAQ -->\n"
end = "        <!-- END generated ToyFix FAQ -->"
if page.count(start) != 1 or page.count(end) != 1 or page.index(start) >= page.index(end):
    raise SystemExit("Expected one FAQ insertion point in index.html")
before, content = page.split(start)
_, after = content.split(end)
updated = before + start + indent(fragment, "        ") + "\n" + end + after
if updated != page:
    homepage.write_text(updated, encoding="utf-8")
