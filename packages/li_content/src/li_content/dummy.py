import json
from importlib.resources import as_file, files

from li_core import Post, SavedItem, posted_at

_FIXTURES = files("li_content").joinpath("fixtures")


class DummyFetcher:
    """Content for the dummy posts from li_source; images as file:// URLs pointing to local PNGs."""

    def __init__(self):
        self.posts = json.loads(_FIXTURES.joinpath("dummy_posts.json").read_text(encoding="utf-8"))

    def fetch_post(self, item: SavedItem) -> Post | None:
        data = self.posts.get(item.activity_id)
        if not data:
            return None
        images = []
        for rel in data["images"]:
            with as_file(files("li_content").joinpath(rel)) as path:
                images.append(path.resolve().as_uri())
        return Post(activity_id=item.activity_id, url=item.url, author=data["author"], author_url=data["author_url"],
                    text=data["text"], images=images, saved_at=item.saved_at, posted_at=posted_at(item.activity_id))
