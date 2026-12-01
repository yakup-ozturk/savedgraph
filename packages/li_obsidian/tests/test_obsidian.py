from li_core import Analysis, Post
from li_obsidian import TopicIndex, write_post

INDEX = TopicIndex([
    {"name": "RAG", "parent": "AI", "aliases": ["Retrieval Augmented Generation", "rag-systems"]},
    {"name": "AI"},
])
POST = Post(activity_id="7371234567890123456", url="https://www.linkedin.com/posts/x", author="John Doe",
            author_url="https://www.linkedin.com/in/john", text="Line 1\n\nLine 2", local_images=["Assets/linkedin/1_1.png"],
            posted_at="2026-09-12T08:00:00+00:00", saved_at="2026-10-01")
ANALYSIS = Analysis(activity_id=POST.activity_id, title="Agentic RAG: what is new?", summary="Short summary",
                    key_message="Statement", learnings=["Learning"], topics=["rag-systems", "RAG", "New Topic"],
                    currency_status="outdated", successor="GraphRAG", sources=["https://example.com"])


def test_topic_normalization():
    assert INDEX.normalize(["rag-systems", "RAG", " ", "New"]) == ["RAG", "New"]


def test_write_post_creates_note_author_and_topics(tmp_path):
    rel = write_post(tmp_path, POST, ANALYSIS, INDEX)
    assert rel == "Posts/2026/2026-09-12 – John Doe – Agentic RAG what is new.md"
    note = (tmp_path / rel).read_text(encoding="utf-8")
    assert 'author: "[[John Doe]]"' in note
    assert 'topics: ["[[RAG]]", "[[New Topic]]"]' in note
    assert "![[Assets/linkedin/1_1.png]]" in note and "- [ ] Learning" in note and "GraphRAG" in note
    assert (tmp_path / "Authors" / "John Doe.md").exists()
    assert "**Parent topic:** [[AI]]" in (tmp_path / "Topics" / "RAG.md").read_text(encoding="utf-8")
    assert "status: proposed" in (tmp_path / "Topics" / "New Topic.md").read_text(encoding="utf-8")
    assert (tmp_path / "_Dashboards" / "Overview.md").exists()


def test_rewrite_keeps_user_edits_and_removes_renamed_note(tmp_path):
    first = write_post(tmp_path, POST, ANALYSIS, INDEX)
    author_note = tmp_path / "Authors" / "John Doe.md"
    author_note.write_text("my note", encoding="utf-8")
    renamed = Analysis(**{**ANALYSIS.__dict__, "title": "New title"})
    second = write_post(tmp_path, POST, renamed, INDEX)
    assert first != second and not (tmp_path / first).exists() and (tmp_path / second).exists()
    assert author_note.read_text(encoding="utf-8") == "my note"


def test_my_notes_survive_rewrite(tmp_path):
    rel = write_post(tmp_path, POST, ANALYSIS, INDEX)
    note = tmp_path / rel
    note.write_text(note.read_text(encoding="utf-8").split("## My notes")[0] + "## My notes\nImportant for chapter 3!", encoding="utf-8")
    rel2 = write_post(tmp_path, POST, Analysis(**{**ANALYSIS.__dict__, "title": "Renamed"}), INDEX)
    assert "Important for chapter 3!" in (tmp_path / rel2).read_text(encoding="utf-8")


def test_topic_pages_follow_content(tmp_path):
    write_post(tmp_path, POST, ANALYSIS, INDEX)
    rag = tmp_path / "Topics" / "RAG.md"
    page = rag.read_text(encoding="utf-8")
    assert "## Posts (1)" in page and "Agentic RAG what is new" in page and "  - Statement" in page
    assert "superseded by **GraphRAG**" in page
    assert "**Subtopics:** [[RAG]]" in (tmp_path / "Topics" / "AI.md").read_text(encoding="utf-8")

    rag.write_text(page + "\nMy thoughts on RAG", encoding="utf-8")
    # The analysis changes: the post no longer belongs to RAG -> page adapts, own note is kept
    write_post(tmp_path, POST, Analysis(**{**ANALYSIS.__dict__, "topics": ["New Topic"]}), INDEX)
    page = rag.read_text(encoding="utf-8")
    assert "## Posts (0)" in page and "My thoughts on RAG" in page
    assert "## Posts (1)" in (tmp_path / "Topics" / "New Topic.md").read_text(encoding="utf-8")


def test_tags_from_topics_parents_and_status(tmp_path):
    rel = write_post(tmp_path, POST, ANALYSIS, INDEX)
    note = (tmp_path / rel).read_text(encoding="utf-8")
    assert 'tags: ["linkedin", "rag", "ai", "new-topic", "status/outdated"]' in note


def test_topic_tag_slugs():
    from li_obsidian.topics import topic_tag
    assert topic_tag("Artificial Intelligence") == "artificial-intelligence"
    assert topic_tag("Data & Platforms") == "data-and-platforms"
    assert topic_tag("Zürich AI") == "zürich-ai"  # non-ASCII letters are allowed in Obsidian tags
    assert topic_tag("2026") == ""  # Obsidian does not allow purely numeric tags


def test_refresh_merges_synonyms_in_existing_notes(tmp_path):
    from li_obsidian.topic_pages import refresh_topics
    raw = TopicIndex([])  # first written without ontology -> alias stays its own topic
    rel = write_post(tmp_path, POST, Analysis(**{**ANALYSIS.__dict__, "topics": ["rag-systems"]}), raw)
    assert (tmp_path / "Topics" / "rag-systems.md").exists()

    refresh_topics(tmp_path, INDEX)  # now rag-systems is an alias of RAG
    note = (tmp_path / rel).read_text(encoding="utf-8")
    assert 'topics: ["[[RAG]]"]' in note and "## Related topics\n[[RAG]]" in note
    assert not (tmp_path / "Topics" / "rag-systems.md").exists()
    assert "## Posts (1)" in (tmp_path / "Topics" / "RAG.md").read_text(encoding="utf-8")


def test_obsolete_page_with_user_notes_is_kept(tmp_path):
    from li_obsidian.topic_pages import refresh_topics
    write_post(tmp_path, POST, Analysis(**{**ANALYSIS.__dict__, "topics": ["rag-systems"]}), TopicIndex([]))
    page = tmp_path / "Topics" / "rag-systems.md"
    page.write_text(page.read_text(encoding="utf-8") + "\nimportant", encoding="utf-8")
    refresh_topics(tmp_path, INDEX)
    assert page.exists()


def test_parent_change_in_topics_yaml_updates_page(tmp_path):
    write_post(tmp_path, POST, ANALYSIS, INDEX)
    moved = TopicIndex([{"name": "RAG", "parent": "Search"}, {"name": "Search"}, {"name": "AI"}])
    from li_obsidian.topic_pages import refresh_topics
    refresh_topics(tmp_path, moved)
    assert "**Parent topic:** [[Search]]" in (tmp_path / "Topics" / "RAG.md").read_text(encoding="utf-8")
    note = next((tmp_path / "Posts").rglob("*.md")).read_text(encoding="utf-8")
    assert '"rag", "search"' in note and '"ai"' not in note  # tags follow the new hierarchy
