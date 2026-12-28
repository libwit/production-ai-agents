"""The pages quote our programs. This makes sure that they quote what is really there."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
PAGES = sorted((ROOT / "programs").glob("*.md"))
QUOTE = re.compile(r"^`code/(\S+\.py)`:\n\n```python\n(.*?)\n```$", re.S | re.M)


@pytest.mark.parametrize("page", PAGES, ids=lambda page: page.stem)
def test_a_page_quotes_the_programs_as_they_are(page):
    quotes = QUOTE.findall(page.read_text())
    assert quotes
    for path, text in quotes:
        assert text == (ROOT / "code" / path).read_text().rstrip(), path


def test_every_program_is_on_a_page():
    quoted = {path for page in PAGES for path, _ in QUOTE.findall(page.read_text())}
    programs = {str(file.relative_to(ROOT / "code")) for file in (ROOT / "code").glob("chapter_*/*.py") if not file.name.startswith("test_")}
    assert quoted == programs


def test_every_fact_has_an_address_and_a_date():
    for page in sorted((ROOT / "facts").glob("*.md")):
        for fact in page.read_text().split("\n## Fact ")[1:]:
            assert "- Official page: https://" in fact and "- Read on: " in fact, (page.name, fact[:40])
