"""B-post, outboard belts and cargo opening trim. US 2006, before Jan 2006.

Topology and service separations from RM000001B22001X, 8ZV002X,
8ZX001X and CM4000X. The panel sections are fitted to the model's
apertures. These are not crash engineering dimensions. The SRS units
are shown externally only. BodyL-P2 and SRS-BE identify their plugs.
"""
import numpy as np
from lc_lib import part, box, lathe, lathe_x, lathe_v, tube, pipe, bolt, loft, fillet, curve
from lc_mat import mat, DARK, STEEL, SATIN, CHROME
from lc_srs import ALLOY, CASE, LOCK, CLIP

G='Cabin'
A='Seat belt'
SHADE=mat('Garnish joints',(78,65,56),0,.8)
LINER=mat('Restraint hardware',(119,107,92),0,.73)
EDGE=mat('Webbing selvage',(129,112,92),0,.93)
# Height, center, lateral position of the inner face, half width,
# front lip return, rear lip return. Narrower at the beltline.
SECTIONS=np.array([
 [610,1733,722,45,78,68],[642,1734,723,45,77,66],
 [717,1738,733,46,67,55],[785,1742,734,47,34,57],
 [818,1744,738,54,18,54],[867,1746,742,54,14,50],
 [944,1747,743,53,13,49],[992,1747,744,51,13,48],
 [1050,1747,749,49,51,43],[1110,1745,748,45,40,43],
 [1180,1747,727,43,24,31],[1230,1749,720,43,22,23],
 [1290,1753,709,43,23,23],[1340,1757,696,43,23,23],
 [1400,1764,680,43,23,23],[1450,1771,665,43,23,23],
 [1500,1778,649,43,23,23],[1550,1786,634,42,23,23],
 [1580,1790,624,42,23,23],[1620,1795,611,44,23,23],
 [1660,1797,596,52,22,23],[1683,1796,588,62,22,25]],float)

def face(z):
    return [float(np.interp(z,SECTIONS[:,0],v)) for v in SECTIONS.T[1:]]

def panel(lo,hi,mat,slot=0):
    """Wrapped U section with a real cutout for the shoulder slider or feed."""
    H=[lo,*SECTIONS[(SECTIONS[:,0]>lo)&(SECTIONS[:,0]<hi),0],hi]
    for sg in (-1,1):
        rings=[]
        for z in H:
            x,y,w,f,r=face(z)
            d=f if sg<0 else r
            p=[(slot,0),(w-13,.65),(w-8,1.5),(w-4,3.9),(w-2,7),
               (w-1,10),(w,d),(w-2.2,d),(w-3.2,10.6),(w-4,8),
               (w-6,5.3),(w-9,3.6),(w-13,2.9),(slot,2.2)]
            rings.append([(x+sg*a,y+b,z) for a,b in p])
        loft('moulding',rings,mat,G,mirror=True,sharp=48)

def trim(pill):
    both='Front door scuff plate; Front door opening trim (seal); Rear door scuff plate; Rear door opening trim (seal)'
    with part('Center pillar lower cover','Trim','estimated',28,out=(0,-1,0),move=both):
        # The release claw is on the edge nearest the front opening.
        # Four webs around the lap-boss opening.
        for x,w in ((1713,22),(1753,30)):
            box('infill',(x-w/2,721,632),(x+w/2,726,710),pill,G,2,True)
        for z,h in ((638,13),(687,47)):
            box('infill',(1722,721,z-h/2),(1739,726,z+h/2),pill,G,1,True)
        for x in (1706,1759):
            box('claw',(x,725,674),(x+3,735,690),LINER,G,1,True)
            box('barb',(x-2,732,674),(x+3,736,690),LINER,G,.8,True)
        box('claw notch',(1704,720.7,685),(1707,722,695),SHADE,G,.6,True)
        box('radiused upper lip',(1707,721,706),(1764,729,711),pill,G,2,True)
    with part('Center pillar garnish, lower','Trim','estimated',25,out=(0,-1,0),move='Center pillar lower cover'):
        panel(631,738,pill,31.5)
        panel(738,1180,pill)
        for z in (825,1098):
            x,y,*_=face(z)
            for s in (-1,1):
                box('visor clip',(x+24*s-4,y+2,z-5),(x+24*s+4,y+18,z+5),LINER,G,1,True)
    with part('Center pillar garnish, upper','Trim','estimated',25,out=(0,-1,0),
              move='Center pillar garnish, lower; Front seat outer belt'):
        panel(1181,1418,pill)
        panel(1418,1582,pill,17)
        panel(1582,1683,pill)
        for sg in (-1,1):
            pipe('guide bead',[(face(z)[0]+sg*17,face(z)[1]+.8,z)
                        for z in range(1418,1583,12)],1.1,LINER,G,8,True)
    with part('Seat belt shoulder adjuster',A,'estimated',37,out=(0,-1,0),move='Center pillar garnish, upper'):
        # Front and rear adjusters share PNC 73200A but have different part numbers.
        H=[1364,1373,1400,1450,1500,1550,1580,1618,1627]
        frames=[]
        for z in H:
            x,y,*_=face(z)
            w=12 if z in (H[0],H[-1]) else 20
            frames.append([(x+a,y+b,z) for a,b in
                           [(-w,29),(-w+2,29),(-w+2,43),(w-2,43),(w-2,29),(w,29),(w,46),(-w,46)]])
        loft('rolled adjuster channel',frames,ALLOY,G,mirror=True)
        for z in (1383,1608):
            x,y,*_=face(z)
            lathe('mount',[(5.8,41),(14,41),(14,43),(5.8,43),(5.8,41)],SATIN,(x,y,z),G,20,True)
            bolt((x,y+41,z),11,'y',-1,G,STEEL,'rail bolt',True)
        for z in np.arange(1428,1579,30):
            x,y,*_=face(z)
            for k in (-1,1):
                box('index',(x+13*k-2,y+38,z-4),(x+13*k+2,y+44,z+4),DARK,G,.7,True)
        slide=[]
        for z in [1414,1450,1500,1550,1586]:
            x,y,*_=face(z)
            slide.append([(x+a,y+b,z) for a,b in [(-19,3),(19,3),(19,6),(-19,6)]])
        loft('slider',slide,pill,G,mirror=True)
        x,y,*_=face(1500)
        box('carrier',(x-14,y+4,1484),(x+14,y+37,1519),CASE,G,3,True)
        box('latch',(x-10,y+3,1514),(x+11,y+21,1538),CASE,G,3,True)
        box('button',(x-9,y-23,1518),(x+11,y+6,1536),pill,G,4,True)
        for z in (1523,1526,1529):
            box('grip',(x-6,y-23.6,z),(x+7,y-22,z+1),LINER,G,.4,True)
    with part('Center assist grip','Trim','estimated',38,out=(0,-1,0),move='Seat belt shoulder adjuster'):
        # GY curtain version captured behind the adjuster. The curved grip
        # reaches diagonally from the post to the roof, above the rear door.
        p=[(1819,638,1541),(1831,636,1543),(1848,627,1551),(1873,621,1570),
           (1909,606,1605),(1932,599,1635),(1937,597,1652),(1936,594,1664),(1936,590,1671)]
        tube('grip',curve(p,6),14.9,pill,G,16,True,(1,.84),(0,1,0),True)
        box('pillar pad',(1817,625,1524),(1832,650,1559),pill,G,6,True)
        box('header pad',(1918,577,1663),(1952,607,1678),pill,G,6,True)
        loft('anchor tail',[[ (a,y,z) for y,z in p] for a,p in [
            (1803,[(650,1538),(678,1542),(678,1564),(647,1560)]),
            (1816,[(638,1533),(651,1533),(651,1552),(632,1552)]),
            (1823,[(637,1531),(647,1531),(647,1552),(635,1552)])]],pill,G,mirror=True)

def reel():
    # One sealed assembly, left-hand reference 73220-60323-B1.
    box('backing plate',(1705,822,665),(1755,828,789),ALLOY,G,3,True)
    for x in (1702,1751):
        box('cheek',(x,772,702),(x+3.5,827,770),ALLOY,G,1.5,True)
    lathe_x('drum',(1730,798,736),[(.2,-26),(26,-26),(26,-24.5),(23.5,-24.5),
            (23.5,22.5),(26,22.5),(26,24),(.2,24)],CASE,G,22,True)
    lathe_x('reel housing',(1730,798,736),[(.2,23),(25,23),(23,24),(18,25),(.2,25)],ALLOY,G,20,True)
    lathe_x('reel wrap',(1730,798,736),[(22,-23),(24,-23),(24,22),(22,22)],EDGE,G,22,True)
    box('fairlead',(1702,767,707),(1756,776,716),CASE,G,3.5,True)
    box('spring cover',(1702,779,709),(1706,817,762),CASE,G,3,True)
    box('sealed pretensioner',(1702,778,675),(1716,816,708),ALLOY,G,4,True)
    lathe('connector boss',[(.2,0),(12,0),(12,4),(10,7),(.2,7)],DARK,(1714,778,694),G,18,True)
    box('socket',(1705,776,686),(1723,788,702),LOCK,G,2,True)
    box('lower bracket',(1717,784,641),(1743,827,678),ALLOY,G,3,True)
    box('upper bracket',(1716,821,772),(1744,826,817),ALLOY,G,3,True)
    bolt((1730,821,804),6,'y',-1,G,STEEL,'upper',True)
    bolt((1730,784,654),11,'y',-1,G,STEEL,'lower',True)

def terminals(name):
    if name not in ('Floor No.1 wire','Floor No.2 wire'):return
    s=1 if name.startswith('Floor No.1') else -1
    def put(n,x,y,z,w,d,h,m):
        box(n,(x-w/2,s*y-d/2,z-h/2),(x+w/2,s*y+d/2,z+h/2),m,G,1.2)
    put('two-way squib plug',1714,772,694,18,10,16,LOCK)
    put('retaining latch',1714,766,695,12,3,13,CLIP)
    put('sensor plug',1730,840,663,16,13,9,LOCK)
    put('secondary latch',1730,834,663,8,3,6,CLIP)

def webbing(points,cloth):
    # Resample both selvages and the panels from the same centreline.
    # Preserve the small bend around the upper guide even in close-up.
    p=curve(points,2.8)
    u=np.array([1.,0.,0.])
    n=np.cross(np.gradient(p,axis=0),u)
    n/=np.linalg.norm(n,axis=1)[:,None]
    for a,b,r,m in [(-23,-21.1,.86,EDGE),(-21.1,21.1,.64,cloth),(21.1,23,.86,EDGE)]:
        loft('woven band',np.stack([p+a*u-r*n,p+b*u-r*n,p+b*u+r*n,p+a*u+r*n],axis=1),m,G,mirror=True)

def belts(pill,cloth):
    with part('Seat belt shoulder cover',A,'estimated',35,out=(0,-1,0)):
        x,y,*_=face(1500)
        outer=fillet(np.array([(-30,-17),(-23,8),(-14,15),(0,17),(14,15),(23,8),(30,-17)]),6,4)
        loft('cap',[[(x+a*s,y+d,1500+b*s) for a,b in outer] for s,d in
             [(.08,-34.9),(.74,-34),(.94,-31),(.96,-23),(1,-23),(1,-31),(.97,-36),(.9,-39),(.74,-40),(.48,-41)]],pill,G,mirror=True,sharp=50)
    with part('Seat belt lap anchor cover',A,'estimated',38,out=(0,-1,0)):
        box('cover',(1712,685,629),(1748,699,665),pill,G,6,True)
        for k in (1713,1744):
            box('clip',(k,697,648),(k+3,709,656),LINER,G,1,True)
    with part('Front seat outer belt',A,'estimated',40,out=(0,-1,0),
              move='Center pillar garnish, lower; Seat belt shoulder cover; Seat belt lap anchor cover'):
        reel()
        # The lower attachment and reel remain part of the outer belt.
        # Two visible lengths meet at the guide. The webbing is separate
        # from the pillar at its full width, with a rolled woven edge.
        x,y,*_=face(1500)
        p=[(1730,774,736),(1730,771,725),(1731,747,722),(1732,724,723),
           (1733,717,741),(1738,709,885),(1745,697,1100),(1758,681,1260),
           (1771,653,1410),(x,634,1465),(x,632,1470),(x,627,1472),
           (x,622,1468),(1770,626,1440),(1754,655,1260),(1742,673,1093),
           (1733,690,846),(1730,706,683)]
        webbing(p,cloth)
        # Enclosed guide, pivot, stop and sliding latch plate.
        lathe('shoulder pivot',[(1,-27),(12,-27),(14,-21),(13,6),(.1,8)],ALLOY,(x,y,1500),G,24,True)
        bolt((x,y-23,1500),11,'y',-1,G,STEEL,'shoulder',True)
        for s in (-1,1):
            pipe('shoulder loop',[(x+12*s,629,1502),(x+26*s,625,1480),
                 (x+31*s,626,1472),(x+30*s,630,1465),(x+24*s,630,1461)],4.6,LINER,G,10,True,4)
        box('guide crossbar',(x-29,624,1458),(x+29,633,1467),LINER,G,4,True)
        x=1742
        for d in (-1,1):
            box('tongue guide',(x-30,673+7*d-3,1093),(x+30,673+7*d+3,1103),LINER,G,2,True)
            box('guide end',(x+26*d-4,665,1094),(x+26*d+4,681,1103),LINER,G,2,True)
            box('tab edge',(x+10*d-4,661,1056),(x+10*d+4,664,1096),CHROME,G,1,True)
        for z,h in [(1052,9),(1076,17)]:
            box('latch plate',(x-14,661,z),(x+14,664,z+h),CHROME,G,1.3,True)
        lathe('stop',[(.1,-3),(4,-3),(5,-2),(5,2),(3,3),(.1,3)],LINER,(1742,674,1087),G,14,True)
        for s in (-1,1):
            pipe('lap guide',[(1730+26*s,706,685),(1730+26*s,709,676),
                 (1730+13*s,711,664),(1730+9*s,713,653)],3,ALLOY,G,10,True,4)
        box('lap slot',(1703,704,678),(1757,711,685),ALLOY,G,2.5,True)
        box('anchor',(1716,708,638),(1744,714,669),ALLOY,G,3,True)
        lathe('lap boss',[(.2,0),(6,0),(6,71),(.2,71)],ALLOY,(1730,714,654),G,16,True)
        bolt((1730,708,654),11,'y',-1,G,STEEL,'anchor',True)

def threshold(z,plastic):
    with part('Tail gate scuff plate','Cargo','estimated',30,out=(0,0,1)):
        import lc_gate_trim
        # The rear set plate has a fixed strip and a separate folding leaf.
        plastic=lc_gate_trim.SILL
        edge=[(3768,.65),(3769,3.7),(3772,5),(3791.7,5),(3792.3,3.5),
              (3793.6,1.5),(3796,.1),(3798.7,-1.1),(3801,-6.8),
              (3797,-6.8),(3796,-3.5),(3790.2,1.9),(3773,2),(3770,.65)]
        # Shallow end returns clear the inner stamping throughout the
        # swing. The end screws remain on top, beyond the leaf hinges.
        rows=[]
        for y in (-590,-584,-565,-540,-500,-470,-320,0,320,470,500,540,565,584,590):
            relief=np.interp(abs(y),[470,500,540,565,590],[0,.35,.8,1,1])
            rows.append([(x-.80*max(0,x-3790)*relief,y,
                          z+h+.89*max(0,4.25-h)*relief) for x,h in edge])
        loft('sill',rows,plastic,G)
        for x in (3774,3778,3782,3786,3790):
            for i in range(4):
                y0=(-564,-278,10,298)[i]
                y1=(-298,-10,278,564)[i]
                box('rib',(x-1,y0,z+4.7),(x+1,y1,z+6.3),plastic,G,.72)
        for y in (-574,-288,0,288,574):
            lathe_v('well',(3786,y,z+4.9),[(5,0),(6.5,0),(7.3,1.1),(7.3,1.9),(6.7,2.3),(6,2.3),(5,0)],DARK,G,20)
            lathe_v('screw',(3786,y,z+4.9),[(.2,0),(5.4,0),(5.2,1),(4.7,1.5),(.2,1.5)],ALLOY,G,20)
            for a,b in ((.67,3.1),(3.1,.67)):
                box('recess',(3786-a,y-b,z+6.2),(3786+a,y+b,z+6.53),DARK,G,.09)

        lc_gate_trim.bridge(z)

def hatch(pill,hp):
    with part('Hatch assist grip','Hatch','estimated',34,out=(-1,0,0)):
        y0=-373
        p=[hp(y0+n,1075-d,a) for a,n,d in [(84,-78,0),(94,-74,3),(111,-63,8),
            (116,-53,11),(118,-37,11),(118,37,11),(116,53,11),(111,63,8),
            (94,74,3),(84,78,0)]]
        tube('handle',curve(p,5),12.4,pill,'Openings',16,False,(1.08,.76),(0,0,1),True)
        for y in (y0-82,y0+82):
            x,_,z=hp(y,1075,81)
            box('mount',(x-21,y-17,z-16),(x+1,y+17,z+16),pill,'Openings',6)
            bolt((x-15,y,z),5,'x',-1,'Openings',ALLOY)
            lathe_x('seal',(x,y,z),[(.1,-21.6),(11,-21.6),(11,-20),(.1,-20)],SHADE,'Openings',20)
            lathe_x('cap',(x,y,z),[(.1,-24),(8,-23.5),(10,-22.5),(10,-21.5),(.1,-21.5)],pill,'Openings',20)
