"""Build PDF page locators from Toyota document headers in the private volumes.

Page ranges run from a Doc ID header to the next header in the same volume.
The public viewer gets page numbers, not PDF content or local paths.
"""
import argparse
import csv
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
K = ROOT / 'knowledge'
OUT = ROOT / 'src' / 'page' / 'manual_pages.json'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def records(folder):
    with (K/'manual_sources.csv').open(encoding='utf-8-sig', newline='') as stream:
        sources = list(csv.DictReader(stream))
    for row in sources:
        name = row['PDF beside project folder']
        path = folder/name
        if path.parent != folder or digest(path) != row['SHA-256']:
            raise ValueError('Unexpected or changed manual file: '+name)
        if row['Publication'] != 'RM0010U':
            continue
        with pymupdf.open(path) as doc:
            if len(doc) != int(row['PDF pages']):
                raise ValueError(name)
            starts = []
            for i, p in enumerate(doc, 1):
                t = ' '.join(p.get_text().split())
                if 'Doc ID' not in t:
                    continue
                m = re.findall(r'\bDoc ID:\s*(RM[A-Z0-9]{13})\b', t)
                if len(m) != 1:
                    raise ValueError((name, i, t[:170]))
                title = t.partition('Title:')[2].partition(';')[0].strip()
                starts.append((i, m[0], title))
            if not starts or starts[0][0] != 1:
                raise ValueError('No opening article in '+name)
            for (i, key, title), end in zip(starts, [s[0]-1 for s in starts[1:]]+[len(doc)]):
                yield key, row['Section'], i, end, name, title


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--folder', type=Path, default=ROOT.parent)
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    rows = list(records(args.folder))
    sections = sorted(set(r[1] for r in rows))
    pages = {}
    for key, section, start, end, name, title in rows:
        if key in pages:
            raise ValueError((key, pages[key], section, start, end))
        pages[key] = [sections.index(section), start, end]
    data = json.dumps(dict(volumes=sections, pages=pages), separators=(',', ':'))
    if args.check:
        if OUT.read_text('utf8') != data:
            raise ValueError('Outdated '+str(OUT))
    else:
        OUT.write_text(data,'utf8')
        with (K/'manual_pages.csv').open('w', encoding='utf-8-sig', newline='') as stream:
            w = csv.writer(stream)
            w.writerow(['Document','Volume','First PDF page','Last PDF page','PDF file','Heading'])
            w.writerows(rows)
    print(len(pages), 'documents in', len(sections), 'volumes.', dict(Counter(r[1] for r in rows)))


if __name__ == '__main__':
    main()