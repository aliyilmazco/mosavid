"""The translations have to offer the same commands, options and images as the README."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
ENGLISH = (ROOT / "README.md").read_text(encoding="utf-8")
PAGES = {
    path.name.removeprefix("README.").removesuffix(".md"): path
    for path in sorted((ROOT / "docs/i18n").glob("README.*.md"))
}


def code_blocks(text):
    """All code without its comments, and only the paths of the project layout."""
    blocks = re.findall(r"^```(\w+)\n(.*?)^```", text, re.MULTILINE | re.DOTALL)
    return [
        [
            line.split()[0] if kind == "text" else line
            for line in code.splitlines()
            if line[:1] != "#"
        ]
        for kind, code in blocks
    ]


def structure(text):
    """What stays the same in every language."""
    text = re.sub(r"^```.*?^```", "", text, flags=re.MULTILINE | re.DOTALL)
    return {
        "headings": re.findall(r"^#+", text, re.MULTILINE),
        "table cells": [line.count("|") for line in text.splitlines() if line[:1] == "|"],
        "list items": len(re.findall(r"^(?:-|\d\.) ", text, re.MULTILINE)),
        "details": text.count("<details>"),
        "images": re.findall(r"gifs/([\w.]+)", text),
        "code": set(re.findall(r"`[^`\n]+`", text)) - {"`0.1`", "`1000`"},
        "sizes": sorted(re.findall(r"\d+x\d+", text)),
    }


def test_readme_links_every_translation():
    linked = re.findall(r"blob/main/docs/i18n/README\.([\w-]+)\.md", ENGLISH)
    assert sorted(linked) == sorted(PAGES)
    assert len(PAGES) == 9


@pytest.mark.parametrize("language", PAGES)
def test_translation_matches_the_readme(language):
    page = PAGES[language].read_text(encoding="utf-8")
    assert code_blocks(page) == code_blocks(ENGLISH)
    expected = structure(ENGLISH)
    for part, value in structure(page).items():
        assert value == expected[part], part


@pytest.mark.parametrize("language", PAGES)
def test_translation_links(language):
    page = PAGES[language].read_text(encoding="utf-8")
    anchors = {
        re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
        for title in re.findall(r"^#+ (.+)$", page, re.MULTILINE)
    }
    targets = re.findall(r"\]\(([^)\s]+)\)|(?:href|src)=\"([^\"]+)\"", page)
    for target in (first or second for first, second in targets):
        if target.startswith("#"):
            assert target[1:] in anchors
        elif not target.startswith("https://"):
            assert (PAGES[language].parent / target).exists(), target
    others = set(re.findall(r"href=\"README\.([\w-]+)\.md\"", page))
    assert others == set(PAGES) - {language}
