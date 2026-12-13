"""Read a Wowhead guide page: its markup (the text Wowhead renders the guide from) and the day it was last edited.

Set WOWHEAD_CACHE to a folder to read pages saved there (named like the URL after /guide/, slashes as _, .txt:
the date on the first line, the markup after it) instead of fetching them, e.g. to test a parser offline.
"""
import json
import os
import re
import time
import urllib.request
from pathlib import Path

UA = {'User-Agent': 'Mozilla/5.0 (compatible; forever-tiers; +https://forevertiers.github.io)'}


def get(url, tries=3):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode('utf-8')
        except Exception:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def guide(url):
    """(markup, 'YYYY-MM-DD' of the last edit or None)."""
    cache = os.environ.get('WOWHEAD_CACHE')
    if cache:
        f = Path(cache) / (url.split('/guide/')[1].replace('/', '_') + '.txt')
        if f.exists():
            date, _, md = f.read_text(encoding='utf-8').partition('\n')
            return md, date[:10]
    html = get(url)
    m = re.search(r'WH\.markup\.printHtml\(("(?:[^"\\]|\\.)*")', html)
    if not m:
        raise RuntimeError(f'{url}: no guide markup in the page')
    d = re.search(r'"dateModified"\s*:\s*"(\d{4}-\d\d-\d\d)', html)
    return json.loads(m.group(1)), d.group(1) if d else None


def tooltip(kind, id_, locale=0):
    """Wowhead tooltip JSON (name, icon, quality...) of an item, spell, npc, quest or zone; locale 8 is Portuguese."""
    pt = 'pt/' if locale else ''
    return json.loads(get(f'https://nether.wowhead.com/forever/{pt}tooltip/{kind}/{id_}?dataEnv=16&locale={locale}'))
