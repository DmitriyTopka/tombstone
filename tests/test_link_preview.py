from __future__ import annotations

import re
from pathlib import Path

from tombstone.tombstones import render_graveyard

from .test_graveyard import _record

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://example.test/x/"


def _page(site=None):
    return render_graveyard([_record()], site=site)


def _head(page):
    return page.split("</head>")[0]


def _tag(head, attr, key):
    found = re.findall(rf'<meta {attr}="{re.escape(key)}" content="([^"]*)">', head)
    assert len(found) == 1, key
    return found[0]


def test_all_tags_with_site():
    head = _head(_page(SITE))
    title = re.search(r"<title>(.*?)</title>", head).group(1)
    assert _tag(head, "property", "og:type") == "website"
    assert _tag(head, "property", "og:title") == title
    assert _tag(head, "property", "og:url") == SITE
    assert _tag(head, "property", "og:image") == "https://example.test/x/img/graveyard.png"
    assert _tag(head, "property", "og:image:width") == "1280"
    assert _tag(head, "property", "og:image:height") == "800"
    assert _tag(head, "property", "og:image:alt")
    assert _tag(head, "name", "twitter:card") == "summary_large_image"
    desc = _tag(head, "name", "description")
    assert _tag(head, "property", "og:description") == desc


def test_without_site_only_description():
    head = _head(_page())
    assert _tag(head, "name", "description")
    assert "og:" not in "".join(re.findall(r"<meta[^>]*>", head))
    assert "twitter:" not in head


def test_description_rules():
    desc = _tag(_head(_page()), "name", "description")
    assert len(desc) < 200
    assert "\u2014" not in desc and "\u2013" not in desc


def test_values_escaped():
    head = _head(_page('https://e.test/"><script>x</script>/'))
    assert "<script>x" not in head
    assert "&quot;&gt;&lt;script&gt;" in head


def test_static_page_limits():
    page = _page(SITE)
    for api in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "new Image"):
        assert api not in page
    assert len(page.encode()) < 1_500_000
    assert "<noscript" in page


def test_steering_files():
    d = ROOT / ".kiro" / "steering"
    want = {"project.md": "always", "graveyard-page.md": "fileMatch",
            "testing.md": "fileMatch"}
    for name, mode in want.items():
        text = (d / name).read_text(encoding="utf-8")
        assert text.startswith("---\n")
        front = text.split("---\n")[1]
        assert f"inclusion: {mode}" in front
        if mode == "fileMatch":
            assert "fileMatchPattern:" in front
    assert "tombstones.py" in (d / "graveyard-page.md").read_text()
    assert "docs/**" in (d / "graveyard-page.md").read_text()
    assert "tests/**" in (d / "testing.md").read_text()
