from app.core.utils import compact_error, model_label, safe_text


def test_safe_text_strips_and_escapes_html() -> None:
    assert safe_text(" <b>Hello</b> ") == "&lt;b&gt;Hello&lt;/b&gt;"


def test_model_label_normalizes_underscores() -> None:
    assert model_label("qwen2.5_3b") == "qwen2.5 3b"


def test_compact_error_truncates_long_messages() -> None:
    result = compact_error("x" * 200)

    assert len(result) == 140
    assert result.endswith("...")
