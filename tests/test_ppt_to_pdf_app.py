from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ppt_to_pdf_app as app


def test_rejects_missing_input(tmp_path: Path) -> None:
    with pytest.raises(app.ConversionError, match="does not exist"):
        app.convert_ppt_to_pdf(tmp_path / "missing.pptx")


def test_rejects_unsupported_extension(tmp_path: Path) -> None:
    source = tmp_path / "notes.txt"
    source.write_text("hello", encoding="utf-8")

    with pytest.raises(app.ConversionError, match="Unsupported extension"):
        app.convert_ppt_to_pdf(source)


def test_requires_converter(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(app.shutil, "which", lambda *_: None)

    with pytest.raises(app.ConversionError, match="No supported converter"):
        app._resolve_converter()
