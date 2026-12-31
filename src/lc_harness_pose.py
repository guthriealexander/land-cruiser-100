"""Place the movable ends of the harness graph in installed vehicle space.

The source guides and original terminal designs stay in their own datum.
Blender's jacket sweep, its clearance checks and the viewer use path() to
apply the installation once. Dimensions and slack remain illustrative.
"""
import numpy as np
from lc_powertrain import ENGINE, TRANS, TRANSFER, EXHAUST_FRONT, EXHAUST_REAR, ramp

# Device-side terminals made separately from the swept branches move with
# their devices. A body-side exception or an already installed wire sweep
# bears a wire_x override until lc_lib.fuse joins it to the rest of its PID.
MIXED = {'Engine wire': ENGINE, 'Engine No.2 wire': ENGINE,
         'Alternator wire': ENGINE, 'Positive battery cable': 0,
         'Transmission wire': TRANS, 'Transfer wire': TRANSFER}

ENGINE_NODES = """
    HR0 HL0 RR LR RF LF VC LCam Lcomp LOil ED EO EN ECT cmp ckp ops
    vsv noi noi5 ECin ECout EC1 EC2 STA k1 k2 ALT AG1 AG2 STB THR CMC
    ocl vtl ocr vtr as2 as1 acv Vsplit Vctrl aps aiv aip
""".split() + [prefix+str(i) for prefix in ('bank','coil','inj') for i in range(1,9)]

# EB plugs are above the A750F and EC plugs are in the valley. ED2
# (guide key ED1), EE2, the fusible links, ECU and grommets stay on body.
DX = dict.fromkeys(ENGINE_NODES, ENGINE)
DX.update(dict.fromkeys('EBin EBout EB1 EB2 EB3 ETP ETV NSW SPP E1P NTP TH1'.split(), TRANS))
DX.update(dict.fromkeys('ETD LKI TH2 TH3 SWL SWN LKM VSS'.split(), TRANSFER))
DX.update(o11=EXHAUST_FRONT, o21=EXHAUST_FRONT, o12=EXHAUST_REAR, o22=EXHAUST_REAR)

def point(node, p):
    return (p[0]+DX.get(node,0),p[1],p[2])

def places(nodes):
    return {k:[round(float(v),3) for v in point(k,p)] for k,p in nodes.items()}

def viewer_places(wiring):
    """Legacy page exports need the same door markers as sync_wires."""
    nodes=places(wiring.N)
    segments=[[a,b,r,p] for (_,r,a,_,b),p in zip(wiring.SEG,wiring.paths())]
    wiring.locks68.overlay(nodes,segments)
    return nodes

def distance(q):
    return np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]

def between(points,start,end,lo,hi,station=None):
    """Blend the free span by distance, leaving both end fittings rigid."""
    q=np.array(points,float)
    d=distance(q) if station is None else station
    if hi<=lo:raise ValueError('No free length between terminal fittings')
    q[:,0]+=start+(end-start)*ramp((d-lo)/(hi-lo))
    return q

def starter_cable():
    # Resample after shifting the control points. Keep the battery eye
    # fixed, and preserve the whole bend into the starter's S2 sleeve.
    from lc_bay_detail import BPLUS
    from lc_lib import curve
    return curve(between(BPLUS[:-1],0,ENGINE,110,440),16)

def path(a,b,points):
    """An installed centerline, in mm. Never overwrite the source guide."""
    start,end=DX.get(a,0),DX.get(b,0)
    if start==end:
        if not start:return points
        return (np.asarray(points,float)+[start,0,0]).tolist()
    if (a,b)==('BPOS','STB'):
        from lc_bay_detail import FEED,BPLUS
        return np.vstack((FEED,starter_cable(),point(b,BPLUS[-1]))).tolist()

    # Free spans between different stations. Leave the cross-shroud
    # alternator run on the radiator until its turn at the RH corner.
    q=np.asarray(points,float)
    if b in ('o12','o22'):
        # Preserve the transverse leg at the gearbox and the vertical
        # leg at the exhaust. Only the intervening fore-aft run shortens.
        return between(q,start,end,q[0,0]+6,q[-1,0]-7,q[:,0]).tolist()
    d=distance(q)
    if (a,b)==('ALF','ALT'):
        lo=d[np.argmin(np.linalg.norm(q-[-456.1,-295.5,938.9],axis=1))]
        hi=d[-1]-175
    elif (a,b)==('ED1','ECin'):
        lo,hi=55,290
    elif (a,b)==('EG','HR0'):
        lo,hi=155,d[-1]-25
    else:
        lo,hi=24,d[-1]-31
    return between(q,start,end,lo,hi,d).tolist()
