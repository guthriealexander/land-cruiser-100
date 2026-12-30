"""Text of the owner's manuals, one text file for each book, with a mark at each page. Reads the PDF files, changes nothing there.
run: python -I -X utf8 extract_manuals.py"""
import csv, os, re, hashlib, html
from collections import defaultdict
from pathlib import Path
import pymupdf
from concurrent.futures import ProcessPoolExecutor
ROOT = Path(__file__).resolve().parents[2]
OUT = (ROOT/'knowledge'/'manual_text').as_posix()
D = ROOT.parent.as_posix()+'/'
B4 = ['Air Conditioning','Automatic Transmission','Body Electrical','Body Mechanical','Brake','Charging','Cooling','Diagnostics','Emission Control','Engine Mechanical','Ignition','Introduction','Lubrication','Maintenance','Preparation','Propeller Shaft','SFI','SRS','Service Specifications','Starting','Steering','Suspension & Axle','Transfer']
def jobs(folder):
    d = Path(folder)
    for filename, name, book, year in [
            ('2006 LC NewCarFeatures-NCF275aUa CC.pdf','NCF275U-2006-New-Car-Features','NCF275U','2006'),
            ('EWD.pdf','EWD548U-2004-Wiring','EWD548U','2004'),
            ('Collision.pdf','Collision-body-repair','Collision','not printed in the book'),
            ('Owners Manual.pdf','Owners-manual-2004','Owners manual','2004')]:
        yield d/filename, name, book, year
    for b in B4:
        yield d/(b+'.pdf'), 'RM1071U-2004-'+re.sub(r'\W+', '-', b), 'RM1071U', '2004'
    with (ROOT/'knowledge/manual_sources.csv').open(encoding='utf-8-sig',newline='') as stream:
        for row in csv.DictReader(stream):
            book = row['Publication']
            src = d/row['PDF beside project folder']
            if book == 'RM0010U':
                yield src, 'RM0010U-2006-'+row['Section'].replace(' ', '-'), book, '2006'
            elif book.startswith('RM06H0E'):
                yield src, 'Wiring-Harness-Repair-2007', book+' generic housings', '2007'
            elif book == 'OM60B63U':
                yield src, 'Owners-manual-2006', book, '2006'

JOBS = list(jobs(D))

def one(j):
    src, name, book, year = j; d = pymupdf.open(src); o, empty = [f'BOOK {book} | YEAR {year} | FILE {os.path.basename(src)}'], 0
    for i, p in enumerate(d):
        t = re.sub(r'[ \t]+', ' ', p.get_text(sort=True)); t = re.sub(r'\n\s*\n+', '\n', t).strip(); empty += len(t) < 20
        t = re.sub(r'(?m)^([A-Z]{2}[-\u2013]\d{1,2}) (\d{1,2})$', r'\1\2', t, count=1); m = re.search(r'\b([A-Z]{2}[-\u2013]\d{1,3}|DI[-\u2013]\d+)\b', t[:200]+' '+t[-200:]); o.append(f'=== PDF page {i+1}'+(f' | printed {m[1]}' if m and book == 'RM1071U' else '')+f'\n{t}')
    count = len(d)
    d.close()
    open(f'{OUT}/{name}.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(o)); return name, count, empty, sum(map(len, o))
def em(folder=D):
    # The IH8MUD file is a concatenation in filename order, not the
    # printed diagram order. Index a page once even when it is referenced
    # by several systems. Preserve all corresponding combined PDF offsets.
    e = ROOT/'manuals/EM0010U'
    o = ['BOOK EM0011U | YEAR 2006 | FILE manuals/EM0010U']
    def signature(page):
        return ''.join(page.get_text().split())
    pdf = Path(folder)/'Electrical Wiring Diagrams-2006 (EM0011U, 611ppg).pdf'
    offsets = defaultdict(list)
    if pdf.is_file():
        with pymupdf.open(pdf) as book:
            for number, p in enumerate(book, 1):
                offsets[signature(p)].append(number)
    seen, files, empty = set(), set(), 0
    with (e/'Source list.csv').open(encoding='utf-8-sig') as stream:
        for r in csv.DictReader(stream):
            f = e/r['Local file']
            if f.suffix.lower() != '.pdf' or f in files:
                continue
            files.add(f)
            with pymupdf.open(f) as doc:
                for i, p in enumerate(doc,1):
                    key = signature(p)
                    if key in seen and key and offsets.get(key) == [29, 32]:
                        continue  # Same relay page 20 in EngineL-R and InpaneL-R.
                    seen.add(key)
                    if offsets and key not in offsets:
                        raise ValueError(f'No combined EWD page for {f} p. {i}')
                    loc = ' | combined PDF '+', '.join(map(str,offsets[key])) if offsets else ''
                    t = re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t]+', ' ', p.get_text(sort=True))).strip()
                    empty += len(t)<20
                    o.append(f"=== {r['Local file']} page {i}{loc} | {r['Section']}: {r['Title']}\n{t}")
    if offsets and set(offsets) != seen:
        raise ValueError('Combined wiring volume contains additional pages')
    Path(OUT,'EM0010U-2006-Wiring.txt').write_text('\n'.join(o),'utf-8',newline='\n')
    return 'EM0010U-2006-Wiring', len(o)-1, empty, sum(map(len,o))

def drivetrain(folder=D):
    """Index article text separately so search never invents a PDF page."""
    name = 'RM0010U-2006-Drivetrain'
    archive = Path(folder)/name
    if not archive.exists():
        return name, 0, 0, 0
    rows = [f'BOOK RM0010U Drivetrain | YEAR 2006 | FILE {name}']
    with (ROOT/'knowledge/drivetrain_files.csv').open(encoding='utf-8-sig',newline='') as f:
        for item in csv.DictReader(f):
            key = item['Article']
            if not key:
                continue
            if not re.fullmatch('RM[0-9A-Z]{13}',key) or item['Path']!=key+'.html':
                raise ValueError('Invalid article '+key)
            data = (archive/item['Path']).read_bytes()
            if hashlib.sha256(data).hexdigest()!=item['SHA-256']:
                raise ValueError('Changed local article '+key)
            body = data.decode('utf-8').partition('<body')[2].partition('>')[2].split('</body>')[0]
            body = re.sub(r'</(?:p|div|h[1-6]|li|tr|table)>|<br\s*/?>','\n',body)
            body = re.sub(r'</t[hd]>', ' | ', body)
            text = html.unescape(re.sub(r'<[^>]+>',' ',body))
            text = '\n'.join(v for line in text.splitlines() if (v:=' '.join(line.split()).strip(' |')))
            if key not in text or '2006 MY Land Cruiser' not in text:
                raise ValueError('Check applicability of '+key)
            rows.append('=== '+key+'.html\n'+text)
    Path(OUT,name+'.txt').write_text('\n'.join(rows),'utf-8',newline='\n')
    return name,len(rows)-1,0,sum(map(len,rows))

if __name__ == '__main__':
    with ProcessPoolExecutor(6) as x:
        for r in x.map(one, JOBS): print(*r)
    print(*em())
    print(*drivetrain())
