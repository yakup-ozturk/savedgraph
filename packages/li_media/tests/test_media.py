from li_content import DummyFetcher
from li_core import Post, parse_range
from li_media import download_images
from li_source import DummySource


def _dummy_post() -> Post:
    item = DummySource().fetch_saved(parse_range("2000-01-01..2100-01-01"))[0]
    return DummyFetcher().fetch_post(item)


def test_download_and_skip_existing(tmp_path):
    post = _dummy_post()
    paths = download_images(post, tmp_path)
    assert paths == [f"Assets/linkedin/{post.activity_id}_1.png"]
    assert (tmp_path / f"{post.activity_id}_1.png").read_bytes().startswith(b"\x89PNG")

    post.images = ["file:///does/not/exist.png"]  # second run: file exists -> no download
    assert download_images(post, tmp_path) == paths


def test_broken_image_is_skipped(tmp_path):
    post = Post(activity_id="1", url="u", images=["file:///does/not/exist.png"])
    assert download_images(post, tmp_path) == []
