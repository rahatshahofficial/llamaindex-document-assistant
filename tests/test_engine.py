"""Offline tests: no API keys or internet needed."""
import os
import sys
sys.path.insert(0, ".")
import pytest
from pypdf import PdfWriter

import engine


def test_pages_get_page_numbers():
    docs = engine.load_pdf_pages("docs/sample_policy.pdf")
    assert [d.metadata["page_label"] for d in docs] == ["1", "2", "3"]
    assert "annual leave" in docs[2].text


def test_blank_pdf_is_rejected(tmp_path):
    blank = tmp_path / "blank.pdf"
    w = PdfWriter(); w.add_blank_page(width=100, height=100); w.write(str(blank))
    with pytest.raises(ValueError, match="No text"):
        engine.build_index(str(blank), cache_dir=str(tmp_path / "cache"))


def test_too_many_pages_are_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(engine, "MAX_PAGES", 2)
    with pytest.raises(ValueError, match="limit"):
        engine.build_index("docs/sample_policy.pdf", cache_dir=str(tmp_path / "cache"))


def test_same_file_gives_same_hash(tmp_path):
    a = tmp_path / "a.pdf"; b = tmp_path / "b.pdf"
    a.write_bytes(b"same"); b.write_bytes(b"same")
    assert engine.file_hash(str(a)) == engine.file_hash(str(b))


def test_ask_without_index():
    assert engine.ask(None, "hi") == ("Please upload a PDF first.", [])
