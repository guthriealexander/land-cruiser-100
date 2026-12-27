"""Collect numeric/lettered cavity layouts from the installed EM0010U index.

Only the terminal designations and their relative positions are read. Do not
transfer Toyota's artwork or SVG markup. Two facing halves, repeat labels
on junctions, mixed-case IDs and alternative housings must remain separate.
Run: python -I -X utf8 src/tools/make_connectors.py [--check]
"""
from collections import Counter,defaultdict
import csv, json, math, re, sys
from pathlib import Path
SRC=Path(__file__).resolve().parents[1]
BASE=SRC.parent/'manuals'/'EM0010U'
DEST=SRC/'page'/'connectors.json'
PIN=re.compile(r'<g ewd:pinNo="([A-Za-z0-9]+)">(.*?)</g>',re.S)
DIGIT=re.compile(r'<text transform="matrix\(0\.88 0 0 1 ([\d.-]+) ([\d.-]+)\)"')
def face(pins):
    # Same face / label side and order as the EWD. Collapse only the sub-
    # unit baseline drift from individual digit placement.
    x0=min(x for n,x,y in pins)
    y0=min(y for n,x,y in pins)
    out=[]
    for n,x,y in pins:
        x=round((x-x0)*10); y=round((y-y0)*10)
        for m,u,v in out:
            if math.hypot(x-u,y-v)<30: raise ValueError(('Cavities overlap',n,m))
        out.append([int(n) if n.isdecimal() else n,x,y])
    return sorted(out,key=lambda a:(a[2],a[1]))
def read(file):
    text=file.read_text('utf-8-sig')
    pins=[]
    for n,group in PIN.findall(text):
        points=DIGIT.findall(group)
        if not points:raise ValueError((file,n,'placement missing'))
        # Two-digit numbers often have one transform per digit. Use
        # their midpoint. Font side bearing is common to all characters.
        x=sum(float(p[0]) for p in points)/len(points)
        y=sum(float(p[1]) for p in points)/len(points)
        pins.append((n,x,y))
    if len(pins)!=text.count('<g ewd:pinNo=') or not pins: raise ValueError(file)
    if '_' not in file.stem:return [face(pins)]
    pins.sort(key=lambda p:p[1]); i=len(pins)//2
    a,b=pins[:i],pins[i:]
    if Counter(k for k,*_ in a)!=Counter(k for k,*_ in b) or len({k for k,*_ in a})!=i:
        raise ValueError((file,'unpaired cavities'))
    return [face(a),face(b)]
def index():
    data=defaultdict(list)
    with (BASE/'Source list.csv').open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['Section']!='Connectors':continue
            code,_,name=r['Title'].partition(' ')
            p=BASE/r['Local file']
            if not re.fullmatch('[a-zA-Z0-9]+',code) or not re.fullmatch('[a-zA-Z0-9_-]+',p.stem):
                raise ValueError(code)
            data[code].append([name,p.stem,*read(p)])
    return dict(sorted(data.items()))
if __name__=='__main__':
    data=index()
    raw=json.dumps(data,separators=(',',':'),ensure_ascii=True).replace('<',r'\u003c')
    if '--check' in sys.argv:
        if DEST.read_text('utf8')!=raw:raise ValueError('Stale '+str(DEST))
    else:DEST.write_text(raw,encoding='utf8')
    a=[v for k in data for v in data[k]]
    print('Connector codes',len(data),'index entries',len(a),'face views',sum(len(e)-2 for e in a),
          'cavities',sum(len(p) for e in a for p in e[2:]))
