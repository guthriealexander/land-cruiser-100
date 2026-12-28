"""Pack the viewer into one HTML file that opens with a double-click. No Python, web server or internet is needed to use it.
run: python3 src/tools/make_single_file.py     writes "land-cruiser-100-manual.html" in the project folder"""
import base64, json, pathlib, re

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

def main():
    h = (VIEW/'index.html').read_text(encoding='utf-8')
    imports = {'three': module(THREE/'build/three.module.js'), 'three-core': module(THREE/'build/three.core.js')}
    imports.update({'three/addons/'+n: module(THREE/'examples/jsm'/n) for n in JSM})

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
