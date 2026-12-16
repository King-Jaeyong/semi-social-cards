"""Render one evidence-linked semiconductor card to a local HTML file."""
import argparse
from html import escape
import json
from pathlib import Path
from urllib.parse import urlsplit

from compositor import Region, SceneElement, compose_card

KINDS = {"headline", "subtitle", "label", "metric", "callout",
         "annotation", "divider", "diagram", "takeaway"}


def render(document):
    references = document["evidence"]
    if not isinstance(references, dict) or not references:
        raise ValueError("provide an evidence map")
    if not isinstance(document["title"], str) or not document["title"].strip():
        raise ValueError("provide a title")
    elements, used, ids = [], set(), set()
    for row in document["elements"]:
        kind, identifier = row["kind"], row["id"]
        if kind not in KINDS or not isinstance(identifier, str) or not identifier or identifier in ids:
            raise ValueError("invalid or duplicate scene element")
        ids.add(identifier)
        refs, content = row["evidence"], row["text"]
        if not isinstance(refs, list) or not refs or not set(refs).issubset(references):
            raise ValueError("every scene element needs existing evidence IDs")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("scene elements need text")
        used.update(refs)
        elements.append(SceneElement(identifier, kind, Region(*row["region"]),
                                     content + " [" + ", ".join(refs) + "]",
                                     evidence_refs=tuple(refs)))
    links = []
    for reference in sorted(used):
        entry = references[reference]
        url = urlsplit(entry["url"])
        if url.scheme not in ("https", "http") or not url.hostname or url.username or url.password:
            raise ValueError("evidence links must use public HTTP(S) URLs")
        label = escape(entry["label"])
        links.append(f'<li>{escape(reference)}. <a rel="noreferrer" href="{escape(entry["url"], quote=True)}">{label}</a></li>')
    content = compose_card(elements, title=document["title"])
    styles = '<style>.diagram{display:grid;place-items:center;padding:40px;text-align:center;white-space:pre-line;background:#143944;color:#fff;border-radius:28px;font-size:40px;line-height:1.7}.sources{padding:24px;max-width:1080px;color:#132832}</style>'
    footer = '<aside class="sources" aria-label="Evidence"><h2>Evidence</h2><ul>' + ''.join(links) + '</ul></aside>'
    return content.replace("</head>", styles + "</head>").replace("</body>", footer + "</body>")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        card = render(json.loads(args.input.read_text(encoding="utf-8")))
        with args.output.open("x", encoding="utf-8") as output:
            output.write(card)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
