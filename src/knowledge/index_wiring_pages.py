"""Locate the split EM0011U drawings in the combined forum PDF by page text.

Run after updating the private source register. The locator is specific
to that file. An earlier catalog name on the folder reads EM0010U.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
K = ROOT / 'knowledge'
CONTENTS = ROOT / 'manuals/EM0010U/ewd/contents'


def signature(page):
    text = ''.join(page.get_text().split())
    return hashlib.sha256(text.encode()).digest()


def coordinates(book):
    with pymupdf.open(book) as pdf:
        signatures = [signature(p) for p in pdf]
    covered = set()
    rows = []
    systems = {}
    for section in ('relay', 'routing', 'system', 'overall'):
        for path in sorted((CONTENTS / section / 'pdf').glob('*.pdf')):
            with pymupdf.open(path) as pdf:
                seq = [signature(p) for p in pdf]
                lines = pdf[0].get_text().splitlines()
            matches = [i for i in range(len(signatures)) if signatures[i:i+len(seq)] == seq]
            # The forum book repeats the engine sheet, including
            # the same diagram content stream, at 29 and 32. Retain
            # both positions, but flag the misleading dash filename.
            if section=='relay' and matches==[28,31] and path.stem in ('EngineL-R','InpaneL-R'):
                with pymupdf.open(book) as combined:
                    if combined[28].read_contents()!=combined[31].read_contents():
                        raise ValueError('Recheck the duplicate relay sheet')
                matches = [28 if path.stem=='EngineL-R' else 31]
            if len(matches) != 1:
                raise ValueError(f'{path.name} in {section} has {len(matches)} matches')
            start = matches[0] + 1
            end = start + len(seq) - 1
            covered.update(range(start, end+1))
            title = ' '.join(lines[-2].split()) if section == 'system' else ''
            if section=='relay':
                title={'InpaneL-R':'Duplicate of engine relay sheet 29. Do not use as a dash layout.',
                       'EngineL-R':'Engine compartment relay locations',
                       'FLB':'No image in source. Use Power Source sheet 1.'}.get(path.stem,'')
            rows.append([section, path.stem, title, start, end, path.relative_to(ROOT).as_posix()])
            if section == 'system':
                systems[path.stem] = [start, end, title]
    if len(covered) != len(signatures):
        raise ValueError('Unmatched pages '+str(sorted(set(range(1,len(signatures)+1))-covered)))
    return sorted(rows, key=lambda r:r[3]), systems


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--folder', type=Path, default=ROOT.parent)
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    with (K / 'manual_sources.csv').open(encoding='utf-8-sig', newline='') as stream:
        book = next(r for r in csv.DictReader(stream) if r['Publication']=='EM0011U')
    file = args.folder / book['PDF beside project folder']
    with file.open('rb') as handle:
        if hashlib.file_digest(handle, 'sha256').hexdigest() != book['SHA-256']:
            raise ValueError('The combined diagram book changed. Confirm its edition first.')
    rows, systems = coordinates(file)
    s = io.StringIO(newline='')
    writer = csv.writer(s)
    writer.writerow(['Section','Drawing','System title','First PDF page','Last PDF page','Local file'])
    writer.writerows(rows)
    data = json.dumps(systems, ensure_ascii=False, separators=(',', ':'))
    page = ROOT / 'src/page'
    docs = json.loads((page/'evidence.json').read_text('utf-8'))
    locations = {}
    for key, record in docs.items():
        if len(record)<2 or '/ewd/contents/' not in record[1]:
            continue
        name = record[1].split('/ewd/contents/')[1].split('#')[0]
        match, = [row for row in rows if row[5].endswith('/'+name)]
        locations[key] = match[3:5]
    refs = json.dumps(locations, sort_keys=True, separators=(',',':'))
    for path, content in [(K/'wiring_pages.csv', s.getvalue().encode('utf-8-sig')),
                          (page/'ewd_refs.json', refs.encode('utf-8')),
                          (ROOT/'src/page/ewd_pages.json', data.encode('utf-8'))]:
        if args.check:
            if path.read_bytes()!=content:
                raise ValueError('Stale page index '+str(path))
        else:
            path.write_bytes(content)
    print(len(rows), 'drawings,', len(systems), 'systems,', book['PDF pages'], 'combined pages checked')


if __name__ == '__main__':
    main()