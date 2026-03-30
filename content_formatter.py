"""
content_formatter.py
Trims and formats raw article lists into clean per-section data
ready for the PDF generator. No AI — pure curation.
"""

from config import SECTIONS


def _truncate(text: str, max_chars: int) -> str:
    """Truncate text to max_chars, appending ellipsis if cut."""
    if not text:
        return ""
    text = text.strip()
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit(" ", 1)[0] + "..."


def format_section(section_key: str, articles: list[dict]) -> list[dict]:
    """
    Given a list of raw article dicts, return a clean list capped at
    the section's max_articles limit. Each item has:
      - title   (max 110 chars)
      - summary (max 160 chars, may be empty)
      - source  (max 40 chars)
      - date    (short string like 'Feb 20')
      - url
    """
    # Find max_articles for this section
    max_articles = next(
        (s["max_articles"] for s in SECTIONS if s["key"] == section_key),
        5,
    )

    formatted = []
    for art in articles[:max_articles]:
        title = _truncate(art.get("title", ""), 110)
        if not title:
            continue
        formatted.append({
            "title": title,
            "summary": _truncate(art.get("summary", ""), 160),
            "source": _truncate(art.get("source", ""), 40),
            "date": art.get("date", ""),
            "url": art.get("url", ""),
        })

    return formatted


def format_all_sections(raw: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """
    raw  -> {section_key: [article_dict, ...]}
    Returns same structure with each section capped and cleaned.
    """
    return {key: format_section(key, articles) for key, articles in raw.items()}
