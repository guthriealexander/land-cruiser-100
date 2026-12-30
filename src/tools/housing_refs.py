"""Join vehicle EWD housing numbers to Toyota's generic housing shape table.

Only a matching full part number and cavity count earns a page reference.
Do not infer order of the halves from a paired SVG filename, or infer fit
from a service part alternative. Exclude junction-specific drawing suffixes.
Run with --check to compare the viewer data with the private source PDF.
"""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / 'src' / 'page'
BOOK = ROOT.parent / 'Wiring Harness Repair Manual (RM06H0E) (2007).pdf'
DEST = PAGE / 'housing_refs.json'

def index(pdf, plugs):
    need = defaultdict(set)
    for code, rows in plugs.items():
        for name, ref, *views in rows:
            if not re.fullmatch(r'\d{5}-\d{5}|\d{10}_\d{10}', ref):
                continue
            count = len(views[0])
            if any(len(v) != count for v in views):
                raise ValueError(code)
            for pn in ref.replace('-', '').split('_'):
                need[pn[:5]+'-'+pn[5:]].add(count)
    refs = {}
    with pymupdf.open(pdf) as doc:
        for d in range(1, 236):
            t = doc[d+89].get_text().replace('\u2013','-')
            if f'D-{d}\n' not in t or 'TABLE OF HOUSING SHAPE' not in t:
                raise ValueError(f'Unexpected pagination at D-{d}')
            (sex, size, kind), = re.findall(r'<(MALE|FEMALE)> (\d+)P (Waterproof|Non-waterproof) Type',t)
            for pn in re.findall(r'\b\d{5}-\d{5}\b', t):
                if pn not in need:
                    continue
                if pn in refs or need[pn] != {int(size)}:
                    raise ValueError((pn, d, size, need[pn]))
                refs[pn] = [sex.lower(), int(size), kind.lower(), d, f'({pn})' in t]
    print(len(refs), 'housing references,', len(need)-len(refs), 'without a match')
    return dict(sorted(refs.items()))

if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('pdf', type=Path, nargs='?', default=BOOK)
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    table = index(args.pdf, json.loads((PAGE/'connectors.json').read_text('utf8')))
    raw = json.dumps(table, separators=(',',':'))
    if args.check:
        if DEST.read_text('utf8') != raw:
            raise ValueError('Stale ' + str(DEST))
    else:
        DEST.write_text(raw, encoding='utf8')
