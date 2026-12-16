"""Added 2026-12-16 after a blank Translation Compare panel, and after finding
that production never ran with the 90s worker timeout the code assumes."""
import runpy
from pathlib import Path
from types import SimpleNamespace

import engine


def _fake_client(text):
    create = lambda **kw: SimpleNamespace(content=[SimpleNamespace(text=text)])
    return SimpleNamespace(messages=SimpleNamespace(create=create))


def _texts(result):
    return {t["version"]: t["text"] for t in result["translations"]}


def test_plain_and_bold_labels_both_parse():
    for raw in ("NASB: a (NASB 1995)\nESV: b\nNOTE: c",
                "**NASB:** a (NASB 1995)\n\n**ESV:** b\n\n**NOTE:** c"):
        r = engine.parse_translation_comparison_model(raw)
        assert _texts(r) == {"NASB": "a (NASB 1995)", "ESV": "b"}
        assert r["note"] == "c"


def test_verse_reference_returns_all_three(monkeypatch):
    monkeypatch.setattr(engine, "client", _fake_client("NASB: a\nESV: b\nNOTE: c"))
    r = engine.generate_translation_comparison("Romans 12:2 (NASB)")
    assert all(_texts(r).values())
    assert "conformed" in _texts(r)["KJV"]


def test_reference_without_verse_is_never_blank(monkeypatch):
    monkeypatch.setattr(engine, "client", _fake_client("Romans 12 is a whole chapter."))
    r = engine.generate_translation_comparison("Romans 12 (translation unspecified)")
    assert set(_texts(r).values()) == {"(reference not recognized)"}
    assert r["note"]


def test_gunicorn_timeout_matches_engine_budget():
    conf = runpy.run_path(str(Path(engine.__file__).parent / "gunicorn.conf.py"))
    assert conf["timeout"] == engine.WORKER_TIMEOUT_SECONDS
    assert engine.client.timeout + engine.HAIKU_SAFE_MARGIN_SECONDS < conf["timeout"]
