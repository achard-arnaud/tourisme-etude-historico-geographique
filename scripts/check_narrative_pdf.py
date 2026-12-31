"""Check the extracted body of a rendered Porto book, excluding running furniture."""
import re
import sys
import unicodedata
from pathlib import Path

import pymupdf


def clean(text):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", text).lower())


def verify(manuscript, pdf):
    paragraphs = re.findall(r'<a id="(.*?)"></a>\n\n([^\n]+)', manuscript.read_text(encoding="utf-8"))
    with pymupdf.open(pdf) as book:
        if not paragraphs or not book.get_toc():
            raise ValueError("missing manuscript or bookmarks")
        body = []
        for page in book:
            if not page.get_text().strip() or any(
                not page.rect.contains(pymupdf.Rect(*word[:4])) for word in page.get_text("words")
            ):
                raise ValueError(f"empty page or overflow on page {page.number + 1}")
            body.extend(t for _, y, _, b, t, *_ in page.get_text("blocks") if y > 36 and b < 652)
        text = clean(" ".join(body))
        start = 0
        for key, paragraph in paragraphs:
            target = clean(paragraph)
            pos = text.find(target, start)
            if pos < 0:
                raise ValueError("missing or misplaced paragraph " + key)
            start = pos + len(target)
        print(len(book), "pages,", len(paragraphs), "paragraphs")


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
