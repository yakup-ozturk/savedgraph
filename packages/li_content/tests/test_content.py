from pathlib import Path

from li_content import DummyFetcher, PublicFetcher, enrich, parse
from li_core import SavedItem, parse_range
from li_source import DummySource

FIXTURES = Path(__file__).parent / "fixtures"


def test_parse_json_ld_page():
    data = parse((FIXTURES / "public_post.html").read_text(encoding="utf-8"))
    assert data["author"] == "John Doe"
    assert data["text"].startswith("Agentic RAG")
    assert data["images"] == ["https://media.licdn.com/img1.jpg"]


def test_parse_og_only_page():
    page = '<meta property="og:title" content="Jane Doe on LinkedIn: Hello"><meta property="og:description" content="Text &amp; more">'
    data = parse(page)
    assert data["author"] == "Jane Doe" and data["text"] == "Text & more"


def test_public_fetcher_falls_back_to_embed():
    calls = []

    def fake_fetch(url):
        calls.append(url)
        return "" if "embed" not in url else (FIXTURES / "public_post.html").read_text(encoding="utf-8")

    item = SavedItem(url="https://www.linkedin.com/posts/x-activity-7371234567890123456-a", activity_id="7371234567890123456")
    post = PublicFetcher(fake_fetch).fetch_post(item)
    assert post and post.author == "John Doe" and len(calls) == 2
    assert post.posted_at.startswith("2025-09")  # derived from the ID


def test_login_wall_is_not_accepted_as_post():
    login = ('<meta property="og:title" content="Sign In | LinkedIn">'
             '<meta property="og:description" content="1 billion members | Manage your professional identity.">')
    item = SavedItem(url="https://www.linkedin.com/feed/update/urn:li:activity:7371234567890123456", activity_id="7371234567890123456")
    assert PublicFetcher(lambda url: login).fetch_post(item) is None


def test_enrich_uses_cache(tmp_path):
    items = DummySource().fetch_saved(parse_range("2000-01-01..2100-01-01"))
    first = enrich(items, DummyFetcher(), pause=(0, 0), directory=tmp_path)
    assert len(first) == 5 and first[0].images[0].startswith("file:")

    class Failing:
        def fetch_post(self, item):
            raise AssertionError("must not be called – everything is cached")

    assert len(enrich(items, Failing(), directory=tmp_path)) == 5


def test_enrich_respects_limit(tmp_path):
    items = DummySource().fetch_saved(parse_range("2000-01-01..2100-01-01"))
    assert len(enrich(items, DummyFetcher(), limit=2, pause=(0, 0), directory=tmp_path)) == 2
