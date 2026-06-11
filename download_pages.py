#!/usr/bin/env python3
"""Download a range of page images from an archive.org book.

Book: https://archive.org/details/everythingyoualw00reubrich
Pages 342..453 (inclusive).
"""

import os
import time
import urllib.request

IDENTIFIER = "everythingyoualw00reubrich"
START_PAGE = 342
END_PAGE = 453
OUT_DIR = "everythingyoualw00reubrich_pages"

# IIIF image API: <id>$<leaf-index> -> full-resolution JPEG.
URL_TEMPLATE = (
    "https://iiif.archive.org/iiif/"
    "{id}${page}/full/max/0/default.jpg"
)

HEADERS = {"User-Agent": "Mozilla/5.0 (page-downloader)"}


def download_page(page: int, out_dir: str) -> bool:
    url = URL_TEMPLATE.format(id=IDENTIFIER, page=page)
    dest = os.path.join(out_dir, f"page_{page:04d}.jpg")
    if os.path.exists(dest):
        print(f"skip  {dest} (already exists)")
        return True

    req = urllib.request.Request(url, headers=HEADERS)
    for attempt in range(4):  # retry with exponential backoff
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
            with open(dest, "wb") as f:
                f.write(data)
            print(f"saved {dest} ({len(data):,} bytes)")
            return True
        except Exception as e:
            wait = 2 ** (attempt + 1)
            print(f"page {page} failed ({e}); retry in {wait}s")
            time.sleep(wait)
    print(f"GAVE UP on page {page}")
    return False


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    failed = []
    for page in range(START_PAGE, END_PAGE + 1):
        if not download_page(page, OUT_DIR):
            failed.append(page)
        time.sleep(0.5)  # be polite to the server
    if failed:
        print(f"\nFailed pages: {failed}")
    else:
        print("\nAll pages downloaded.")


if __name__ == "__main__":
    main()
