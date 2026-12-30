"""Pack the viewer into one HTML file that opens with a double-click. No Python, web server or internet is needed to use it.
run: python3 src/tools/make_single_file.py     writes "land-cruiser-100-manual.html" in the project folder"""
import argparse, base64, csv, hashlib, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
VIEW, THREE = ROOT/'viewer', ROOT/'viewer/vendor/three'
OUT = ROOT/'land-cruiser-100-manual.html'
JSM = ['controls/OrbitControls.js', 'environments/RoomEnvironment.js', 'loaders/GLTFLoader.js',
       'utils/BufferGeometryUtils.js', 'utils/SkeletonUtils.js']

def once(text, old, new):
    assert text.count(old) == 1, f'expected exactly one: {old[:70]}'
    return text.replace(old, new)

def module(path):
    """A library file as a data: URL. Relative imports do not work there, so they become import map names."""
    s = path.read_text(encoding='utf-8')
    s = re.sub(r"""(from\s*)(['"])\./three\.core\.js\2""", r"\1'three-core'", s)
    s = re.sub(r"""(from\s*)(['"])\.\./(utils/\w+\.js)\2""", r"\1'three/addons/\3'", s)
    return 'data:text/javascript;base64,' + base64.b64encode(s.encode()).decode()

SUPPLEMENTS = {'RM1071U','T-SB-0230-12-R1','EG052-06','EPA-brakes','DENSO-oil'}

def local_books(folder):
    """Include basenames of the verified companion PDFs, never PDF data."""
    books = {}
    if not (ROOT/'knowledge/manual_sources.csv').exists():
        raise SystemExit('--link-pdfs needs knowledge/manual_sources.csv, the list of your own PDF files. The repository does not contain it.')
    with (ROOT/'knowledge/manual_sources.csv').open(encoding='utf-8-sig', newline='') as manifest:
        for row in csv.DictReader(manifest):
            code = row['Publication'].split()[0]
            if code not in {'RM0010U', 'EM0011U', 'OM60B63U', 'RM06H0E'} | SUPPLEMENTS:
                continue
            key = row['Section'] if code == 'RM0010U' else code
            name = row['PDF beside project folder']
            if name != pathlib.Path(name).name or not name.endswith('.pdf'):
                raise ValueError('Expected a PDF basename')
            sha = hashlib.sha256()
            with (folder/name).open('rb') as pdf:
                for chunk in iter(lambda: pdf.read(1024*1024), b''):
                    sha.update(chunk)
            if sha.hexdigest() != row['SHA-256']:
                raise ValueError('PDF edition changed. Review page numbers for '+name)
            books[key] = name
    volumes = json.loads((ROOT/'src/page/manual_pages.json').read_text('utf-8'))['volumes']
    if set(books) != set(volumes) | {'EM0011U','OM60B63U','RM06H0E'} | SUPPLEMENTS:
        raise ValueError('Check the manual volume list')
    return books

def local_articles(folder):
    """Link a complete private supplement if present, keeping the web viewer independent."""
    collection = folder/'RM0010U-2006-Drivetrain'
    if not collection.exists():
        return {}
    links = {}
    with (ROOT/'knowledge/drivetrain_files.csv').open(encoding='utf-8-sig', newline='') as manifest:
        for row in csv.DictReader(manifest):
            path = row['Path']
            if not re.fullmatch(r'(?:images/)?[A-Za-z0-9_.-]+\.(?:png|gif|jpg|css|html)', path):
                raise ValueError('Invalid local reference '+path)
            if hashlib.sha256((collection/path).read_bytes()).hexdigest() != row['SHA-256']:
                raise ValueError('Check the drivetrain reference '+path)
            code = row['Article']
            if not code:
                continue
            if not re.fullmatch(r'RM[A-Z0-9]{13}', code) or path != code+'.html' or code in links:
                raise ValueError('Invalid drivetrain article '+code)
            links[code] = collection.name+'/'+path
    docs = json.loads((ROOT/'src/page/evidence.json').read_text('utf-8'))
    pages = json.loads((ROOT/'src/page/manual_pages.json').read_text('utf-8'))['pages']
    missing = {k for k in docs if re.fullmatch('RM[A-Z0-9]{13}',k)} - pages.keys() - links.keys()
    if missing:
        raise ValueError('Missing local articles '+str(sorted(missing)))
    return links

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--link-pdfs', type=pathlib.Path, nargs='?', const=ROOT.parent,
                        help='Link verified PDFs and the optional drivetrain folder one level above the HTML file')
    args = parser.parse_args()
    h = (VIEW/'index.html').read_text(encoding='utf-8')
    imports = {'three': module(THREE/'build/three.module.js'), 'three-core': module(THREE/'build/three.core.js')}
    imports.update({'three/addons/'+n: module(THREE/'examples/jsm'/n) for n in JSM})

    if args.link_pdfs:
        refs = json.dumps(local_books(args.link_pdfs), ensure_ascii=True).replace('<', r'\u003c')
        articles = json.dumps(local_articles(args.link_pdfs), ensure_ascii=True)
        h = once(h, 'self.MODEL = ', 'self.LC_BOOKS = '+refs+'; self.LC_ARTICLES = '+articles+'; self.MODEL = ')

    # 1. The three.js library goes into the import map.
    h = once(h, "{imports:{'three':base+'build/three.module.js','three/addons/':base+'examples/jsm/'}}",
             '{imports:' + json.dumps(imports) + '}')
    # 2. The "use Open manual.cmd" message is not true for this file.
    h = once(h, "if (location.protocol === 'file:') addEventListener(", 'if (false) addEventListener(')
    # 3. The model files come from the end of this page and not from a server.
    h = once(h, "const m = MODEL[0]; m.r = fetch(m.f, {priority: 'low'}); m.r.catch(() => {});",
        "const ready = new Promise(r => addEventListener('DOMContentLoaded', r)); "
        "for (const m of MODEL) m.r = ready.then(() => { const e = document.getElementById('file:'+m.f), t = atob(e.textContent.trim()), "
        "b = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) b[i] = t.charCodeAt(i); e.remove(); return new Response(b); });")
    files = json.loads(re.search(r'self\.MODEL = (\[.*?\]);', h)[1])
    data = ''.join('<script type="application/octet-stream" id="file:%s">%s</script>\n'
                   % (m['f'], base64.b64encode((VIEW/m['f']).read_bytes()).decode()) for m in files)
    # 4. The license text of three.js must stay with the library.
    h = once(h, '</head>', '<!--\nthree.js\n\n' + (THREE/'LICENSE').read_text(encoding='utf-8').strip() + '\n-->\n</head>')
    end = h.rindex('</body>')
    h = h[:end] + data + h[end:]
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f: f.write(h)
    print(f'{OUT}  {OUT.stat().st_size/1e6:.0f} MB')

if __name__ == '__main__': main()
