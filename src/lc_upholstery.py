"""Contoured seat pads, welt seams and power rails.
Visual profile from the US 2006 beige leather interior. The service parts
follow RM0010U Interior, PDF pp. 400–406. No occupant classification
sensors, side inflators, or SRS pinouts are inferred from upholstery.
"""
import math
import numpy as np
from lc_lib import loft,tube,box,lathe,lathe_v,part,mesh,smooth
from lc_mat import mat,LEATHER,DASH,BLACK,DARK,RUBBER,STEEL,SATIN,BRASS
from lc_frame import turn
G='Cabin'
WELT=mat('Leather piping',(148,126,104),0,.57)
THREAD=mat('Leather thread',(198,173,145),0,.76)
PANEL=mat('Leather insert',(176,158,137),0,.68)
SIDES=mat('Seat side hide',(165,145,121),0,.58)
BUTTON=mat('Belt release',(192,40,35),.02,.37)
CLIP=mat('Seat slide hardware',(68,67,64),.36,.48)

def fall(x,w):
    return np.exp(-(x/w)**2)

def draw_pad(n,side,a,b,x,start,h,tilt,back):
    """Sweep a closed skin with rolled shoulders. u spans the cover, v runs
    from front to rear (seat bottom) or from lumbar to crown (seat back).
    In the second row a narrow centre section is sewn to the LH seat.
    """
    front=n=='Front seat'
    center=n=='Rear No.1 seat' and side==1
    y0=(a+b)/2
    w=(b-a)/2-2
    cuts=(.29,.615) if back else (.411,.673)
    # Narrow valleys pressed into the actual leather surface.
    spans=[(a+2,b-2)] if not center else [(a+2,149),(149,b-2)]
    us=list(np.linspace(-1,1,79 if center else 62))
    vs=list(np.linspace(0,1,38))
    for c in cuts:
        vs += [c-.018,c-.007,c,c+.007,c+.018]
    vs+= [.005,.014,.986,.995]
    seams=[]
    for l,r in spans:
        bolster=min((r-l)*.15,65 if front else 55)
        edges=(l+bolster,r-bolster)
        for e in edges:
            us += [(e+delta-y0)/w for delta in (-6,0,6)]
        seams.extend(edges)
    if center:
        us.extend([(f-y0)/w for f in (-82,-76,-71,-68,-65,-63,-54,108,110,113,116,119,122,125,130,145,149,153)])
        vs.extend([.048,.06,.068,.074,.08,.09,.1,.11,.116,.12,.127,.135,.144,.152,.64,.66,.67,.68,.69,.705,.718,.73,.741,.747])
    if not back and not front:
        vs.extend(np.linspace(.90,1,17))
    U=np.array(sorted(set(round(u,5) for u in us)))
    V=np.array(sorted(set(round(v,5) for v in vs)))
    def shell(u,v):
        u,v=np.broadcast_arrays(np.asarray(u),np.asarray(v))
        y=y0+u*w
        radius=1-(.13 if front else .04)*v**2 if back else 1-.035*(1-v)**6
        if back: radius=radius-.055*v**13-.015*(1-v)**8
        # Break front corners by drawing the edges back, preserve bolster fullness.
        edge=np.abs(u)
        H= (1.0-np.sqrt(np.maximum(0,1-(np.maximum(0,(edge-.86)/.14))**2)))
        dome=np.sin(np.pi*v)**.7
        dip=0.
        rolled=0.
        for i,(l,r) in enumerate(spans):
            left,right=seams[i*2:i*2+2]
            mask=np.clip(np.minimum(y-left,right-y)/12,0,1)
            rolled+=fall(y-(l+19),39)+fall(y-(r-19),39)
            for seam in (left,right):
                dip+=fall(y-seam,4.7)*3.75
            c=(y-left)/(right-left)
            for j,cut in enumerate(cuts):
                dip+=fall(v-cut,.011)*(5.8 if j==0 else 4.8)*mask
            # Small, varying gather folds between seams. The top shoulder and
            # leading edge of each seat remain a single smooth piece.
            pleat=(np.clip((.62-v)*29,0,1) if back else np.clip((v-.405)*28,0,1))
            wrinkle=(np.sin(44*c+1.3*np.sin(7*v)+.6*i)+.5*np.cos(72*c+6*v)+.5*np.sin(24*c-2*v))
            dip+=mask*pleat*(1.05+1.63*(fall(v-cuts[0],.055)+fall(v-cuts[1],.055)))*wrinkle
        if center:
            dip+=fall(y-149,5)*5.
        Y=y0+u*w*radius
        if front:
            # Leave a channel between the seat and console for the buckle,
            # and roll the inner shoulder back from the armrest pivot.
            k=np.clip((-u*side-.80)*5,0,1)
            Y=Y+side*k*(5 if back else 21*fall(v-.76,.15))
            if not back:
                # Narrow the outer corner where it turns behind the
                # raised return of the outboard shield.
                Y-=side*7.5*np.clip((v-.62)*4.2,0,1)*np.clip((u*side-.77)*4.4,0,1)
        if back:
            z=start+h*v-20*edge**5*v**10+7*edge**4*(1-v)**5
            xx=x+tilt*(z-start)
            bolster=(41 if front else 25)*np.minimum(1,rolled)*(.25+.75*np.sin(np.pi*(v*.81+.12))**1.35)
            depth=7+bolster+9*fall(v-.23,.19)+9*dome-dip
            depth-=27*H+16*(1-v)**19+31*v**14
            if center:
                # A flat backing for the two hinge lands and a rounded
                # surround around the entire sweep of the armrest pad.
                ymask=smooth(-79,-65,Y)*(1-smooth(115,126,Y))
                zmask=smooth(64,72,z-start)*(1-smooth(421,438,z-start))
                depth+=( -54.48-depth)*ymask*zmask
            return np.stack((xx-depth,Y,z),-1)
        xx=x+v*h+21*edge**5*(1-v)**8-11*edge**6*v**8
        if front:xx-=58*v**7
        z=start+6+(23 if front else 16)*np.minimum(rolled,1)*(.41+.59*dome)
        z+=6*dome-18*v**1.4-30*(1-v)**15-25*v**16-26*H-dip
        if not front:
            # Finish the usable surface ahead of the backrest, roll down
            # at the seat bight and return under the hinged lower edge.
            # Preserve the front corners and underside frame datums.
            f=np.clip((v-.90)/.10,0,1)
            xx=x+(h-97)*np.minimum(v/.9,1)+7*f+77*f**3
            xx+=21*edge**5*(1-v)**8-11*edge**6*v**8
            z-=25*smooth(.04,.72,f)
        return np.stack((xx,Y,z),-1)
    surf=shell(U[None,:],V[:,None])
    # Continuous rolled edge and undercut. The underside leaves room for
    # the seat frame, heater mat and the independent adjuster rails.
    rings=[]
    for i,row in enumerate(surf):
        v=V[i]; corners=[]
        for k,sg in ((-1,1),(0,-1)):
            xx,yy,zz=row[k]
            if back:
                base=x+tilt*(zz-start)
                coords=[(xx+12,yy+sg*1,zz),(base+71,yy-sg*1,zz),
                        (base+97,yy-sg*12,zz),(base+106,yy-sg*30,zz)]
            else:
                coords=[(xx,yy+sg*1,zz-13),(xx,yy-sg*3,start-115),
                        (xx,yy-sg*15,start-139),(xx,yy-sg*30,start-148)]
            if front:
                if back:
                    # Behind the foam is a removable service board. Leave
                    # room at the lower side for the recliner and skirt.
                    coords=[(a0,sy-sg*fall(v,.11)*6,z0) for a0,sy,z0 in coords]
                    coords[-2]=(base+85,yy-sg*(12+fall(v,.11)*6),zz)
                    coords[-1]=(base+90,yy-sg*30,zz)
                else:
                    # The central springs bear against the foam. Turn the
                    # skirt up into the pan and expose the springs below.
                    coords=[(xx,yy+sg,zz-14),(xx,yy-sg*10,start-78),
                        (xx,yy-sg*19,start-92),(xx,yy-sg*31,start-110),
                        (xx,yy-sg*38,start-115),(xx,yy-sg*55,start-118)]
            if n=='Rear No.2 seat':
                # The tumbling third-row cushions have a shallower profile.
                if back:
                    coords=[(x0-min(30,max(0,(x0-base-26)*.375)),y_,z_) for x0,y_,z_ in coords]
                else:
                    coords=[(x0,y_,z_+max(0,start-z_-44)*.36) for x0,y_,z_ in coords]
            corners.extend(coords if sg==1 else coords[::-1])
        rings.append([*row,*corners])
    # Roll the leading edge and back crown around the foam instead of
    # spanning a curved edge with one large, non-planar tessellated n-gon.
    def finish(ring,top):
        q=np.array(ring)
        if top:
            a=x+tilt*h+54
            for u,d in ((.78,6),(.58,10),(.31,12),(.04,12.5)):
                r=q.copy()
                r[:,0]=a+(r[:,0]-a)*u
                r[:,1]=y0+(r[:,1]-y0)*(.96+.04*u)
                r[:,2]+=d-1.5*((r[:,1]-y0)/w)**2
                yield r
        else:
            a=start-83
            for u,d in ((.86,6),(.66,10),(.32,13),(.06,14)):
                r=q.copy()
                r[:,2]=a+(r[:,2]-a)*u
                r[:,1]=y0+(r[:,1]-y0)*(.969+.031*u)
                r[:,0]-=d+8*(1-u)*(1-((r[:,1]-y0)/w)**2)
                yield r
    if back: rings.extend(list(finish(rings[-1],True)))
    else: rings[:0]=list(finish(rings[0],False))[::-1]
    loft('sculpted seatback' if back else 'sculpted base',rings,LEATHER,G,sharp=56)
    if front and back:
        valance(x,y0,start)
    if center and back:
        # The four small sewn-on symbols follow the foam surface.
        from lc_row2 import markers
        markers(shell,y0,w,start,h)
        # Route the centre shoulder belt over the actual rolled bolsters.
        with part('Rear No.1 seat center belt','Seat belt','estimated',55,'integrated in seatback','',(0,0,1),'Rear No.1 seat back L'):
            from lc_cabin import BELT, PILL
            belt=[]
            for v in np.linspace(.04,.97,31):
                row=shell(U,v)
                fy=147-14*v**3
                x0=min(q[0] for q in row if abs(q[1]-fy)<31)-5
                belt.append((x0,fy,start+h*v))
            end=belt[-1]
            belt.extend([(end[0]+5,133,start+h+3),(end[0]+22,133,start+h+13),(end[0]+54,133,start+h+16)])
            loft('webbing',[[(xs+dx,ys+dy,zs) for dy,dx in ((-22,-1),(22,-1),(22,1),(-22,1))] for xs,ys,zs in belt], BELT,G)
            x0,y1,z=belt[-1]
            box('guide',(x0-28,y1-28,z-12),(x0+6,y1+28,z+4),PILL,G,4)
            x0,y1,z=belt[4]
            box('tongue',(x0-4,y1-27,z-6),(x0+1,y1+27,z+7),CLIP,G,1.6)
            box('tang',(x0-3,y1-10,z+6),(x0,y1+10,z+23),SATIN,G,1)
    for e in seams:
        # The lining in the armrest recess is plain. Piping on its
        # back would run between the mounting plate and the seat frame.
        if center and back and e<125:continue
        t=(e-y0)/w
        tube('panel piping',shell(t,V)+np.array((-.66,0,0) if back else (0,0,.66)),.88,WELT,G,6)
    for v in cuts:
        for i in range(len(spans)):
            low,high=[(e-y0)/w for e in seams[i*2:i*2+2]]
            if center and i==0 and back: continue
            u=U[(U>=low-.0001)&(U<=high+.0001)]
            tube('stitched panel',shell(u,v)+np.array((-.6,0,0) if back else (0,0,.6)),.76,WELT,G,5)
    for sg in (1,-1):
        uv=sg*(1-9/w)
        p=shell(uv,V)
        shift=np.array([-.25,0,0] if back else [0,0,.25])
        tube('edge welt',p+shift,1,WELT,G,6)
        if front and not back:
            q=shell(float(sg),V)
            strip=q+np.array([0,-sg*.15,-17])
            tube('rolled side piping',strip,1.46,WELT,G,8,transport=True)
            tube('cushion side seam',strip+np.array([0,sg*.05,-4]),.67,THREAD,G,6,transport=True)
        if front:
            # Use a single low-profile row of interrupted saddle stitching.
            verts=[]; fs=[]
            def stitch(a,b):
                off=np.array([0,.56,0])
                ix=len(verts); verts.extend([a-off,a+off,b+off,b-off]);fs.append((ix,ix+1,ix+2,ix+3))
            pts=shell(uv-sg*4.6/w,np.linspace(.04,.96,160))+shift*3
            for a,b in zip(pts[::2],pts[1::2]): stitch(a,b)
            mesh('double stitch',verts,fs,THREAD,G,0)

def rest_piping(x,y,z,width,height,tilt):
    for s in (-1,1):
        pts=[]
        for t in np.linspace(0,math.tau,49):
            a,b=math.cos(t),math.sin(t)
            r=(abs(a)**3.4+abs(b)**3.4)**(-1/3.4)
            zz=(height/2)*(1+.952*b*r)
            pts.append((x+47+51.7*a*r+zz*tilt,y+s*(width-12),z+zz))
        tube('headrest welt',pts,1.16,WELT,G,6)


def back_board(x,y,z,t,bead,cord):
    """Front seatback pocket board. The two upper claws and two lower
    hooks belong to the rigid panel (RM0000019Z7000X, step 2). The
    leather valance under it stays with the cover, see steps 11 and 13.
    Width, roll and pocket proportions are estimated from rear-cabin views.
    """
    from lc_lib import fillet
    def pt(v,h,d):
        return x+t*h+d,y+v,z+h
    # A formed panel with its own inner skin. The curved return follows
    # the rear shoulders of the foam. A raised brow spans the top.
    path=[]
    for side,low,high,d,brow in (
            (27,22,66,123,0), (17,14,50,124,3),
            (10,7,35,125,11), (5,3,23,121,19),
            (2,1,13,114,20), (0,0,7,103,18),
            (0,1,3,94,12), (.7,2,0,87.2,4),
            (3.4,4,3,87.2,4), (3,4,6,94,12),
            (3,3,10,103,18), (5,4,16,114,20),
            (8,6,26,118,19), (13,10,38,122,11),
            (20,17,51,121,3), (27,22,66,119.8,0)):
        bottom,top=-6+low,450-high
        wide,narrow=222-side,204-side
        edge=fillet([(-wide,bottom),(wide,bottom),(narrow,top),(-narrow,top)],
                    [max(9,24-side)]*2+[max(12,33-side)]*2,7)
        ring=[]
        dense=[]
        for j,(v,h) in enumerate(edge):
            dense.append((v,h))
            u,k=edge[(j+1)%len(edge)]
            stops=[35,53,85,114,173,262,321]
            for a in stops if k>h else reversed(stops):
                if min(h,k)<a<max(h,k):
                    dense.append((v+(u-v)*(a-h)/(k-h),a))
        for v,h in dense:
            # Turn the lower lip over the fabric, leaving space for the
            # recliner shaft. Only the back of the panel touches the pad.
            foot=1-smooth(38,106,h)
            offset=d+brow*smooth(top-33,top,h)+foot*.685*(125-d)
            ring.append(pt(v,h,offset))
        path.append(ring)
    loft('formed seatback board',path,DASH,G,sharp=48)
    # Top claws seat in shallow pedestals. The lower hooks point down.
    for v in (-142,142):
        for side in (-1,1):
            tube('upper claw',[pt(v+side*6,358,104),pt(v+side*6,358,91),
                pt(v+side*8,358,82),pt(v+side*2.8,358,75)],2.7,CLIP,G,9)
        for name,h,w,d in (('retainer shelf',358,13,98),('lower land',78,15,102)):
            loft(name,[[pt(v+a,h+b,o) for a,b in
                    ((-w,-6),(-w+2,-8),(w-2,-8),(w,-6),(w,6),(w-2,8),(-w+2,8),(-w,6))]
                    for o in (d,120.4)],DASH,G,sharp=34)
        tube('lower hook',[pt(v,78,110),pt(v,78,83),pt(v,73,79),
                           pt(v,56,81)],4.2,CLIP,G,9,transport=True)
    # Wide U-shaped pocket. Cut each diagonal at the rim so the ends of
    # the woven cord really terminate there, even at the lower corners.
    lo,hi=31,264
    rim=fillet([(-173,hi),(-183,lo),(183,lo),(173,hi)],[0,21,21,0],8)
    tube('pocket binding',[pt(v,h,126.5) for v,h in rim],6.8,bead,G,10,transport=True)
    tube('binding shadow',[pt(v,h,129) for v,h in rim],4.3,WELT,G,9,transport=True)
    def sag(v):return hi-7.2*(1-(v/173)**2)
    cord_top=[(v,sag(v)) for v in np.linspace(-173,173,17)]
    tube('elastic top',[pt(v,h,131) for v,h in cord_top],3.1,cord,G,9)
    polygon=np.vstack([rim,np.array(cord_top[-2::-1])])
    for k in (-1,1):
        for c in np.arange(-436,436,33.5):
            # Lateral spacing is measured at fixed height.
            D=polygon[:,0]-k*1.19*(polygon[:,1]-lo)-c
            hits=[]
            for j in np.flatnonzero((D[1:]<0)!=(D[:-1]<0)):
                hits.append(polygon[j]+(polygon[j+1]-polygon[j])*D[j]/(D[j]-D[j+1]))
            if len(hits)!=2: continue
            seg=max(2,round(np.linalg.norm(hits[1]-hits[0])/18))
            ctr=[pt(v,h,130.5+1.1*k+3*math.sin(math.pi*u))
                 for (v,h),u in zip(np.linspace(*hits,seg+1),np.linspace(0,1,seg+1))]
            tube('woven cord',ctr,1.42,cord,G,6,transport=True)

def valance(x,y,z):
    """Draped lower back cover. Its upper end tucks under the pocket
    board. The hem turns forward below the rear of the cushion pan.
    Seat motion flexes only the material below the pad in the viewer.
    """
    # Height, longitudinal offset, half width, side return, gathered seam.
    profile=[(-3,100,178,5,0),(-16,100.5,178,6,.05),(-32,100,178,7,.1),
             (-53,97,178,9,.15),(-72,93,178,10,.3),(-93,89,180,12,.5),
             (-118,84,183,13,.75),(-139,82,185,11,.86),(-164,79,184,10,1),
             (-175,77.5,181,9,1),(-181,74,178,7,1),(-186,67,173,6,.8),
             (-188,59,170,4,.4),(-188,51,167,2,0)]
    def point(u,h,d,w,r,a):
        waves=.8*math.sin(9*u)+1.2*math.sin(15*u+1.2)+.55*math.sin(24*u)
        inboard=-1 if y>0 else 1
        tuck=9.3*smooth(-58,-23,h)*max(0,inboard*u)**3
        return (x+d-r*u**8+a*waves,y+w*u+tuck*inboard,z+h+.5*a*waves)
    strips=[]
    for row in profile:
        front=[point(q,*row) for q in np.linspace(-1,1,41)]
        q=smooth(-175,-188,row[0])*math.pi/2
        strips.append(front+[(a-2.1*math.cos(q),b,c+2.1*math.sin(q)) for a,b,c in reversed(front)])
    loft('lower seatback apron',strips,SIDES,G,sharp=48)
    for q in (-.992,.992):
        tube('apron binding',[point(q,*r) for r in profile],1.7,SIDES,G,8,transport=True)
    for j,rad,mt in ((7,.65,THREAD),(9,1.5,WELT)):
        tube('folded hem',[point(q,*profile[j]) for q in np.linspace(-.99,.99,53)],rad,mt,G,7)

def seat_hardware(s,side,fl):
    """Parts common to the two production periods (no inferred SRS wiring)."""
    with part('Front seat track covers '+side,'Front seat','estimated',40,'retaining claws','',(0,0,1)):
        # Open underside with a returned edge. Leave the jack screw,
        # runner, mounting foot and slider exposed under each cover.
        for y in (181*s,566*s):
            for x,sg in ((1290,-1),(1830,1)):
                rings=[]
                for u,h in ((-57,75),(-51,76),(-15,72),(-1,69),(7,65),(19,49),(31,25),(31.8,20)):
                    sect=[(-31,3),(-31,h-7),(-27,h-2),(-20,h),(20,h),(27,h-2),(31,h-7),(31,3),
                          (28.5,3),(28.5,h-8),(26,h-4),(19,h-2.4),(-19,h-2.4),(-26,h-4),(-28.5,h-8),(-28.5,3)]
                    rings.append([(x+sg*u,y+v,fl+w) for v,w in sect])
                loft('rail shroud',rings,DASH,G,sharp=43)
                loft('nose',[[(x+sg*u,y+v,fl+w) for v,w in
                         ((-31,3),(-31,13),(-26,18),(-18,20),(18,20),(26,18),(31,13),(31,3))]
                         for u in (31,33)],DASH,G,sharp=45)
                for side_y in (-1,1):
                    a,b=sorted((y+side_y*26.4,y+side_y*29))
                    box('snap tab',(x-sg*15-7,a,fl+21),(x-sg*15+7,b,fl+32),DASH,G,.7)

def buckle(c,axis=(0,0,1)):
    x,y,z=c
    # Short webbing stalk is covered by flexible vinyl.
    tube('boot',[(x+32,y,z-84),(x+20,y,z-38),(x+8,y,z-11)],9,CLIP,G,10,False,(.72,1.45))
    def pt(a,b,t):return (x+a-.4*t,y+b,z+t)
    loft('buckle',[[pt(a,b,t) for a,b in ((-17,-8),(-14,-11),(14,-11),(17,-8),(17,8),(14,11),(-14,11),(-17,8))] for t in (-27,15,19)],DASH,G)
    loft('release',[[pt(a,b,t) for a,b in ((-14,-6),(13,-6),(13,6),(-14,6))] for t in (18,22)],BUTTON,G)
    loft('slot',[[pt(a,b,t) for a,b in ((-12,-10),(12,-10),(12,-7),(-12,-7))] for t in (18,19.5)],BLACK,G)
