"""Centre lines shared by installed exhaust, probes and flow drawings.

Frame drop at AHC N comes from lc_points. The service assemblies are
those in RM0000018YD000X. Curves, position along the frame and sizes
are approximate. mm in the same frame as the engine until installed().
"""
from lc_points import drop
import numpy as np

HT=456.0
START=600
END=864
PORT=(222,272,636)
FRONT=[(222,272,619),(222,272,598),(231,273,571),(257,275,546),
       (295,282,530),(337,285,521),(431,286,477),(511,286,459),
       (555,286,457),(START,286,HT)]
RH=[(884,-286,458),(960,-287,460),(1060,-292,450),(1180,-305,428),
       (1300,-326,397),(1340,-335,388)]
LEFT=[(884,286,458),(960,284,460),(1060,240,450),
      (1180,60,432),(1270,-150,418),(1310,-237,401)]
JOIN=[(1345,-327,388),(1400,-352,380),(1480,-362,384),(1556,-362,404)]
TAIL=[(2184,-362,426),(2330,-376,448),(2480,-388,480),(2600,-386,500),
      (2700,-368,576),(2790,-361,600),(2890,-362,588),(2950,-374,542),
      (3010,-396,514),(3080,-431,501),(3128,-463,469),
      (3220,-488,442),(3455,-496,424),(3720,-505,403),
      (3780,-515,369),(3935,-534,337)]
def delta(x):
    f=np.clip((x-371)/229,0.,1.)
    return drop(x)*f*f*(3-2*f)
def installed(p):
    x,y,z=p
    from lc_powertrain import exhaust
    return [float(x+exhaust(x)),float(y),float(z-delta(x))]
def points():
    def low(points):
        return [[round(v) for v in installed(p)] for p in points]
    a={}
    for loc,s,tail in [('left',1,LEFT),('right',-1,RH)]:
        a[loc+', before']=low([(x,s*y,z) for x,y,z in [
            (-180-10.5*s,307,746),(-82-10.5*s,305,743),(129-10.5*s,304,743),
            (165,284,742),(184,285,735),(201,286,722),
            (219,280,687),PORT,*FRONT,(START+40,286,HT)]])
        a[loc+', after']=low([(START+40,s*286,HT),(END,s*286,HT),*tail,JOIN[0]])
    a['join']=low(JOIN)
    # NCF147E p. 81. The normal path crosses through the two banks
    # of slots. The bypass returns forward through the upper duct
    # and the open flap, then rejoins the lower outlet.
    a['main']=low([(1556,-362,404),(1850,-362,414),(1889,-362,416),
       (1889,-355,395),(1889,-355,385),(1889,-362,364),(2048,-362,370),
       (2072,-362,373),(2087,-362,382),(2115,-362,410),(2127,-362,418),
       (2141,-362,424),(2164,-362,426),(2195,-362,426)])
    a['bypass']=low([(1889,-362,416),(2062,-362,422),(2075,-362,426),
       (2081,-362,440),(2070,-362,465),(2052,-362,473),(2012,-362,472),
       (1742,-362,463),(1728,-362,461),(1716,-372,450),(1700,-396,437),
       (1698,-403,406),(1700,-396,377),(1719,-375,360),(1779,-362,360),
       (1889,-362,364)])
    a['tail']=low([(2195,-362,426),(2236,-362,426),(2289,-366,434),*TAIL[1:-5],
        (3171,-486,446),*TAIL[-5:]])
    return a
