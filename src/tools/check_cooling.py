"""Check the installed fan sweep, radiator and heater hose joints.

Run in Blender on out/raw.blend and out/work.blend. Pass -- routes to
also verify the generated coolant overlays. These tolerances describe
the illustrative meshes. They are not Toyota inspection limits.
"""
from pathlib import Path
import json,sys
import bpy
import numpy as np

SRC=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(SRC),str(SRC/'tools')]
from check_glove import mesh,tree
import lc_cooling as C
import lc_heating as H
from lc_engine import BY,BZ

def fan_sweep(objects):
    center=np.array([BY(2252),BZ(378)])
    v,blade_faces=mesh(objects['Fan'])
    r=np.linalg.norm(v[:,1:]-center,axis=1)
    radius=r.max()
    x=v[r>radius-15,0]
    assert 255<radius<265 and np.ptp(x)>40,'Check fan axis, scale and blade span'
    # Project the throat triangles onto the plane of the fan. Use the
    # closest point of each edge, not just the corners of the polygon.
    vs,fs=mesh(objects['Fan shroud'])
    lip=vs[:,0].max()
    coverage=(lip-x.min())/np.ptp(x)
    assert .35<coverage<.65,('Fan tip coverage',coverage)
    q=vs[fs]
    q=q[(q[:,:,0].max(1)>=x.min())&(q[:,:,0].min(1)<=x.max()),:,1:]-center
    edges=np.roll(q,-1,axis=1)-q
    t=np.clip(-(q*edges).sum(2)/np.maximum((edges*edges).sum(2),1.e-9),0,1)
    clearance=np.linalg.norm(q+t[:,:,None]*edges,axis=2).min()-radius
    assert 12<clearance<25,('Shroud radial gap',clearance)
    # Circumscribe every blade triangle in a closed cylinder. The
    # hub extends farther aft and gets its own smaller radius. Include
    # any triangle crossing the boundary in the larger swept volume.
    margin=6.
    hub=130.
    blade_x=v[blade_faces[r[blade_faces].max(axis=1)>hub],0]
    lo=v[:,0].min()-margin
    hi=blade_x.max()+margin
    rear=v[:,0].max()+margin
    n=128
    angle=np.arange(n)*np.pi*2/n
    directions=np.column_stack((np.cos(angle),np.sin(angle)))/np.cos(np.pi/n)
    rings=[(lo,radius),(hi,radius),(hi,hub),(rear,hub)]
    vertices=np.vstack([np.column_stack((np.full(n,xx),center+(rr+margin)*directions))
                        for xx,rr in rings])
    faces=[]
    for row in range(len(rings)-1):
        for i in range(n):
            a,b=row*n+i,row*n+(i+1)%n
            faces.extend(((a,b,a+n),(b,b+n,a+n)))
    last=n*(len(rings)-1)
    for i in range(1,n-1):
        faces.extend(((0,i+1,i),(last,i+last,i+last+1)))
    rr=(radius+margin)/np.cos(np.pi/n)
    sweep=tree(vertices,np.array(faces))
    tested=0
    for name,o in objects.items():
        if name in ('Fan','Fluid coupling'):continue
        bb=np.array(o.bound_box)[:,[1,0,2]]*1000
        if (bb.min(0)>np.r_[rear,center+rr]).any() or (bb.max(0)<np.r_[lo,center-rr]).any():continue
        points,faces=mesh(o)
        axial=(points[:,0]>=lo)&(points[:,0]<=rear)
        limit=np.where(points[axial,0]<=hi,radius,hub)+margin
        inside=np.linalg.norm(points[axial,1:]-center,axis=1)<limit
        if inside.any() or sweep.overlap(tree(points,faces)):
            raise AssertionError('Inside expanded fan sweep: '+name)
        tested+=1
    print('360 degree fan sweep',tested,'neighbors, radial shroud gap',
          round(float(clearance),2),'mm, blade coverage',round(float(100*coverage),1),'%')

def check(objects,overlays=None):
    fan_sweep(objects)
    upper='Radiator hose, upper'
    lower='Radiator hose, lower'
    # Path, hose radius, and the two mating parts with expected bore radii.
    hoses={
        upper:(C.radiator_path(C.UPPER),22,('Water bypass joint, front',16),('Radiator',15.6)),
        lower:(C.radiator_path(C.LOWER),23,('Water inlet',16),('Radiator',16.5)),
        H.FEED:(H.PATHS[H.FEED],11.1,('Water bypass joint, rear',5.7),(H.I,5.75)),
        H.RETURN:(H.PATHS[H.RETURN],11.1,(H.O,5.75),('Water bypass pipe',5.6)),
        H.FRONT:(H.PATHS[H.FRONT],11.1,(H.I,5.75),('Heater radiator (heater core)',6.4)),
        H.BACK:(H.PATHS[H.BACK],11.1,('Heater radiator (heater core)',6.4),(H.O,5.75)),
        H.DOWN:(H.PATHS[H.DOWN],10.1,(H.I,5.2),(H.PI,6.3)),
        H.UP:(H.PATHS[H.UP],10.1,(H.PO,6.3),(H.O,5.2)),
        H.REAR:(H.PATHS[H.REAR],10.1,(H.PI,6.3),('Rear heater radiator pipes',6.35)),
        H.RETOUR:(H.PATHS[H.RETOUR],10.1,('Rear heater radiator pipes',6.35),(H.PO,6.3))}
    if overlays:
        flow=json.loads((overlays/'coo_lines.json').read_text())
        assert json.loads((overlays/'coo_ends.json').read_text())==C.installed_ends()
        for name,path in H.PATHS.items():
            np.testing.assert_allclose(flow[name],path,atol=.006,rtol=0)
        np.testing.assert_allclose(flow['Water bypass pipe'][0],H.COLD,atol=.5)
        np.testing.assert_allclose(flow['Oil cooler pipe'][0],C.OCPIPE[0]+C.SHIFT,atol=.5)
    for name,(path,r,a,b) in hoses.items():
        points,faces=mesh(objects[name])
        if overlays:
            np.testing.assert_allclose(flow[name],path[::-1] if name==lower else path,
                                       atol=.006,rtol=0,err_msg=name)
        for p,(mate,bore) in ((path,a),(path[::-1],b)):
            # The end ring must be centered on the same axis as the
            # hollow metal stub beneath the spring band.
            axis=H.unit(p[1]-p[0])
            delta=points-p[0]
            ring=(abs(delta@axis)<.18)&(abs(np.linalg.norm(delta,axis=1)-r)<.18)
            assert ring.sum()>=10,(name,'missing end ring',p[0])
            stub=tree(*mesh(objects[mate]))
            gap=stub.find_nearest(p[0]+axis*10)[3]
            if name in H.PATHS:
                body=tree(points,faces)
                assert not body.overlap(stub),(name,mate,'heater hose intersects the seat')
                # Check both the clip station and the raised bead. A centered
                # bore alone can pass if a generic fitting cut removed the end.
                for t in (7,12,17):
                    bore_gap=body.find_nearest(p[0]+axis*t)[3]
                    assert r-3.5 < bore_gap < r-1.45,(name,mate,t,bore_gap)
            assert abs(gap-bore)<1.,(name,mate,'off-center bore',gap,bore)
        if name in (upper,lower):
            lengths=np.linalg.norm(np.diff(path,axis=0),axis=1)
            tangents=np.diff(path,axis=0)/lengths[:,None]
            curvature=np.linalg.norm(np.diff(tangents,axis=0),axis=1)*2/(lengths[1:]+lengths[:-1])
            assert 1/curvature.max()>r+5,(name,'pinched bend')
            body=tree(points,faces)
            for other in ('Fan shroud','Intake air connector','Engine wire','Drive belt',
                          'Transmission oil cooler hose, return','Power steering pump pulley'):
                assert not body.overlap(tree(*mesh(objects[other]))),(name,other)
            print(name,'centerline',round(float(lengths.sum()),1),'mm')
    print('Checked',len(hoses)*2,'hose joints and both sides of the fan')
    if overlays:print('Installed cooling flow paths match the model')

if __name__=='__main__':
    parts={o['pid']:o for o in bpy.data.objects if o.type=='MESH' and 'pid' in o}
    check(parts,SRC/'page' if 'routes' in sys.argv else None)
