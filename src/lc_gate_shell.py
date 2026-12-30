"""Inner access openings and hinge-feed passages for the split back door.

RM000001BLG000X identifies the separate locks, cables and stays. The
hole outlines are inferred from U.S. panel photographs. Dimensions and
routing clearances are for illustration only.
"""
import math
import numpy as np
from lc_lib import resample, ccw, offset, panel, smooth
from lc_shields import circle,outline

def installed(rear,poly,d=44.):
    """Return patch coordinates at the installed, recessed panel depth."""
    yz=np.asarray(poly,float)
    a=yz
    for i in range(4):
        q=rear.inv(a,(1,2))
        a=yz+rear.normal(q)[:,1:]*d
    return ccw(q)

def low(rear,h,metal,group):
    # The center release and key barrel are separate. The outboard
    # service holes are behind the two removable three-clip covers.
    openings=[
        outline([(-90,887),(47,887),(72,902),(84,958),(69,977),
                 (-104,977),(-117,960),(-112,907)],8),
        outline([(-206,919),(-304,873),(-368,882),(-369,945),
                 (-356,972),(-232,972)],10)]
    for s in (-1,1):
        opening=outline([(555,833),(639,829),(664,846),(662,869),(646,891),
                         (658,920),(662,955),(645,962),(567,961),(549,937)],9,7)
        openings.append(opening*[s,1])
        openings.append(circle(298*s,789,31,29,n=30))
        openings.append(circle(441*s,918,14))
    openings.extend([circle(663,782,21,23,n=32),circle(-146,877,10)])
    loops=[offset(resample(h,9),15)]
    loops.extend(installed(rear,a) for a in openings)
    return panel('in',rear,loops,metal,group,off=-44,spacing=20,hem=2,r=1,step=5,mirror=False)

def passage(obj,c,r,span=30.,lateral=False,vertical=False,corners=None):
    """Punch a short oval passage in an open metal or trim surface.
    Faces are split at the perimeter, retaining each folded return.
    """
    import bmesh
    from mathutils import Vector
    x,y,z=c
    w,h=r
    base=Vector((y*.001,x*.001,z*.001))
    mesh=obj.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    # Blender stores (vehicle y, vehicle x, vehicle z).
    order=(2,1,0) if vertical else ((0,1,2) if lateral else (1,0,2))
    vec=lambda a,b,d:Vector([(a,b,d)[i] for i in order])
    axis=vec(1,0,0)
    extents=vec(span,w,h)*.001
    lo,hi=base-extents,base+extents
    active=[f for f in bm.faces if all(any(v.co[j]>lo[j] for v in f.verts)
                      and any(v.co[j]<hi[j] for v in f.verts) for j in range(3))]
    if not active:
        bm.free()
        return
    planes=[(axis,span),(-axis,span)]
    for a in np.linspace(0,math.tau,24 if corners else 18,endpoint=False):
        u,v=math.cos(a),math.sin(a)
        if corners:
            radius=min(w,h,corners)
            planes.append((vec(0,u,v),(w-radius)*abs(u)+(h-radius)*abs(v)+radius))
        else:
            q=vec(0,u/w,v/h)
            planes.append((q.normalized(),1./q.length))
    for n,d in planes:
        if not active:break
        n=Vector(n)
        p=base+n*(d*.001)
        edges={e for f in active for e in f.edges}
        geom=active+list(edges)+list({v for e in edges for v in e.verts})
        result=bmesh.ops.bisect_plane(bm,geom=geom,dist=1e-7,plane_co=p,plane_no=n)
        active=[f for f in result['geom'] if isinstance(f,bmesh.types.BMFace) and
                f.is_valid and (f.calc_center_median()-p).dot(n)<0.]
    if active:
        bmesh.ops.delete(bm,geom=active,context='FACES')
        bm.normal_update()
        bm.to_mesh(mesh)
        mesh.update()
    bm.free()

def trim_duct():
    """Cut the LH feed port in both the main trim and its folded edge."""
    import bpy
    import lc_gate_locks
    for o in bpy.data.objects:
        if o.type=='MESH' and o.get('pid') in ('Quarter trim panel L','Quarter trim panel R'):
            coordinates(o,lc_gate_locks.quarter)
            if o.get('pid')=='Quarter trim panel L':
                passage(o,(3758,721,839),(16.6,19.),22)

def coordinates(obj,update):
    """Apply a local sheet-metal correction in millimetres."""
    mesh=obj.data
    a=np.empty(len(mesh.vertices)*3,np.float32)
    mesh.vertices.foreach_get('co',a)
    v=a.reshape(-1,3)[:,[1,0,2]]*1000.
    update(v)
    a[:]=(v[:,[1,0,2]]*.001).ravel()
    mesh.vertices.foreach_set('co',a)
    mesh.update()

def frame_return(v):
    # At the roof, some boundary normals of the body surface vanish at
    # the trimmed edge. Restore the 54 mm return using the central slope.
    ring=v.reshape(4,-1,3)
    d=ring[1]-ring[0]
    x,y,z=ring[0].T
    m=(z>1700)&(np.linalg.norm(d,axis=1)<1)
    ring[0,m]+=[-3,0,-2]
    ring[1,m]=ring[0,m]+np.array([-.36,0,-.933])*54



def split_seal():
    """Bulb seal on the upper flange of the lower gate.

    The inboard run passes forward of both the center striker and the
    release handle. Ends tuck behind the lamp shoulders.
    Cross section and station positions are estimates in millimetres.
    """
    from lc_mat import RUBBER
    from lc_lib import loft
    profile=[(-5.6,.05),(5.6,.05),(6.1,.5),(6.,1.65),(5.1,2.1),
             (2.5,2.5),(2.4,4.6),(3.1,7.6),(5.25,11.3),
             (5.7,14.6),(5.3,17.3),(4.1,19.3),(2.2,20.7),
             (0.,21.1),(-2.3,20.7),(-4.35,19.),(-5.4,17.),
             (-5.7,14.35),(-5.1,11.6),(-2.8,7.9),(-2.35,5.2),
             (-2.7,3.),(-4.4,2.5),(-6.,1.7),(-6.15,.6)]
    rows=[]
    for y in np.arange(-576.,577.,8.):
        a=abs(y)
        x=np.interp(a,[0,60,115,220,330,405,465,510,550,576],
                      [3839,3841,3845,3845,3841,3831,3821,3814,3810,3808.47])
        base=999.05
        # The center garnish curves up beside the latch. Increase the
        # bulb height under these recesses without moving its mounting lip.
        rise=np.interp(a,[0,32,48,88,130,176,208,230,253,280,335],
                       [0,0,1.2,1.2,2.6,4.6,5.1,4.6,3.,1.6,0])
        rows.append([(x+b,y,base+h+rise*min(1.,max(0.,(h-6.)/14.))) for b,h in profile])
    loft('split gate weatherstrip',rows,RUBBER,'Openings',sharp=38)

def sill_profile(frame,seal):
    """Form a recessed lower channel under the lower back door swing.

    The folded lip follows the floor below the rear scuff plate. The
    lower run has room for the bumper member and the hinge arc. Fade
    into the unmodified jamb on either side. Stations are illustrative.
    """
    def channel(v):
        rings=v.reshape(4,-1,3)
        x,y,z=rings[0].copy().T
        u=np.abs(y)
        # The lowest point of the modeled sweep is 635 mm at the center.
        # Return behind the bumper step, rising above the outboard stays.
        h=np.interp(u,[0,80,200,340,470,590,680,715,740,760],
                       [630.,631.,636.,646.,654.,657.,658.,663.,688.,720.])
        xb=np.interp(u,[0,100,275,435,560,650,695,730,753],
                        [3872,3871,3863,3852,3834,3818,3808,3799,3798])
        # The spare-wheel hoist rod enters at the rear step beside the
        # centerline. Pull the edge of the return clear of its angled
        # path to the carrier (RM0000018W9000X, OM60B63U p. 278).
        xb-=34.*(1.-smooth(13.,38.,np.abs(y-18.5)))
        a=1.-smooth(739.,753.,u)
        w=1.-smooth(710.,730.,z)
        rings[0,:,0]+=a*w*(xb-x)
        rings[0,:,2]+=(1.-smooth(693.,728.,z))*(h-z)
        # Inside the trough, tighten the bend around the gate corners.
        end=1.-smooth(672.,745.,z)
        x1=3748.-5.*smooth(495.,685.,u)
        rings[1,:,0]+=end*(x1-rings[1,:,0])
        rings[1,:,2]+=end*(h+1.-rings[1,:,2])
        # Turn the pinch weld up toward each jamb. The outer bend datum
        # is also the reference for the matching row on the weatherstrip.
        old=rings[2].copy()
        w=1.-smooth(706.,793.,z)
        rings[2,:,0]+=w*(x1-3.-rings[2,:,0])
        target=np.interp(z,[659.,668.,681.,700.,710.,721.,734.,746.],
                          [727.,727.2,728.,729.5,731.,735.,740.5,751.5])
        tilt=(1.-smooth(723.,747.,z))
        rings[2,:,2]+=tilt*(target-rings[2,:,2])
        # Both returns narrow beside body mount No.5.
        shift=rings[2]-old
        rings[3]+=shift
        width=1.-.6*smooth(525.,636.,u)*(1.-smooth(727.,769.,z))
        ref=rings[2,:,0]
        rings[3,:,0]=ref+width*(rings[3,:,0]-ref)
        corner=smooth(663.,682.,z)*(1.-smooth(723.,741.,z))

        def rubber(v):
            strip=v.reshape(7,-1,3)
            strip+=shift[None,:,:]
            strip[:,:,0]=ref+width*(strip[:,:,0]-ref)
            # Ease the inside radius so the adjacent bends in the thick
            # rubber follow a continuous path around the corner.
            for _ in range(3):
                lap=np.roll(strip,1,axis=1)+np.roll(strip,-1,axis=1)-2*strip
                strip+=.22*corner[None,:,None]*lap
        coordinates(seal,rubber)
    coordinates(frame,channel)


def upper_return(v):
    # Give the folded edge room to swing past the fixed channel at
    # the original Toyota hinge positions. The seam width is estimated.
    x,y,z=v.T
    x+=18*smooth(3428,3463,x)*(1-smooth(3482,3523,x))*smooth(1727,1763,z)*(1-smooth(1787,1805,z))
    x+=3.6*smooth(1792,1802,z)*(1-smooth(3474,3498,x))*(1-smooth(338,422,np.abs(y)))

def ports(obj,moving):
    # The hose and harness use separate slots in the return. Leave
    # clearance for the boot through the 78-degree illustrated swing.
    if moving:
        passage(obj,(3496,246,1768),(16.2,25),29)
        passage(obj,(3496,211,1768),(9,19),27)
    else:
        passage(obj,(3460,246,1749),(16,22),31)
        passage(obj,(3460,211,1748),(9,17),29)

def high(rear,h,g,metal,group):
    # The latch window has shoulders for the fixing screws. The other
    # access windows give access to the release, wiper motor and relay.
    access=[
        outline([(-165,1040),(-103,1040),(-88,1054),(-66,1054),
                 (-52,1042),(66,1042),(68,1106),(40,1106),(26,1131),
                 (-11,1131),(-34,1121),(-67,1122),(-83,1137),(-152,1137),
                 (-166,1126),(-166,1096),(-149,1092),(-149,1075),(-165,1072)],7),
        outline([(89,1042),(203,1042),(218,1061),(345,1061),(392,1086),
                 (392,1167),(309,1177),(119,1177),(87,1164)],11),
        outline([(-188,1042),(-350,1042),(-427,1065),(-427,1162),
                 (-260,1177),(-188,1177)],12)]
    loops=[offset(resample(h,9),15),offset(g,-2)]
    loops.extend(installed(rear,a) for a in access)
    return panel('in',rear,loops,metal,group,off=-44,spacing=22,hem=2,r=1,step=5,mirror=False)

def upper_edges(frame,inside,glass_return):
    for obj in (frame,inside):
        coordinates(obj,upper_return)
        ports(obj,True)
    # Allow the ceramic terminal tabs to pass through the black glass reveal.
    for s in (-1,1):
        for obj in (inside,glass_return):
            passage(obj,(3707,679*s,1322),(11,14),18)

def seam_backing(rear,line,material):
    """The fixed dark return follows the 5.5 mm split between panels.

    Tuck behind both lamp edges, skirt the striker, narrow at the lower
    hinge, and stop at the roof flange. A 30 mm strip through the moving
    hem would be torn apart by the lamp and hatch at the fit stage.
    """
    from lc_lib import mesh
    p=resample(np.asarray(line,float),9,False)[:-1]
    p[-1]=.5*(p[-1]+p[-2])
    t=np.gradient(p,axis=0)
    t/=np.linalg.norm(t,axis=1,keepdims=True)
    normal=np.c_[-t[:,1],t[:,0]]
    z=rear(p)[:,2]
    depth=-8-15.2*smooth(756,800,z)*(1-smooth(1102,1144,z))+5*smooth(1600,1734,z)
    edge=-1.25-.77*smooth(760,798,z)+3.42*smooth(949,979,z)*(1-smooth(1040,1063,z))
    def side(w):
        q=np.clip(p+normal*np.asarray(w).reshape(-1,1),0,[rear.U,rear.V])
        return rear(q)+rear.normal(q)*depth[:,None]
    n=len(p)
    mesh('Seam liner',np.vstack([side(2.5),side(edge)]),
         [(i,i+1,n+i+1,n+i) for i in range(n-1)],material,'Liners',0,True)
