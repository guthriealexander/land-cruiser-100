"""Compare raw and fitted service meshes and summarize the fit operations.

Run in Blender with no scene open. Add -- path/to/report.csv to save a table.
Does not save either .blend. An area change can be a port or seating cut.
Review large losses in the assembled model before accepting the build.
"""
from pathlib import Path
import sys, csv, json
import bpy
import numpy as np

project=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(project/'src'))
from lc_engine import BY,BZ
out=project/'out'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
target=Path(args[0]) if args else out/'tmp'/'fit_audit.csv'
target.parent.mkdir(parents=True,exist_ok=True)
def service_clearance(scene):
    """Inspect openings and the complete swept disk, before and after fit."""
    from mathutils.bvhtree import BVHTree
    fan=None
    # Derive the search bounds from the installed fan. The blade
    # radius sweeps the same disk regardless of its axial station.
    blade=next(o for o in bpy.data.objects if o.get('pid')=='Fan')
    m=np.asarray(blade.matrix_world)
    q=(np.array(blade.bound_box)@m[:3,:3].T+m[:3,3])*1e3
    ctr=np.array([BY(2252),0.,BZ(378)])
    r=np.linalg.norm(q[:,[0,2]]-ctr[[0,2]],axis=1).max()+1
    lo,hi=ctr-r,ctr+r
    lo[1],hi[1]=q[:,1].min()-1,q[:,1].max()+1
    checks=0
    objects={}
    for o in bpy.data.objects:
        if o.type!='MESH' or 'pid' not in o:continue
        n=o['pid']
        if n!='Front floor panel':
            # Use world bounds to prune candidates before reading geometry.
            m=np.asarray(o.matrix_world)
            q=(np.array(o.bound_box)@m[:3,:3].T+m[:3,3])*1e3
            if (q.max(0)<lo).any() or (q.min(0)>hi).any(): continue
            if n=='Fluid coupling':continue
        mesh=o.data
        q=np.empty((len(mesh.vertices),3))
        mesh.vertices.foreach_get('co',q.ravel())
        m=np.asarray(o.matrix_world)
        q=(q@m[:3,:3].T+m[:3,3])*1e3
        mesh.calc_loop_triangles()
        ids=np.empty((len(mesh.loop_triangles),3),np.int32)
        mesh.loop_triangles.foreach_get('vertices',ids.ravel())
        if n=='Fan':
            fan=q,ids.tolist()
            continue
        tree=BVHTree.FromPolygons(q.tolist(),ids.tolist(),all_triangles=True)
        if n=='Front floor panel':
            for x in [2196,2246,2280]:
                for y in [275,312,371]:
                    if tree.ray_cast([y,x,790],[0,0,-1],200)[0] is not None:
                        raise ValueError(f'Pump access blocked in {scene} at {x},{y}')
                    checks+=1
            # Catch accidental loss of the whole surrounding panel as well.
            for y in (150,565):
                if tree.ray_cast([y,2240,790],[0,0,-1],200)[0] is None:
                    raise ValueError('Missing floor bordering the pump opening')
        else:
            objects[n]=tree
    if checks!=9 or fan is None:raise ValueError('Missing floor or fan')
    # The seven blades repeat. Inspect over one blade spacing in steps of
    # one degree including the span halfway to the next modeled position.
    # The shroud, hoses, wiring, brackets and radiator must stay clear.
    v,faces=fan
    hits={}
    for theta in np.radians(np.arange(0,53,1)):
        c,s=np.cos(theta),np.sin(theta)
        m=np.array([[c,0,s],[0,1,0],[-s,0,c]])
        q=(v-ctr)@m+ctr
        tree=BVHTree.FromPolygons(q.tolist(),faces,all_triangles=True)
        for n,other in objects.items():
            if n in hits:continue
            if tree.overlap(other):hits[n]=int(round(np.degrees(theta)))
    print(scene,'pump access clear at',checks,'points. Fan sweep against',len(objects),'parts',hits)
    if hits and '--strict' in args:raise ValueError('Fan sweep contact '+repr(hits))

def collect(scene):
    bpy.ops.wm.open_mainfile(filepath=str(out/(scene+'.blend')),load_ui=False)
    service_clearance(scene)
    data={}
    for o in bpy.data.objects:
        if o.type!='MESH' or 'pid' not in o:continue
        n=o['pid']
        if n in data:raise ValueError('Duplicate '+n)
        mesh=o.data
        pts=np.empty(len(mesh.vertices)*3)
        mesh.vertices.foreach_get('co',pts)
        area=np.empty(len(mesh.polygons))
        mesh.polygons.foreach_get('area',area)
        if not len(area) or not len(pts) or not np.isfinite(pts).all() or not np.isfinite(area).all() or area.sum()<=0:
            raise ValueError('Empty or non-finite mesh '+n)
        m=np.asarray(o.matrix_world)
        q=(pts.reshape(-1,3)@m[:3,:3].T+m[:3,3])*1e3
        if (q.min(0)<[-1600,-1800,-390]).any() or (q.max(0)>[1600,4600,2620]).any():
            raise ValueError('Part outside vehicle bounds '+n+' '+str((q.min(0),q.max(0))))
        data[n]=(area.sum(),q.min(0),q.max(0),len(area),len(pts))
    return data

def main():
    raw=collect('raw')
    work=collect('work')
    if not raw or raw.keys()!=work.keys():raise ValueError('Parts changed during fitting '+str(raw.keys()^work.keys()))
    runs=[json.loads(f.read_text()) for f in [out/'fit'/'raw_joints.json',out/'joints.json']]
    history={}
    for run in runs:
        for a,b,why,r,_ in run:
            if why=='NOT CUT':continue
            history.setdefault(a,[]).append((r,b))
    alerts=[]
    table=[]
    valves=0
    for part,(old,l,h,faces,xyz) in raw.items():
        new,x,y,nf,nx=work[part]
        gain=np.max(np.r_[l-x,y-h])
        if gain>.36:
            raise ValueError(f'Fitting expanded {part} by {gain:.2f} mm')
        if part.startswith(('Intake valves, cylinder ','Exhaust valves, cylinder ')):
            # A fit cut on a stem can lose an entire valve head. The
            # moving pair has no external hardware and must stay intact.
            if (nf,nx)!=(faces,xyz) or abs(new/old-1)>.00001 or max(abs(x-l).max(),abs(y-h).max())>.01:
                raise ValueError('Moving valve geometry changed by fit: '+part)
            valves+=1
        # Machine screws may add surface area. Record the compound
        # effect of all successful cuts before any hardware was added.
        logs=history.get(part,[])
        retained=float(np.prod([r for r,_ in logs]))
        change=np.maximum(x-l,h-y)
        worst=change.max()
        frac=np.max(change/np.maximum(1,h-l))
        if min(retained,new/old)<.60 or worst>20 or (frac>.3 and worst>3):
            alerts.append((part,retained,worst))
        cutters=', '.join(f'{p} ({r:.3f})' for r,p in sorted(logs) if r<.985)
        table.append([part,round(retained,3),round(new/old,3),round(max(0,worst),2),round(max(0,frac),3),cutters])
    with target.open('w',encoding='utf-8-sig',newline='') as stream:
        data=csv.writer(stream)
        data.writerow(['Part','After cut / raw area','With hardware / raw area','Largest extent lost mm','Largest fraction lost on one side','Significant trimming operations'])
        data.writerows(sorted(table,key=lambda r:r[1]))
    if valves!=16:raise ValueError(f'Expected 16 valve pairs, got {valves}')
    print('Intact valve pairs:',valves)
    print('Fit comparison',len(raw),'parts,',len(alerts),'review flags')
    for p,r,w in sorted(alerts,key=lambda v:v[1])[:30]:print(p,round(r,3),round(w,2),'mm')
    # Protect the specific passages and controls in which a Boolean on
    # an open cutter can silently delete complete islands or valve ends.
    missing=[p for p,r,q,w,f,c in table if (p in ('Air duct (vent)','Power steering flow control valve')
        or p.startswith('Oil control valve filter ')) and (r<.80 or w>8)]
    if '--strict' in args and missing:raise ValueError('Lost service geometry '+repr(missing))
if __name__=='__main__':main()
