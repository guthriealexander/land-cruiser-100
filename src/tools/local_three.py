"""Populate the local viewer with the same Three.js build as the hosted page.
Run only to reinstall the optional offline dependencies (Python 3).
"""
from pathlib import Path
from urllib.request import urlopen
import base64,hashlib,io,json,tarfile,re
VERSION="0.187.0"
DIST=Path(__file__).resolve().parents[2]/'viewer'/'vendor'/'three'
def get(url):
    with urlopen(url,timeout=60) as f: return f.read()
def main():
    url='https://registry.npmjs.org/three/'
    record=json.loads(get(url+VERSION))
    archive=get(url+'-/three-'+VERSION+'.tgz')
    h='sha512-'+base64.b64encode(hashlib.sha512(archive).digest()).decode()
    if record['dist']['integrity']!=h: raise ValueError('Archive integrity mismatch')
    with tarfile.open(fileobj=io.BytesIO(archive),mode='r:gz') as tar:
        paths=['LICENSE','build/three.module.js','build/three.core.js',
            'examples/jsm/controls/OrbitControls.js','examples/jsm/loaders/GLTFLoader.js',
            'examples/jsm/environments/RoomEnvironment.js','examples/jsm/utils/BufferGeometryUtils.js','examples/jsm/utils/SkeletonUtils.js']
        for name in paths:
            f=tar.extractfile('package/'+name)
            if not f or not f.readable():raise ValueError(name)
            data=f.read()
            path=DIST/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
            print(name,len(data),re.findall(r"""from ['"]([^'"]+)['"]""",data.decode('utf8'))[:8])
        (DIST/'version.txt').write_text('Three.js '+VERSION+'\nhttps://www.npmjs.com/package/three/v/'+VERSION+'\n'+h+'\n',encoding='ascii')
if __name__=='__main__': main()
