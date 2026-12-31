"""Check the actual viewer export in an isolated temporary project.
Run python -I -X utf8 src/tests/wire_export.py from the repository root.
Only wiring is under test. No exported GLBs or manual search pages are needed.
"""
import csv
import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def run(root, *args):
    result = subprocess.run(args, cwd=root, encoding='utf8', capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stdout[-900:] + result.stderr[-1400:])


def check(root):
    target = root / 'knowledge'
    dump = json.loads((root / 'dump.json').read_text('utf8'))
    with (target / 'wires.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    with (target / 'circuit_tests.csv').open(encoding='utf-8-sig', newline='') as f:
        tests = list(csv.DictReader(f))
    assert rows and tests
    units = dump['units']
    count, tested, transitions, circuits = 0, 0, 0, 0
    by_key = {}
    for sys_id, group in dump['wiring'].items():
        title = dump['systems'][sys_id]['name']
        md = (target / 'systems' / (sys_id+'.md')).read_text('utf8')
        if group:
            assert 'EM0011U' in md, sys_id
            assert '(../WIRING.md)' in md and (target/'WIRING.md').is_file(), sys_id
        for cid, circuit in group.items():
            circuits += 1
            tested += len(circuit['tests'])
            for w in circuit['wires']:
                row = rows[count]
                count += 1
                key = (sys_id, cid, w['p'], w['e'])
                by_key[key] = row
                assert all(row[k].strip() for k in
                           ('from_unit', 'from_pin', 'to_unit', 'to_pin', 'color')), key
                assert row['source'] == 'EM0011U (2006 US)', key
                assert (row['system'],row['circuit']) == (title,circuit['name']), key
                assert (row['from_unit'],row['to_unit']) == (
                    units[w['a']]['name'],units[w['b']]['name']), key
                assert (row['from_pin'],row['to_pin']) == (w['p'],w['e']), key
                assert row['color'] == (w['colors'] or 'not printed'), key
                assert row['through_plugs'] == ' > '.join(w['k']), key
                assert row['lead_note'] == w.get('note',''), key
                assert row['changes_after'] == ', '.join(
                    f'{a} → {c}' for a,c in w['transitions']), key
                assert all(a in w['k'] for a,c in w['transitions']), key
                assert row['color'].split(' → ')[1:] == [c for a,c in w['transitions']], key
                for k in ('changes_after','lead_note','color'):
                    assert row[k] in md, (key,k)
                transitions += bool(w['transitions'])
    assert count == len(rows) and tested == len(tests)
    # Verify return to the original color, two sequential connector
    # changes, color changes at a junction block and on a mirrored pair.
    assert by_key['ign','dlc','ED','D7-5']['color'] == 'BR → SB → BR'
    assert by_key['brk','tpws','T25-8','T27-3']['changes_after'] == 'IU1-15 → SB, IF2-12 → G-W'
    assert by_key['brk','tpws','T25-3','C15-16']['changes_after'] == '3Q-43 → SB'
    for ant,pin,wc in [('T30-1','T26-3','Ii1-1'), ('T31-1','T26-2','Ij1-1')]:
        assert by_key['brk','tpws',pin,ant]['through_plugs'] == wc
    db = sqlite3.connect((target / 'index.db').as_uri()+'?mode=ro', uri=True)
    try:
        assert db.execute("select count(*) from t where kind='circuit'").fetchone()[0] == circuits
        match = db.execute("select count(*) from t where kind='circuit' and body like ?",
                           ('%IU1-15 → SB, IF2-12 → G-W%',)).fetchone()[0]
        assert match, 'no switch color changes in text search'
    finally:
        db.close()
    print(f'{circuits} exported views, {count} rows, {transitions} multicolor rows, '
          f'{tested} checks including shared views')


def main():
    with tempfile.TemporaryDirectory(prefix='lc-wire-export-') as temp:
        root = Path(temp)
        def copy(name):
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, path)
        for p in (ROOT/'src/page').iterdir():
            if p.is_file():
                copy(p.relative_to(ROOT))
        for name in ('src/lc_belt.py','src/lc_camprofile.py','src/lc_powertrain.py',
                     'src/vendor/meshoptimizer/meshopt_decoder_reference.mjs',
                     'src/vendor/meshoptimizer/LICENSE.md','src/knowledge/dump_page.mjs',
                     'src/knowledge/build_index.py','src/knowledge/torque_checks.json','model/parts.csv',
                     'knowledge/manual_pages.csv','knowledge/drivetrain_files.csv','knowledge/WIRING.md'):
            copy(name)
        # assemble.py reads file sizes, never the model geometry.
        (root/'viewer').mkdir()
        # Use the packaged path. Empty build inputs trigger a geometry split.
        for name in ('outside.glb.gz','inside.glb.gz','inside2.glb.gz'):
            (root/'viewer'/name).touch()
        run(root,sys.executable,'-I','-X','utf8','src/page/assemble.py')
        run(root,'node','src/knowledge/dump_page.mjs','dump.json')
        run(root,sys.executable,'-I','-X','utf8','src/knowledge/build_index.py','dump.json')
        check(root)


if __name__ == '__main__':
    main()
