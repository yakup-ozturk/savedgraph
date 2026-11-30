from li_core import Analysis, Post
from li_obsidian import TopicIndex, write_post

INDEX = TopicIndex([
    {"name": "RAG", "parent": "KI", "aliases": ["Retrieval Augmented Generation", "rag-systems"]},
    {"name": "KI"},
])
POST = Post(activity_id="7371234567890123456", url="https://www.linkedin.com/posts/x", author="Max Muster",
            author_url="https://www.linkedin.com/in/max", text="Zeile 1\n\nZeile 2", local_images=["Assets/linkedin/1_1.png"],
            posted_at="2026-09-12T08:00:00+00:00", saved_at="2026-10-01")
ANALYSIS = Analysis(activity_id=POST.activity_id, title="Agentic RAG: was ist neu?", summary="Kurzfassung",
                    key_message="Aussage", learnings=["Lernpunkt"], topics=["rag-systems", "RAG", "Neues Thema"],
                    currency_status="veraltet", successor="GraphRAG", sources=["https://example.com"])


def test_topic_normalization():
    assert INDEX.normalize(["rag-systems", "RAG", " ", "Neu"]) == ["RAG", "Neu"]


def test_write_post_creates_note_author_and_topics(tmp_path):
    rel = write_post(tmp_path, POST, ANALYSIS, INDEX)
    assert rel == "Posts/2026/2026-09-12 – Max Muster – Agentic RAG was ist neu.md"
    note = (tmp_path / rel).read_text(encoding="utf-8")
    assert 'autor: "[[Max Muster]]"' in note
    assert 'themen: ["[[RAG]]", "[[Neues Thema]]"]' in note
    assert "![[Assets/linkedin/1_1.png]]" in note and "- [ ] Lernpunkt" in note and "GraphRAG" in note
    assert (tmp_path / "Autoren" / "Max Muster.md").exists()
    assert "**Oberthema:** [[KI]]" in (tmp_path / "Themen" / "RAG.md").read_text(encoding="utf-8")
    assert "status: vorschlag" in (tmp_path / "Themen" / "Neues Thema.md").read_text(encoding="utf-8")
    assert (tmp_path / "_Dashboards" / "Übersicht.md").exists()


def test_rewrite_keeps_user_edits_and_removes_renamed_note(tmp_path):
    first = write_post(tmp_path, POST, ANALYSIS, INDEX)
    author_note = tmp_path / "Autoren" / "Max Muster.md"
    author_note.write_text("meine Notiz", encoding="utf-8")
    ANALYSIS_NEW = Analysis(**{**ANALYSIS.__dict__, "title": "Neuer Titel"})
    second = write_post(tmp_path, POST, ANALYSIS_NEW, INDEX)
    assert first != second and not (tmp_path / first).exists() and (tmp_path / second).exists()
    assert author_note.read_text(encoding="utf-8") == "meine Notiz"


def test_my_notes_survive_rewrite(tmp_path):
    rel = write_post(tmp_path, POST, ANALYSIS, INDEX)
    note = tmp_path / rel
    note.write_text(note.read_text(encoding="utf-8").split("## Meine Notizen")[0] + "## Meine Notizen\nWichtig für Kapitel 3!", encoding="utf-8")
    rel2 = write_post(tmp_path, POST, Analysis(**{**ANALYSIS.__dict__, "title": "Umbenannt"}), INDEX)
    assert "Wichtig für Kapitel 3!" in (tmp_path / rel2).read_text(encoding="utf-8")


def test_topic_pages_follow_content(tmp_path):
    write_post(tmp_path, POST, ANALYSIS, INDEX)
    rag = tmp_path / "Themen" / "RAG.md"
    page = rag.read_text(encoding="utf-8")
    assert "## Posts (1)" in page and "Agentic RAG was ist neu" in page and "  - Aussage" in page
    assert "abgelöst durch **GraphRAG**" in page
    assert "**Unterthemen:** [[RAG]]" in (tmp_path / "Themen" / "KI.md").read_text(encoding="utf-8")

    rag.write_text(page + "\nMeine Gedanken zu RAG", encoding="utf-8")
    # Analyse ändert sich: Post gehört nicht mehr zu RAG -> Seite passt sich an, eigene Notiz bleibt
    write_post(tmp_path, POST, Analysis(**{**ANALYSIS.__dict__, "topics": ["Neues Thema"]}), INDEX)
    page = rag.read_text(encoding="utf-8")
    assert "## Posts (0)" in page and "Meine Gedanken zu RAG" in page
    assert "## Posts (1)" in (tmp_path / "Themen" / "Neues Thema.md").read_text(encoding="utf-8")


def test_tags_from_topics_parents_and_status(tmp_path):
    rel = write_post(tmp_path, POST, ANALYSIS, INDEX)
    note = (tmp_path / rel).read_text(encoding="utf-8")
    assert 'tags: ["linkedin", "rag", "ki", "neues-thema", "status/veraltet"]' in note


def test_topic_tag_slugs():
    from li_obsidian.topics import topic_tag
    assert topic_tag("Künstliche Intelligenz") == "künstliche-intelligenz"
    assert topic_tag("Daten & Plattformen") == "daten-und-plattformen"
    assert topic_tag("2026") == ""  # rein numerische Tags erlaubt Obsidian nicht


def test_refresh_merges_synonyms_in_existing_notes(tmp_path):
    from li_obsidian.topic_pages import refresh_topics
    raw = TopicIndex([])  # zuerst ohne Ontologie geschrieben -> Synonym bleibt eigenes Thema
    rel = write_post(tmp_path, POST, Analysis(**{**ANALYSIS.__dict__, "topics": ["rag-systems"]}), raw)
    assert (tmp_path / "Themen" / "rag-systems.md").exists()

    refresh_topics(tmp_path, INDEX)  # jetzt ist rag-systems ein Synonym von RAG
    note = (tmp_path / rel).read_text(encoding="utf-8")
    assert 'themen: ["[[RAG]]"]' in note and "## Verknüpfte Themen\n[[RAG]]" in note
    assert not (tmp_path / "Themen" / "rag-systems.md").exists()
    assert "## Posts (1)" in (tmp_path / "Themen" / "RAG.md").read_text(encoding="utf-8")


def test_obsolete_page_with_user_notes_is_kept(tmp_path):
    from li_obsidian.topic_pages import refresh_topics
    rel = write_post(tmp_path, POST, Analysis(**{**ANALYSIS.__dict__, "topics": ["rag-systems"]}), TopicIndex([]))
    page = tmp_path / "Themen" / "rag-systems.md"
    page.write_text(page.read_text(encoding="utf-8") + "\nwichtig", encoding="utf-8")
    refresh_topics(tmp_path, INDEX)
    assert page.exists()


def test_parent_change_in_topics_yaml_updates_page(tmp_path):
    write_post(tmp_path, POST, ANALYSIS, INDEX)
    moved = TopicIndex([{"name": "RAG", "parent": "Suche"}, {"name": "Suche"}, {"name": "KI"}])
    from li_obsidian.topic_pages import refresh_topics
    refresh_topics(tmp_path, moved)
    assert "**Oberthema:** [[Suche]]" in (tmp_path / "Themen" / "RAG.md").read_text(encoding="utf-8")
    note = next((tmp_path / "Posts").rglob("*.md")).read_text(encoding="utf-8")
    assert '"rag", "suche"' in note and '"ki"' not in note  # Tags folgen der neuen Hierarchie
