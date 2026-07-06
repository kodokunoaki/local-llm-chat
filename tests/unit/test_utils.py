from app.core.utils import compact_error, model_label, safe_markdown, safe_text


def test_safe_text_strips_and_escapes_html() -> None:
    assert safe_text(" <b>Hello</b> ") == "&lt;b&gt;Hello&lt;/b&gt;"


def test_safe_markdown_escapes_html_without_stripping_markdown() -> None:
    result = safe_markdown("**ok** <script>alert('x')</script>")

    assert "**ok**" in result
    assert "&lt;script&gt;" in result
    assert "<script>" not in result


def test_safe_markdown_keeps_safe_links() -> None:
    result = safe_markdown("[docs](https://example.test/path)")

    assert result == "[docs](https://example.test/path)"


def test_safe_markdown_neutralizes_script_links() -> None:
    result = safe_markdown("[bad](javascript:alert(1))")

    assert result == "[bad](#)"
    assert "javascript:" not in result


def test_safe_markdown_neutralizes_script_images() -> None:
    result = safe_markdown("![bad](data:text/html,<svg onload=alert(1)>)")

    assert result.startswith("![bad](#)")
    assert "data:" not in result


def test_model_label_normalizes_underscores() -> None:
    assert model_label("qwen2.5_3b") == "qwen2.5 3b"


def test_compact_error_truncates_long_messages() -> None:
    result = compact_error("x" * 200)

    assert len(result) == 140
    assert result.endswith("...")
