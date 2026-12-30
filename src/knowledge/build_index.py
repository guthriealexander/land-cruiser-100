"""Rebuild the offline reference from the viewer export and the checked attachment records.

Run from the project directory after exporting the viewer and parts table.
    node src/knowledge/dump_page.mjs out/dump.json
    python -I -X utf8 src/knowledge/build_index.py out/dump.json
"""
import argparse
import csv
import html
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
K = ROOT / 'knowledge'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('dump', type=Path)
parser.add_argument('--draft', action='store_true', help='Report incomplete review data in a development export')
args = parser.parse_args()
d = json.loads(args.dump.read_text(encoding='utf8'))
review = json.loads(Path(__file__).with_name('torque_checks.json').read_text(encoding='utf8'))
(K / 'systems').mkdir(parents=True, exist_ok=True)
docs, issues, unresolved, missing_steps = [], [], [], []


def txt(value):
    value = re.sub(r'</(li|p|h2|h3|tr|summary)>', '\n', value)
    value = re.sub(r'</t[dh]>', ' | ', value)
    plain = html.unescape(re.sub(r'<[^>]+>', ' ', value))
    return '\n'.join(s for s in (re.sub(r'\s+', ' ', line).strip(' |') for line in plain.splitlines()) if s)


def save(name, head, rows):
    with (K / name).open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(head)
        writer.writerows(rows)


def markdown(name, lines):
    (K / name).write_text('\n'.join(lines).rstrip()+'\n', encoding='utf8', newline='\n')


def url(key):
    src = d['sources'][key]
    if len(src) > 1:
        return src[1]
    if not re.fullmatch(r'RM[0-9A-Z]{13}', key):
        raise ValueError('Unknown document ID '+key)
    return d['articleBase'] + key + '.html' if d['articleBase'] else ''


# Paths in the CSVs are relative to knowledge/. The offline article
# archive lives beside the private project and remains separate from PDFs.
article_files = {}
article_titles = {}
# The public copy has neither the library lists nor the books.
def listed(name):
    if not (K/name).exists():
        return []
    with (K/name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


library = (K/'manual_pages.csv').exists()
if article_list := listed("drivetrain_files.csv"):
    for entry in article_list:
        if not entry['Article']:
            continue
        key = entry['Article']
        if not re.fullmatch('RM[A-Z0-9]{13}',key) or entry['Path']!=key+'.html':
            raise ValueError('Check local drivetrain file '+entry['Path'])
        article_files[key] = '../../RM0010U-2006-Drivetrain/'+entry['Path']
        article_titles[key] = entry['Title']
local_pages = {
    'AT05-fill':'2004 comparison only · RM1071U Automatic Transmission PDF p. 10',
    'DENSO-oil':'A/C compressor installation PDF pp. 3–5',
    'EG052-06':'Toyota EG052-06 PDF pp. 1–3',
    'T-SB-0230-12-R1':'T-SB-0230-12 Rev1 PDF pp. 1–8',
    'EPA-brakes':'EPA brake and clutch dust PDF pp. 1–2',
    'OM60B63U':'2006 owner’s manual PDF · add 10 to the printed page',
}
manual_ids = {}
if not library:                     # the page data holds the same page numbers without the headings
    index = json.loads((ROOT/'src/page/manual_pages.json').read_text(encoding='utf-8'))
    for key, (volume, a, b) in index['pages'].items():
        local_pages[key] = index['volumes'][volume]+' PDF '+(f'p. {a}' if a == b else f'pp. {a}–{b}')
if library:
    for entry in listed('manual_pages.csv'):
        a, b = int(entry['First PDF page']), int(entry['Last PDF page'])
        key = entry['Document']
        local_pages[key] = entry['Volume']+' PDF '+(f'p. {a}' if a == b else f'pp. {a}–{b}')
        for i in range(a,b+1):
            manual_ids[entry['PDF file'],i] = key, entry['Heading']


with (ROOT/'src/page/ewd_refs.json').open(encoding='utf8') as stream:
    for key,(a,b) in json.load(stream).items():
        local_pages[key] = 'EM0011U PDF '+(f'p. {a}' if a==b else f'pp. {a}–{b}')


def link(key):
    label = '['+key+'](<'+url(key)+'>)' if url(key) else key
    return label+(' ('+local_pages[key]+')' if key in local_pages else '')


def links(ids):
    return ' · '.join(map(link, dict.fromkeys(ids)))


def variant_steps(j):
    side = j['side']
    if not side:
        yield 'As shown', j['steps']
        return
    where = 'Rear' if side == 'rear' else 'Front'
    _, left, right = j.get('choices') or ('Wheel', where+' left', where+' right')
    yield left, j['steps']
    yield right, j['right']
    if side == 'any':
        yield 'Rear left', j['rearLeft']
        yield 'Rear right', j['rearRight']


def part_names(st):
    return list(dict.fromkeys(st['off']+st['show']+st['restore']))


# Read the local, searchable manual extracts as reference material. Nothing
# below uses the occurrence of a number elsewhere in this corpus as evidence.
pages = []
for path in sorted((K / 'manual_text').glob('*.txt')):
    head, *sections = path.read_text(encoding='utf-8-sig').split('\n=== ')
    book, year = re.match(r'BOOK (.*?) \| YEAR (.*?) \|', head).groups()
    for section in sections:
        page, _, body = section.partition('\n')
        title = re.search(r'Title: (.*?)(?:; 2006 MY|\n)', body)
        label = title[1] if title else next((s for s in body.splitlines() if len(s)>6), '')
        # Carry the article ID and heading over to continuation pages,
        # including illustration-only leaves that otherwise have no title.
        m = re.match(r'PDF page (\d+)',page)
        hit = manual_ids.get((head.split(' | FILE ')[-1], int(m[1]))) if m else None
        if hit:
            label = hit[0]+' · '+hit[1]
        path_hint = f'manual_text/{path.name}, {page}'
        if book=='RM0010U Drivetrain':
            key = Path(page).stem
            label = key+' · '+article_titles[key]
            path_hint = article_files[key]
        pages.append(('manual', f'{book} ({year})', label[:140], body, path_hint))

grades = {'A':'2006 U.S. Toyota reference', 'B':'Earlier U.S. or related-model evidence',
          'C':'Other market', 'D':'General guidance only'}
used, source_uses = defaultdict(dict), defaultdict(set)
steps, procedures, locations = [], [], []
job_sources, sides = Counter(), Counter()
for k, s in d['systems'].items():
    for name, j in s['repairs'].items():
        grade, title, note, data = j['source']
        label = f'{s["name"]} / {name}'
        job_sources[grade] += 1
        if grade != 'A':
            unresolved.append(f'- **{label}** ({grade}) {title}. {note}')
        for key in data['docs']:
            source_uses[key].add(label)
        helpers = []
        for other, target, *side in data.get('related', []):
            if target not in d['systems'][other]['repairs']:
                raise ValueError(f'Broken repair link {label} to {target}')
            helpers.append(d['systems'][other]['name']+' / '+target+(' ('+side[0]+')' if side and side[0] else ''))
        for key in data.get('safety', []):
            for doc in d['safety'][key][2]:
                source_uses[doc].add('Precaution / '+key)
        count = 0
        for side, variant in variant_steps(j):
            sides[label] += 1
            for i, st in enumerate(variant, 1):
                for part in part_names(st):
                    used[part][label] = None
                key = st.get('see', '')
                ref = st.get('section', '')
                if key and key not in data['docs']:
                    raise ValueError(f'{label}, {side}, step {i} references {key} outside the repair sources')
                if not key or not ref:
                    missing_steps.append(f'{label} / {side} / {i}')
                if variant is j['steps'] and key and ref:
                    count += 1
                steps.append([k, name, grade, side, i, st['t'], key, ref, url(key) if key else '',
                              ' | '.join(st['show']), ' | '.join(st['off']), ' | '.join(st['hide']),
                              ' | '.join(st['restore']), j['warn'] if i==1 else '', st.get('pdf',''),article_files.get(key,'')])
        procedures.append([k, s['name'], name, grade, title, note, data.get('section',''), data.get('checks',''),
                           len(j['steps']), count, sides[label], ' | '.join(data['docs']),
                           ' | '.join(data.get('safety', [])), ' | '.join(helpers)])
if missing_steps:
    issues.append(f'{len(missing_steps)} steps lack an article or section, including '+missing_steps[0])

# Index the exact side first. A specific hold overrides a generic joint.
rows, seen, holds, held_parts = [], set(), {}, {}
seen_names = set()
for r in d['parts']:
    part, side = r['Part'], r['Side']
    pid = part+(' '+side[0].upper() if side else '')
    if pid in seen_names:
        raise ValueError('Duplicate part ID '+pid)
    seen_names.add(pid)
    for code in d.get('catalogByPart',{}).get(pid,[]):
        source_uses[code].add('Catalog / '+pid)
    tq, pg = r['Torque N.m'], r['Torque source page']
    item = held = None
    for key in dict.fromkeys([pid, part]):
        held = review['holds'].get(key)
        item = review['joints'].get(key)
        if held or item:
            seen.add(key)
            break
    book = year = grade = found = points = method = caution = ''
    for code in re.findall(r'RM[0-9A-Z]{13}', pg):
        source_uses[code].add('Part / '+pid)
    for code in pg.split(' · '):
        if code in d['sources']:
            source_uses[code].add('Part / '+pid)
    expected = held or item
    if expected and (expected.get('torque',''), expected['source'], expected['attachment']) != (tq,pg,r['Fasteners']):
        issues.append(pid+' differs from the reviewed attachment, source or torque')
        method, caution, tq = 'changed', 'Withheld until checked again.', ''
    elif held:
        method, caution = 'hold', held['attachment']
        holds[key] = held
    elif item:
        where = item['points']
        if not where or not all(a in pg and a in d['sources'] and re.fullmatch(r'RM[0-9A-Z]{13}',a) and
                                b in ('step','drawing','table') and c and vals for a,b,c,vals in where):
            raise ValueError('Incomplete torque evidence for '+pid)
        book, year, grade, found = 'RM0010U U.S. repair manual', '2006', 'A', 'yes'
        points = ' | '.join(a+' '+c+' ('+', '.join(vals)+' N·m)' for a,b,c,vals in where)
        method = ' + '.join(dict.fromkeys(b for a,b,c,vals in where))
        caution = item.get('note','')
        for doc, kind, loc, vals in where:
            locations.append([pid, tq, r['Fasteners'], doc, kind, loc, ' | '.join(vals), url(doc), caution,
                              local_pages.get(doc,''), article_files.get(doc,'')])
        if caution:
            held_parts[key] = caution
    elif tq:
        issues.append(pid+' has no attachment review')
        method, caution, tq = 'missing','Withheld until the joint is reviewed.', ''
    related = list(dict.fromkeys([*used.get(pid, {}), *used.get(part, {})]))
    rows.append([part, side, r['Toyota part number'], r['Part number note'], r['Assembly'], r['Fasteners'],
                 tq, pg, book, year, grade, found, r['Shape source'], r['Tolerance +- mm'],
                 ' | '.join(related), d['partText'].get(part, ''), method, points, caution])

unknown = set(source_uses)-d['sources'].keys()
if unknown:
    issues.append('Missing evidence records '+', '.join(sorted(unknown)))
if issues and not args.draft:
    raise ValueError('Review required before export\n'+'\n'.join(issues[:16]))
for issue in issues[:16]:
    print('DRAFT', issue)
save('parts.csv', ['part','side','toyota_number','number_note','group','fasteners','torque_nm','torque_page',
                   'torque_book','book_year','trust','value_found_on_page','shape_source','tolerance_mm',
                   'used_in_repairs','what_it_does','review_method','reviewed_locations','caution'], rows)
save('torque_sources.csv', ['part_id','setting_nm','attachment','document','review_method','section',
                            'values_nm','link','caution','section_pdf','local_article'], locations)
save('procedures.csv', ['system_id','system','repair','grade','source','scope','instructions','review',
                        'steps','steps_with_link','variants','documents','precautions','related_repairs'], procedures)
save('repair_steps.csv', ['system_id','repair','grade','variant','step','action','document','section','link',
                          'show','move','hide','restore','warning','section_pdf','local_article'], steps)
save('sources.csv', ['document','title','source','link','references','used_in','section_pdf','local_article'], [
    [key, record[0], record[2] if len(record)>2 else 'Toyota RM0010U (archive)',
     url(key), len(source_uses[key]), ' | '.join(sorted(source_uses[key])), local_pages.get(key,''), article_files.get(key,'')] for key,record in sorted(d['sources'].items())])

for key in d['sources']:
    if library and re.fullmatch(r'RM[A-Z0-9]{13}',key) and key not in article_files and key not in local_pages:
        issues.append('Missing local source for '+key)

# ---- wires, tests and codes
U = d['units']; WR, TS, CO = [], [], []
def wire_fields(w):
    """Colors read from left to right. A named transition applies after that terminal."""
    if 'colors' not in w or 'transitions' not in w:
        raise ValueError('Missing viewer wire colors. Regenerate the page and run dump_page.mjs first.')
    return (w['colors'] or 'not printed',
            ', '.join(f'{pin} → {color}' for pin,color in w['transitions']),
            w.get('note',''))
def wire_line(w):
    color, changes, note = wire_fields(w)
    line = (f"{U[w['a']]['name']} {w['p']} | {w['s'] or '-'} | {color} | "
            f"{' > '.join(w['k']) or 'direct'} | {U[w['b']]['name']} {w['e']}")
    if changes: line += f" | Changes after {changes}"
    if note: line += f" | {note}"
    return line
for s, cs in d['wiring'].items():
    for c, C in cs.items():
        drawing_ref = ' | '.join(f"{q['id']} PDF {q['pages']}" for q in C['drawings'])
        for w in C['wires']:
            color, changes, note = wire_fields(w)
            WR.append([d['systems'][s]['name'], C['name'], U[w['a']]['name'], w['p'], w['s'],
                       color, ' > '.join(w['k']), U[w['b']]['name'], w['e'], 'EM0011U (2006 US)',
                       changes, note, drawing_ref])
        for t in C['tests']: TS.append([d['systems'][s]['name'], C['name'], *[txt(q) for q in t]])
save('wires.csv', ['system', 'circuit', 'from_unit', 'from_pin', 'signal', 'color', 'through_plugs', 'to_unit', 'to_pin', 'source', 'changes_after', 'lead_note', 'related_drawings'], WR); save('circuit_tests.csv', ['system', 'circuit', 'measure_at', 'condition', 'correct_value'], TS)
for s, S in d['systems'].items():
    for c, t in S['codes'].items(): w = d['wiring'].get(s, {}).get(d['codeCircuit'].get(c, '')); CO.append([c, S['name'], t, S['codePart'].get(c, ''), w['name'] if w else ''])
save('codes.csv', ['code', 'system', 'meaning', 'first_part_to_look_at', 'circuit'], sorted(CO))


# Keep each complete job searchable along with its prerequisites, exceptions
# and side-specific instructions. Repeat a variant only when its text or
# evidence changes. The machine-readable step export always has every side.
def add_job(markup, k, s, name, j):
    grade, title, note, data = j['source']
    body = [f'**{grade} · {grades[grade]}**', '', title, '']
    if note:
        body.extend([note, ''])
    if j['warn']:
        body.extend(['> '+j['warn'], ''])
    if data.get('section'):
        body.extend([data['section'], ''])
    for key in data.get('safety', []):
        head, text, ids = d['safety'][key]
        body.extend([f'**{head}**  ', text+' '+links(ids), ''])
    variants = list(variant_steps(j))
    grouped = {}
    for label, variant in variants:
        signature = tuple((st['t'],st.get('see',''),st.get('section','')) for st in variant)
        group = grouped.setdefault(signature, [[],variant])
        group[0].append(label)
    for labels, variant in grouped.values():
        if j['side']:
            body.extend(['#### '+' · '.join(labels), ''])
        for i, st in enumerate(variant, 1):
            key = st.get('see')
            at = ' · '+link(key)+' '+st.get('section','') if key else ''
            body.append(f"{i}. {st['t']}{at}")
        body.append('')
    if data.get('related'):
        body.extend(['#### Related repairs', ''])
        for other, target, *spec in data['related']:
            desc = ' · '+spec[0] if spec and spec[0] else ''
            body.append(f"- [{d['systems'][other]['name']}]({other}.md) · {target}{desc}")
        body.append('')
    body.extend(['#### Scope and references', ''])
    if data.get('checks'):
        body.extend([data['checks'], ''])
    body.extend([f"- {link(doc)} · {d['sources'][doc][0]}" for doc in data['docs']])
    body.append('')
    markup.extend(['### '+name, '', *body])
    plain = re.sub(r'\[([^\]]+)\]\(<[^>]+>\)', r'\1', '\n'.join(body))
    docs.append(('repair', s['name'], name, plain, f'systems/{k}.md'))


for s,S in d['systems'].items():
    source = txt(S['src'] if s!='ahc' else d['html']['ahcsrc'])
    o = ['# '+S['name'], '', S['intro'], '']
    if S['warn']:
        o.extend(['> '+S['warn'], ''])
    o.extend(['## Where the values come from', '', source, ''])
    o.extend(['## Operation', ''])
    for name, text in S['states']:
        o.extend(['**'+name+'**  ', text, ''])
    X = txt(S['extra'] if s!='ahc' else d['html']['ahc'])
    o.extend(['## Checks, limits and tables', '', X, ''])
    docs.append(('check',S['name'],'Checks, limits and tables',X,f'systems/{s}.md'))
    docs.append(('system',S['name'],S['how'],S['intro']+'\n'+'\n'.join(f'{n} · {t}' for n,t in S['states']),f'systems/{s}.md'))
    o.extend(['## Repairs', '', 'For a U.S. 2006 model built in 2005. Confirm the equipment, build date and VIN. Read the cited Toyota procedure and diagrams before starting. [Open issues](../OPEN-POINTS.md) · [Fastener notes](../TORQUE.md)', ''])
    for name, j in S['repairs'].items():
        add_job(o,s,S,name,j)
    o.extend(['## Symptoms', ''])
    for name, items in S['symptoms'].items():
        body = [f'{i}. {t}' for i,t in enumerate(items,1)]
        o.extend(['### '+name, '', *body, ''])
        docs.append(('symptom', S['name'], name, '\n'.join(body), f'systems/{s}.md'))
    if S['codes']:
        o.extend(['## Trouble codes', ''])
        o.extend(f'- **{code}** · {text}' for code,text in S['codes'].items())
        o.append('')
    if d['wiring'].get(s):
        o.extend(['## Circuits in EM0011U', '', 'See the [wiring guide](../WIRING.md) for connector views, color changes, production variants and conflicting checks.', ''])
        for c,C in d['wiring'][s].items():
            lines = [wire_line(w) for w in C['wires']]
            tests = [f'{txt(a)} | {txt(b)} | {txt(e)}' for a,b,e in C['tests']]
            block = [C['text'], '', 'From | signal | color | through | to', '']
            block.extend('- '+l for l in lines)
            if tests:
                block.extend(['', 'Measure at | condition | correct value', ''])
                block.extend('- '+t for t in tests)
            o.extend(['### '+C['name'], '', *block, ''])
            docs.append(('circuit',S['name'],C['name'],'\n'.join(block),f'systems/{s}.md'))
    markdown(f'systems/{s}.md',o)

for r in rows:
    setting = ('Torque in N·m · '+r[6]) if r[6] else ('Torque on hold' if r[16]=='hold' else 'No quick torque')
    body = ['Toyota number · '+(r[2] or 'none')+' '+r[3],
            'Fasteners · '+(r[5] or 'none on file'), setting, r[18] if r[18]!=r[5] else '',
            r[7], r[17], 'Used in repairs · '+(r[14] or 'none'), r[15]]
    docs.append(('part',r[4],r[0]+(', '+r[1] if r[1] else ''),'\n'.join(filter(None,body)),'parts.csv'))
for c in CO:
    docs.append(('code',c[1],c[0],f'{c[2]}\nFirst part to look at · {c[3] or "not given"}\nCircuit · {c[4] or "none on file"}','codes.csv'))
for key, record in d['sources'].items():
    uses = sorted(source_uses[key])
    desc = (record[2] if len(record)>2 else 'Toyota RM0010U (2006)')+'\n'+url(key)
    if key in local_pages or key in article_files:
        desc += '\nLocal reference · '+(local_pages.get(key) or article_files[key])
    docs.append(('source',record[2] if len(record)>2 else 'RM0010U (2006)',key+' · '+record[0],
                 desc+'\n'+'\n'.join(uses),'sources.csv'))
docs.extend(pages)

empty = sorted({r[0] for r in rows if not r[2]})
o = ['# Open points', '',
     '**2006 U.S. UZJ100 · manufactured in 2005**', '',
     'The build month is unknown. Confirm the VIN, door label and installed equipment. Verify current Toyota information before work on a disputed joint or an option-dependent assembly. [Toyota TIS](https://techinfo.toyota.com/) · [Recall lookup](https://www.toyota.com/recall/)', '',
     '## Walkthroughs with evidence limits', '', *unresolved, '',
     'Grades describe the main source. Read each repair’s scope notes for exceptions. The exploded view only separates objects in the illustration.', '',
     '## Withheld settings', '']
if issues:
    o[2:2] = ['**Draft · incomplete export**', '', *('- '+i for i in issues[:16]), '']
for key,q in sorted(holds.items()):
    refs = links(re.findall(r'RM[0-9A-Z]{13}', q['source']))
    if 'AT05-fill' in q['source']:
        refs += ' · '+link('AT05-fill')
    o += [f"- **{key}** · {q['attachment']} "+q.get('comparison','')+' '+refs]
o.extend(['', '## Special cases and partial settings', ''])
for key,note in sorted(held_parts.items()):
    o.append('- **'+key+'** · '+note+' '+links(re.findall(r'RM[0-9A-Z]{13}',review['joints'][key]['source'])))
o.extend(['', 'Read the [torque notes](TORQUE.md) together with the [attachment references](torque_sources.csv). The setting at a joint and the reading on a wrench with an extension can differ. Follow the specified tool length and orientation.', '',
          '## Other limits', '',
          '- The [wiring guide](WIRING.md) describes electrical variants, connector views and inconsistencies between the circuit and inspection pages.',
          '- The [parts guide](PARTS.md) identifies equipment and catalog assumptions. A number can refer to the larger supplied assembly.',
          '- The [model notes](MODEL.md) explain which dimensions and movements are approximate. A model gap cannot certify real-world clearance or a lifting point.', '',
          f'## Names without a unique Toyota number ({len(empty)})', '',
          'See the reason in the number note column of [parts.csv](parts.csv).', ''])
o.extend('- '+n for n in empty)
markdown('OPEN-POINTS.md', o)

# Build atomically so a failed rebuild leaves an existing search database intact.
target = K / 'index.db'
temp = target.with_suffix('.tmp.db')
temp.unlink(missing_ok=True)
db = sqlite3.connect(temp)
try:
    db.execute("create virtual table t using fts5(kind unindexed, grp, title, body, place unindexed, tokenize='porter unicode61')")
    db.executemany('insert into t values (?,?,?,?,?)', docs)
    db.execute("insert into t(t) values('optimize')")
    db.execute("insert into t(t) values('integrity-check')")
    db.commit()
finally:
    db.close()
temp.replace(target)
print('docs',len(docs),dict(Counter(x[0] for x in docs)))
print(len(WR),'wires',len(TS),'tests',len(CO),'codes')
print(len(procedures),'walkthroughs',dict(job_sources),sum(x[8] for x in procedures),'primary steps',
      len(steps),'steps including all variants',len(missing_steps),'missing article or section')
print(sum(bool(r[6]) for r in rows),'part settings',len(locations),'source locations',len(holds),'holds',len(issues),'export issues')
