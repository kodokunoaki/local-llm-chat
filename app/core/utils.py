import re
from html import escape
from urllib.parse import urlparse

_ALLOWED_MARKDOWN_LINK_SCHEMES = {"", "http", "https", "mailto"}
_MARKDOWN_LINK_PREFIX_PATTERN = re.compile(r"!?\[[^\]\n]*\]\(")


def safe_text(value: str) -> str:
    return escape(value.strip())


def safe_markdown(value: str) -> str:
    sanitized_value = _sanitize_markdown_links(value)
    return escape(sanitized_value, quote=False)


def _sanitize_markdown_links(value: str) -> str:
    parts: list[str] = []
    position = 0
    for match in _MARKDOWN_LINK_PREFIX_PATTERN.finditer(value):
        if match.start() < position:
            continue
        destination_start = _skip_spaces(value, match.end())
        destination_end = _find_markdown_destination_end(value, destination_start)
        if destination_end is None:
            continue
        destination = value[destination_start:destination_end]
        if _is_safe_markdown_link_destination(destination):
            continue

        closing_index = _find_markdown_link_close(value, destination_end)
        parts.append(value[position : match.end()])
        parts.append("#")
        if closing_index is None:
            position = destination_end
        else:
            parts.append(")")
            position = closing_index + 1

    if not parts:
        return value
    parts.append(value[position:])
    return "".join(parts)


def _skip_spaces(value: str, position: int) -> int:
    while position < len(value) and value[position] in " \t":
        position += 1
    return position


def _find_markdown_destination_end(value: str, position: int) -> int | None:
    if position >= len(value):
        return None
    if value[position] == "<":
        closing_angle = value.find(">", position + 1)
        if closing_angle == -1:
            return None
        return closing_angle + 1

    depth = 0
    index = position
    while index < len(value):
        character = value[index]
        if character in " \t\n":
            break
        if character == "(":
            depth += 1
        elif character == ")":
            if depth == 0:
                break
            depth -= 1
        index += 1
    return index if index > position else None


def _find_markdown_link_close(value: str, position: int) -> int | None:
    depth = 0
    index = position
    while index < len(value):
        character = value[index]
        if character == "(":
            depth += 1
        elif character == ")":
            if depth == 0:
                return index
            depth -= 1
        elif character == "\n":
            return None
        index += 1
    return None


def _is_safe_markdown_link_destination(destination: str) -> bool:
    normalized_destination = destination.strip("<>").strip()
    scheme = urlparse(normalized_destination).scheme.lower()
    return scheme in _ALLOWED_MARKDOWN_LINK_SCHEMES


def model_label(model_name: str) -> str:
    clean_name = model_name.replace("_", " ").strip()
    return clean_name or "local model"


def compact_error(message: str) -> str:
    clean_message = " ".join(message.split())
    if len(clean_message) <= 140:
        return clean_message
    return f"{clean_message[:137]}..."
