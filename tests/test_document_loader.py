from pathlib import Path

import pytest

from document_loader import load_markdown_documents


def test_loads_markdown_files_in_sorted_order_and_ignores_other_files(tmp_path: Path):
    (tmp_path / "b.md").write_text("# B\ncontent B", encoding="utf-8")
    (tmp_path / "a.md").write_text("# A\ncontent A", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("ignore me", encoding="utf-8")

    documents = load_markdown_documents(str(tmp_path))

    assert [item["source"] for item in documents] == ["a.md", "b.md"]
    assert documents[0]["content"] == "# A\ncontent A"


def test_missing_document_directory_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_markdown_documents(str(tmp_path / "missing"))


def test_empty_directory_returns_empty_list(tmp_path: Path):
    assert load_markdown_documents(str(tmp_path)) == []
