"""Text of the owner's manuals, one text file for each book, with a mark at each page. Reads the PDF files, changes nothing there.
run: python -I -X utf8 extract_manuals.py"""
import pymupdf, re, os, glob, sys, json
from concurrent.futures import ProcessPoolExecutor
ROOT = (__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))).replace('\\','/')); OUT = ROOT+'/knowledge/manual_text'; D = __import__('os').path.dirname(ROOT)+'/'
B4 = ['Air Conditioning','Automatic Transmission','Body Electrical','Body Mechanical','Brake','Charging','Cooling','Diagnostics','Emission Control','Engine Mechanical','Ignition','Introduction','Lubrication','Maintenance','Preparation','Propeller Shaft','SFI','SRS','Service Specifications','Starting','Steering','Suspension & Axle','Transfer']
JOBS = [(D+'RepairManual-RM0010U-Vehicle Interior-2006 (936ppg).pdf', 'RM0010U-2006-Vehicle-Interior', 'RM0010U', '2006'), (D+'2006 LC NewCarFeatures-NCF275aUa CC.pdf', 'NCF275U-2006-New-Car-Features', 'NCF275U', '2006'),
        (D+'EWD.pdf', 'EWD548U-2004-Wiring', 'EWD548U', '2004'), (D+'Collision.pdf', 'Collision-body-repair', 'Collision', 'not printed in the book'), (D+'Owners Manual.pdf', 'Owners-manual-2004', 'Owners manual', '2004')]
JOBS += [(f'{D}{b}.pdf', 'RM1071U-2004-'+re.sub(r'\W+', '-', b), 'RM1071U', '2004') for b in B4]
def one(j):
    src, name, book, year = j; d = pymupdf.open(src); o, empty = [f'BOOK {book} | YEAR {year} | FILE {os.path.basename(src)}'], 0
    for i, p in enumerate(d):
        t = re.sub(r'[ \t]+', ' ', p.get_text(sort=True)); t = re.sub(r'\n\s*\n+', '\n', t).strip(); empty += len(t) < 20
        t = re.sub(r'(?m)^([A-Z]{2}[-\u2013]\d{1,2}) (\d{1,2})$', r'\1\2', t, count=1); m = re.search(r'\b([A-Z]{2}[-\u2013]\d{1,3}|DI[-\u2013]\d+)\b', t[:200]+' '+t[-200:]); o.append(f'=== PDF page {i+1}'+(f' | printed {m[1]}' if m and book == 'RM1071U' else '')+f'\n{t}')
    open(f'{OUT}/{name}.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(o)); return name, len(d), empty, sum(map(len, o))
def em():
    import csv
    E = ROOT+'/manuals/EM0010U/'; o = ['BOOK EM0010U | YEAR 2006 | FILE manuals/EM0010U']; n = empty = 0
    for r in csv.DictReader(open(E+'Source list.csv', encoding='utf-8-sig')):
        f = E+r['Local file']
        if not f.lower().endswith('.pdf') or not os.path.exists(f): continue
        d = pymupdf.open(f)
        for i, p in enumerate(d): t = re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t]+', ' ', p.get_text(sort=True))).strip(); n += 1; empty += len(t) < 20; o.append(f"=== {r['Local file']} page {i+1} | {r['Section']}: {r['Title']}\n{t}")
    open(OUT+'/EM0010U-2006-Wiring.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(o)); return 'EM0010U-2006-Wiring', n, empty, sum(map(len, o))
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as x:
        for r in x.map(one, JOBS): print(*r)
    print(*em())
